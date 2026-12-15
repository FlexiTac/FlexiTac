"""Repair check: everything in stage F except orientation/assembly (see orient.py), and the Row traces select of the
rectangular mode (P5-diagonal-bus.md section 18: the diagonal Row bus by default, the straight channel one choice away).

Each part opens a fresh page against a running app.py (rp.URL).
"""
from __future__ import annotations

import json
import math
import re
import subprocess
import sys
import zipfile
from pathlib import Path

sys.dont_write_bytecode = True  # no __pycache__ next to the scripts
sys.path.insert(0, str(Path(__file__).resolve().parent))
from playwright.sync_api import sync_playwright  # noqa: E402

from rp import DONE, GEN_URL, RECT_URL, SCRATCH, SHOTS, URL, api, check, figure_controls, pin1_shapes, pin1_strokes, stacked_bare, stacked_pin1, summary, unfold, wait_until  # noqa: E402

DOWNLOADS = f"{SCRATCH}/downloads"
ALL_CONTROLS = ["name", "rows", "columns", "pitchX", "pitchY", "rowWidth", "columnWidth", "topTailLength", "bottomTailLength",
                "connectorSide", "rowLayer", "scanOrder", "rowPins", "columnPins"]
DOWNLOAD_SELECTORS = ['[data-download="design"]', '[data-download="layout"]', '[data-download="manifest"]',
                      '[data-export="project"]', '[data-export="top-gerber"]', '[data-export="bottom-gerber"]', '[data-export="easyeda-pro"]']
INJECTED = []  # console errors we caused on purpose (HTTP failures)


ROUTES = []  # (glob, content type, body) served instead of the real file in mutant runs


def _serve(content_type, body):
    def handler(route):
        route.fulfill(status=200, content_type=content_type, body=body)
    return handler


def new_page(browser, width=1600, height=1000, folded=False):
    context = browser.new_context(viewport={"width": width, "height": height}, accept_downloads=True)
    if not folded:
        unfold(context)
    for glob, content_type, body in ROUTES:
        context.route(glob, _serve(content_type, body))
    page = context.new_page()
    page.logs = []
    page.on("console", lambda m: page.logs.append((m.type, m.text)))
    page.on("pageerror", lambda e: page.logs.append(("pageerror", str(e))))
    return page


def settle(page, timeout=60):
    page.wait_for_timeout(60)
    wait_until(page, "() => (" + DONE[6:] + ") && !document.querySelector('#status').textContent.startsWith('Deriving')", timeout)
    page.wait_for_timeout(100)


def boot(page):
    page.goto(RECT_URL)
    settle(page)


def status(page):
    return page.inner_text("#status")


def build_of(page):
    """The shown build's id (the status line's data-build: Rectangular's line is the conclusion, without the id)."""
    return page.get_attribute("#status", "data-build")


def valid(page):
    """A valid build shown: Rectangular's status line "R × C · P mm · N of N checks pass" (with its warnings: is-warning)."""
    return page.evaluate("() => { const s = document.querySelector('#status'); return ['is-ok', 'is-warning'].some(c => s.classList.contains(c)); }") \
        and bool(re.match(r"\d+ × \d+ · [0-9.]+( × [0-9.]+)? mm · (\d+) of \2 checks pass", status(page)))


def downloads_disabled(page):
    return page.evaluate(f"() => {json.dumps(DOWNLOAD_SELECTORS)}.map(s => document.querySelector(s).disabled)")


def stale(page):
    return page.evaluate("() => !document.querySelector('#staleBanner').hidden && document.querySelector('#workbench').classList.contains('is-stale')")


def fixed(number):
    text = f"{round(number, 6):.6f}".rstrip("0")
    whole, _, fraction = text.partition(".")
    return f"{whole}.{fraction.ljust(3, '0')}"


def console_errors(page, allowed=()):
    return [entry for entry in page.logs if entry[0] in ("error", "pageerror") and not any(a in entry[1] for a in allowed)]


# ---------------------------------------------------------------------------

def part_boot_and_limits(browser):
    page = new_page(browser)
    bodies = []
    page.on("request", lambda r: bodies.append(json.loads(r.post_data)) if r.url.endswith("/api/generate") and r.method == "POST" else None)
    responses = []
    page.on("response", lambda r: responses.append(r.json()) if r.url.endswith("/api/generate") and r.request.method == "POST" else None)
    boot(page)
    body = bodies[0]; result = responses[0]
    check("boot payload carries schema_version, template_id and the nested connector section",
          body.get("schema_version") == "tactile-fpc-design/v1" and body.get("template_id") == "generic_matrix_v1"
          and body.get("connector") == {"row_pins": None, "column_pins": None}, json.dumps(body)[:200])
    check("boot build has no warnings (no W_SCHEMA_VERSION_DEFAULTED)", result["validation"]["warnings"] == [], result["validation"]["warnings"])
    _, default, _ = api("/api/default")
    _, api_result, _ = api("/api/generate?view=compact", default["design"])
    check("browser default build id equals the /api/default design's build id",
          result["manifest"]["build_id"] == api_result["manifest"]["build_id"], result["manifest"]["build_id"])
    limits = default["profile"]["limits"]
    mismatches = []
    for control in ALL_CONTROLS:
        info = page.evaluate("""id => { const e = document.getElementById(id); return {field: e.dataset.field, type: e.type, tag: e.tagName,
            min: e.getAttribute('min'), max: e.getAttribute('max'), step: e.getAttribute('step'), required: e.required,
            maxlength: e.maxLength, minlength: e.minLength, options: e.tagName === 'SELECT' ? [...e.options].map(o => o.value) : null}; }""", control)
        spec = limits[info["field"].split(" ")[0]]
        if info["type"] == "number":
            got = (float(info["min"]), float(info["max"]), float(info["step"]), info["required"])
            want = (spec["minimum"], spec["maximum"], spec["step"], not spec.get("nullable", False))
            if got != want:
                mismatches.append((control, got, want))
        elif info["tag"] == "INPUT":
            if (info["maxlength"], info["minlength"]) != (spec["max_length"], spec["min_length"]):
                mismatches.append((control, info["maxlength"], spec["max_length"]))
        elif control == "connectorSide" and info["options"] != spec["enum"]:
            mismatches.append((control, info["options"], spec["enum"]))
    check("form min/max/step/required/maxlength and the side options equal /api/default profile.limits", not mismatches, mismatches)
    # The manufacturing note: the profile's order requirements (ORDER_NOTES.txt), rendered from /api/default.
    requirements = default["profile"]["order_requirements"]
    shown = page.evaluate("""() => ({options: [...document.querySelectorAll('#orderOptions li')].map(li => li.textContent),
        notes: [...document.querySelectorAll('#orderNotes li')].map(li => li.textContent)})""")
    expected = {kind: [f"{r['topic']}: {r['requirement']}{r['reason']}" for r in requirements if r["kind"] == kind] for kind in ("order_option", "review_note")}
    check("the manufacturing note lists /api/default profile.order_requirements (order options, review notes, reasons)",
          shown["options"] == expected["order_option"] and shown["notes"] == expected["review_note"], shown)
    # UI review 2026-12-14: the order options' values on one line out of the fold ("Order settings"), from the same records,
    # with a Copy button; the fold is "Why these settings".
    values = {r["id"]: r["values"] for r in requirements if r["kind"] == "order_option"}
    mm = lambda value: f"{value:g} mm"
    line = " · ".join(["Flex", f"{values['fpc_thickness']['fpc_layers']} layers", mm(values["fpc_thickness"]["fpc_thickness_mm"]),
                       f"{values['copper_weight']['copper_weight_oz']:g} oz", values["surface_finish"]["surface_finish"],
                       f"gold fingers {mm(values['gold_finger_thickness']['gold_finger_thickness_mm'])}",
                       f"PI stiffener {mm(values['pi_stiffener']['thickness_mm'])}", f"outline ±{mm(values['outline_tolerance']['outline_tolerance_mm'])}"])
    row = page.evaluate("""() => ({text: document.getElementById('orderSettings').textContent.replace(/\\u00a0/g, ' '), copy: !document.getElementById('orderCopy').disabled,
        fold: document.querySelector('#manufacturingNote > summary').textContent, upload: document.querySelector('.order-upload').textContent,
        approval: document.body.textContent.includes('production approval')})""")
    check("Order settings: the profile's order options on one line, out of the fold, with Copy and what to do on the upload (no 'production "
          "approval' on the page); the fold 'Why these settings'",
          row == {"text": line, "copy": True, "fold": "Why these settings", "approval": False,
                  "upload": "Upload each ZIP as its own design, then compare JLCPCB's preview with the drawings above."}
          and line == "Flex · 2 layers · 0.2 mm · 1 oz · ENIG · gold fingers 0.3 mm · PI stiffener 0.1 mm · outline ±0.05 mm", (row, line))
    # UI review 2026-12-14, D11: the row in Chinese by its 中文 button (the same values round Chinese words, its label, Copy and
    # the line on the upload; lang zh-Hans on them), kept in the address as ?lang=zh with no history entry; English again
    # by the button, the address bare; the rest of the page English throughout.
    zh_row = """() => ({label: document.getElementById('orderLabel').textContent, text: document.getElementById('orderSettings').textContent.replace(/\\u00a0/g, ' '),
        copy: document.getElementById('orderCopy').textContent, upload: document.getElementById('orderUpload').textContent, other: document.getElementById('orderLang').textContent,
        langs: ['orderLabel', 'orderSettings', 'orderUpload', 'orderLang'].map(id => document.getElementById(id).getAttribute('lang')),
        search: location.search, entries: history.length, title: document.querySelector('#downloadsTitle').textContent.trim()})"""
    english = page.evaluate(zh_row)
    page.evaluate("() => document.getElementById('orderLang').click()"); page.wait_for_timeout(200)
    chinese = page.evaluate(zh_row)
    page.evaluate("() => document.getElementById('orderLang').click()"); page.wait_for_timeout(200)
    again = page.evaluate(zh_row)
    check("Order settings: 中文 puts the row in Chinese (the profile's values, its label 下单参数, 复制 and the line on the upload, lang zh-Hans), ?lang=zh in "
          "the address with no history entry; English puts it back, the address bare; nothing else on the page changes",
          english["other"] == "中文" and english["langs"] == [None, None, None, "zh-Hans"] and english["label"] == "Order settings"
          and chinese["label"] == "下单参数" and chinese["copy"] == "复制" and chinese["other"] == "English"
          and chinese["text"] == "FPC 软板 · 2 层 · 板厚 0.2 mm · 铜厚 1 oz · 表面处理 ENIG · 金手指厚度 0.3 mm · PI 补强 0.1 mm · 外形公差 ±0.05 mm"
          and chinese["upload"].startswith("每个 ZIP 单独上传") and chinese["langs"] == ["zh-Hans", "zh-Hans", "zh-Hans", "en"]
          and chinese["search"].endswith("lang=zh") and chinese["entries"] == english["entries"] and chinese["title"] == english["title"]
          and again == english, (english, chinese, again))
    note = page.inner_text("#manufacturingNote")
    # The order of 2026-11-06: JLC's 2-layer 0.2 mm FPC, the bottom copper empty, with a 0.1 mm PI stiffener (0.2 + 0.1 mm,
    # the 0.3 mm gold fingers by JLC's rule; the user's decision of 2026-11-06, 0.225 mm before).
    check("the note shows the approved order: 2 layer, 0.2 mm FPC, 1 oz copper, PI 0.1 mm, +/-0.05 mm outline tolerance, ENIG",
          all(part in note for part in ("2 layer, 0.2 mm FPC thickness", "Copper weight: 1 oz (0.035 mm)", "Stiffener: PI 0.1 mm",
                                        "Outline tolerance: +/-0.05 mm", "Surface finish: ENIG")), note[-600:])
    check("the review notes include the contact-zone thickness (about 0.3 mm: the 0.2 mm FPC + the 0.1 mm stiffener)",
          "Contact-zone thickness: the tail is about 0.3 mm thick at the contacts" in note, note[-600:])
    fine = page.evaluate("() => [...document.querySelectorAll('input.fine-step')].map(e => e.id + ':' + getComputedStyle(e).appearance)")
    check("mm inputs (step 1e-6) have no native spinner", sorted(f.split(":")[0] for f in fine) == sorted(
        ["pitchX", "pitchY", "rowWidth", "columnWidth", "topTailLength", "bottomTailLength", "traceWidth", "traceSpace"])
        and all(f.endswith(":textfield") for f in fine), fine)
    # The fan-out trace fields (2026-10-15): their hint names JLC's 1 oz minimum and the finger width,
    # and the locked-rules panel shows the bundle of the shown build.
    hint = page.inner_text("#traceHint")
    rules = default["profile"]["display_rules"]
    check("the trace hint names JLC's trace minimum and the gold-finger width from the display rules",
          rules["JLC trace minimum"] in hint and rules["Gold-finger traces"] in hint and "0.1016" in hint and "0.254" in hint, hint)
    bundle = page.inner_text('#lockedRules [data-rule="Bundle traces"]')
    check("the locked-rules panel shows the default bundle", bundle == rules["Bundle traces"], bundle)
    page.close()


def part_nudges_and_advice(browser):
    page = new_page(browser)
    boot(page)
    seq = []
    for keys in (["ArrowUp"] * 3, ["Shift+ArrowUp"], ["ArrowDown"], ["Shift+ArrowDown"] * 2):
        page.focus("#pitchX")
        for key in keys:
            page.keyboard.press(key)
        seq.append(page.input_value("#pitchX"))
    check("arrow keys nudge mm inputs by 0.05 mm, Shift by 1 mm (on the nudge grid)", seq == ["2.15", "3", "2.95", "1"], seq)
    check("a nudge marks the result stale", stale(page) and all(downloads_disabled(page)))
    page.fill("#columnWidth", "1.43"); page.focus("#columnWidth"); page.keyboard.press("ArrowUp")
    up = page.input_value("#columnWidth"); page.keyboard.press("ArrowDown"); page.keyboard.press("ArrowDown")
    check("nudges snap to the next multiple of 0.05 mm", up == "1.45" and page.input_value("#columnWidth") == "1.35", [up, page.input_value("#columnWidth")])
    page.fill("#pitchY", "0.6"); page.focus("#pitchY"); page.keyboard.press("ArrowDown")
    page.fill("#topTailLength", "79.99"); page.focus("#topTailLength"); page.keyboard.press("Shift+ArrowUp")
    check("nudges stay inside the profile limits", page.input_value("#pitchY") == "0.6" and page.input_value("#topTailLength") == "80",
          [page.input_value("#pitchY"), page.input_value("#topTailLength")])
    page.fill("#rows", "12"); page.focus("#rows"); page.keyboard.press("ArrowUp")
    check("integer inputs keep the native step of 1", page.input_value("#rows") == "13", page.input_value("#rows"))
    # The trace fields step by 1 mil (0.0254 mm), Shift by 4 mil, inside their limits.
    seq = []
    for keys in (["ArrowUp"], ["Shift+ArrowUp"], ["ArrowDown"], ["Shift+ArrowDown"] * 3):
        page.focus("#traceWidth")
        for key in keys:
            page.keyboard.press(key)
        seq.append(page.input_value("#traceWidth"))
    check("trace fields nudge by 1 mil, Shift by 4 mil, from 0.127 mm, down to JLC's 0.1016 mm", seq == ["0.1524", "0.2032", "0.1778", "0.1016"], seq)
    page.close()

    # Cross-field advice: shown at once, never blocks, replaced by the server's verdict.
    page = new_page(browser)
    sent = []
    page.on("request", lambda r: sent.append(r.url) if "/api/generate" in r.url else None)
    boot(page)
    page.fill("#columnWidth", "1.9")
    first = page.inner_text("#columnWidthMessage")
    gap = "2 mm pitch needs electrodes of at most 1.75 mm (now 1.9 mm)."
    check("electrode wider than pitch - 0.25 mm gets immediate advice, in the form's words", first.strip() == gap, first)
    page.wait_for_timeout(1200)  # live /api/validate
    live = page.inner_text("#columnWidthMessage")
    check("the live server verdict (E_ELECTRODE_GAP) replaces the advice at the field, in the same words", live.strip() == gap
          and "E_ELECTRODE_GAP" not in live and page.evaluate("() => !document.querySelector('#columnWidthMessage code')"), live)
    count = len(sent)
    page.click("#generate"); settle(page)
    check("advice does not block Generate; the server rejects with the field error", len(sent) == count + 1
          and page.inner_text("#columnWidthMessage").strip() == gap and page.get_attribute("#columnWidth", "aria-invalid") == "true",
          status(page))
    # A pitch edit that leaves the (edited) electrode too wide: said under the pitch; Generate opens Advanced Customization
    # and focuses Column electrode (UI review 2026-12-14, 5.2).
    page.fill("#columnWidth", "1"); page.fill("#pitchX", "1")
    under = [page.inner_text("#pitchXMessage").strip(), page.inner_text("#columnWidthMessage").strip()]
    page.evaluate("() => { document.querySelector('#formCustomize').open = false; }")
    page.click("#generate"); settle(page)
    check("a pitch that leaves the electrode too wide is said under the pitch; Generate opens Advanced Customization and focuses Column electrode",
          under == ["1 mm pitch needs electrodes of at most 0.75 mm (now 1 mm).", ""]
          and page.inner_text("#pitchXMessage").strip() == under[0] and page.get_attribute("#columnWidth", "aria-invalid") == "true"
          and page.evaluate("() => document.querySelector('#formCustomize').open && document.activeElement.id === 'columnWidth'"),
          [under, page.inner_text("#pitchXMessage"), page.evaluate("() => document.activeElement.id")])
    page.fill("#pitchX", "2")
    page.fill("#columnWidth", "1.4"); page.fill("#columnPins", "8")
    pins = page.inner_text("#columnPinsMessage")
    check("connector pins below the channel count get immediate advice", "At least 32" in pins, pins)
    page.fill("#columnPins", ""); page.fill("#pitchX", "0.5")
    native = page.inner_text("#pitchXMessage")
    count = len(sent)
    page.click("#generate"); page.wait_for_timeout(300)
    check("a single-field limit (pitch 0.5 < 0.6) blocks Generate and focuses the field", "At least 0.6" in native and len(sent) == count
          and page.evaluate("() => document.activeElement.id") == "pitchX", [native, status(page)])
    page.close()

    # Advice derived from the limits is advisory: a wrong inference cannot refuse a valid design.
    page = new_page(browser)

    def tamper(route):
        response = route.fetch()
        data = response.json()
        for key in ("matrix.taxel_width_mm", "matrix.taxel_height_mm"):
            data["profile"]["limits"][key]["maximum"] = 9.0  # inferred gap becomes 1.0 mm instead of 0.25 mm
        route.fulfill(response=response, body=json.dumps(data))
    page.route("**/api/default", tamper)
    boot(page)
    page.fill("#columnWidth", "1.5")
    advice = page.inner_text("#columnWidthMessage")
    page.click("#generate"); settle(page)
    after = page.inner_text("#columnWidthMessage")
    check("with a wrongly inferred gap the advice shows, but Generate runs and the valid build is accepted",
          "at most 1 mm (now 1.5 mm)" in advice and page.evaluate("() => document.querySelector('#status').classList.contains('is-ok')")
          and after.strip() == "" and page.get_attribute("#columnWidth", "aria-invalid") == "false", [advice, status(page), after])
    page.close()


def part_row_traces(browser):
    """The Row traces select in Rectangular mode (P5-diagonal-bus.md section 18): shown, Both by default (the diagonal
    Row bus, the generic template's default), sent with the form; Straight channel sends "channel" (no bus); an edit is
    a stale build.  The form's bounds follow the choice (section 20): the bus's rule set (CAD mode's: 64 columns, tails
    from 7.5 mm, its profile's badge), the straight channel's own (each limit's ``channel``: 32 columns, 7.0 mm)."""
    page = new_page(browser)
    bodies = []
    page.on("request", lambda r: bodies.append(json.loads(r.post_data)) if r.url.endswith("/api/generate") and r.method == "POST" else None)
    responses = []
    page.on("response", lambda r: responses.append(r.json()) if r.url.endswith("/api/generate") and r.request.method == "POST" else None)
    boot(page)
    options = page.evaluate("() => [...document.querySelectorAll('#rowSides option')].map(o => [o.value, o.textContent])")
    check("Rectangular mode shows the Row traces select, Both by default, its Straight channel the value channel",
          page.is_visible("#rowSides") and not page.is_disabled("#rowSides") and page.input_value("#rowSides") == "both"
          and [value for value, _ in options] == ["channel", "both", "left", "right"] and options[0][1] == "Straight channel"
          and page.is_visible("#rowSidesHint"), (page.is_visible("#rowSides"), page.input_value("#rowSides"), options))
    body, result = bodies[0], responses[0]
    # The Row bus as built (the stacked view's note that named it went with its notes on 2026-11-06).
    row_bus = result["boards"]["row"].get("construction", {}).get("row_bus") or {}
    check("the boot build is the diagonal Row bus with both: sent with the form, row_bus in the manifest, the Row board's bus both sides",
          body.get("routing") == {"row_sides": "both"} and result["manifest"].get("row_bus") == "diagonal-bus/11"
          and result["design"]["routing"]["row_sides"] == "both" and row_bus.get("sides") == "both", (body.get("routing"), result["manifest"].get("row_bus"), row_bus.get("sides")))
    _, default, _ = api("/api/default")
    check("/api/default's generic design names both", default["design"]["routing"].get("row_sides") == "both", default["design"]["routing"])
    first_id = build_of(page)
    limits = default["profile"]["limits"]
    bounds = "() => ['columns', 'topTailLength', 'bottomTailLength'].map(id => [document.getElementById(id).min, document.getElementById(id).max])"
    # The generic template's bus is diagonal-bus/11 (CAD mode's rule set and construction, P5-diagonal-bus.md sections 20, 24,
    # 27 and 27.8).
    for choice, bus in (("channel", None), ("left", "diagonal-bus/11"), ("both", "diagonal-bus/11")):
        page.select_option("#rowSides", choice)
        page.wait_for_timeout(60)
        edited = stale(page) and all(downloads_disabled(page))
        shown = page.evaluate(bounds)
        columns, top, bottom = (limits[key] for key in ("matrix.columns", "tail.top_length_mm", "tail.bottom_length_mm"))
        if bus is None:
            want = [[str(columns["minimum"]), str(columns["channel"]["maximum"])],
                    [f"{top['channel']['minimum']:g}", f"{top['maximum']:g}"], [f"{bottom['channel']['minimum']:g}", f"{bottom['maximum']:g}"]]
        else:
            want = [[str(columns["minimum"]), str(columns["maximum"])], [f"{top['minimum']:g}", f"{top['maximum']:g}"],
                    [f"{bottom['minimum']:g}", f"{bottom['maximum']:g}"]]
        badge = page.inner_text("#profileBadge")
        check(f"Row traces {choice}: the form's column and tail bounds and the profile badge follow it (bus: 64 columns, tails from 7.5 mm; "
              "straight channel: 32, 7 mm)",
              shown == want and [float(v) for v in shown[0]] == [1.0, 32.0 if bus is None else 64.0]
              and float(shown[2][0]) == (7.0 if bus is None else 7.5)
              and badge == (default["profile"]["name"] if bus is None else default["profile"]["row_bus"]["name"]), (shown, want, badge))
        before = len(bodies)
        page.click("#regenerate" if page.is_visible("#regenerate") else "#generate"); settle(page)
        sent, built = (bodies[-1], responses[-1]) if len(bodies) > before else ({}, {})
        row_bus = (((built.get("boards") or {}).get("row") or {}).get("construction") or {}).get("row_bus") or {}
        _, expected, _ = api("/api/generate?view=compact", dict(default["design"], routing=dict(default["design"]["routing"], row_sides=choice)))
        check(f"Row traces {choice}: an edit is stale; Generate sends routing.row_sides {choice} and builds the API's build for it",
              edited and (sent.get("routing") or {}).get("row_sides") == choice and built.get("ok") is True
              and built.get("manifest", {}).get("row_bus") == bus and built["manifest"]["build_id"] == expected["manifest"]["build_id"]
              and not stale(page) and row_bus.get("sides") == (None if choice == "channel" else choice),
              (edited, sent.get("routing"), built.get("manifest", {}).get("row_bus"), row_bus.get("sides")))
    check("Both again gives the boot build back", build_of(page) == first_id, (status(page), first_id))
    check("row traces part: no console errors", not console_errors(page), console_errors(page))
    page.close()


PIN1_HOME = """() => document.querySelectorAll('#stackedPreview .pin1-ring').forEach(ring => {
    if (ring.dataset.dx) { ring.setAttribute('cx', ring.dataset.x); ring.setAttribute('cy', ring.dataset.y); } })"""


def part_stacked_pin1(browser):
    _stacked_pin1(browser, 1440, 1000)


def part_stacked_pin1_phone(browser):
    """part_stacked_pin1 at 390 x 900 (the review of 2026-11-06: there the plan view's rings of 2 x 2 fields had sat off
    their triangles, each nearer the other board's, a run at 1440 px alone never saw it)."""
    _stacked_pin1(browser, 390, 900)


def _stacked_pin1(browser, width, height):
    """The stacked view's pin-1 rings (P5-diagonal-bus.md section 27.3: the user's tails centred and ending together, so
    the two boards' pin-1 contacts may lie side by side at one height), in the exploded view (the default) and the plan
    view, on small fields (a 2 x 2's pin-1 contacts 0.5 mm apart), with both and one side, the form's former default
    tails (12 and 7.5 mm), equal ones (12 and 12, the default since section 27.7; 7.5 and 7.5) and nearly equal ones (12
    and 11.5: the triangles apart on a slant), the tails leaving left (also nearly equal: there the rings part off the
    line through them, along it each would leave its own triangle), and the default 12 x 32 (first as the form opens:
    both tails 12 mm, ending together): the top FPC's teal ring and the bottom FPC's orange ring
    never overlap, neither takes in the other board's pin-1 triangle and each still rounds its own (its centre within
    one ring radius of the triangle's: section 27.5, where the plan view's rings had stepped a ring diameter off, one
    beside the tail's end marking nothing), so each marks its own pad; the rings move only where, round their triangles,
    the two would clash (moved back there by the check, a resize places them again).  (The legend that named the rings
    and the note on the tails went with the stacked card's notes, the user's request of 2026-11-06; the caption, which
    the plan view's rings of the nearly equal tails leaving at the bottom had parted off the line to avoid at 1440 px,
    went on 2026-11-06 too.)"""
    page = new_page(browser, width=width, height=height)
    at = "" if width == 1440 else f" ({width} px)"
    boot(page)
    # The default build as the form opens (the user's decision of 2026-10-27, section 27.7: the rectangular mode's tails 12
    # / 12 mm): both tails 12 mm, and its pin-1 rings right in both views.
    form = page.evaluate("() => ['topTailLength', 'bottomTailLength'].map(id => document.getElementById(id).value)")
    check(f"the default build as the form opens{at}: both tails 12 mm", form == ["12", "12"], form)
    for view in ("exploded", "plan"):
        page.click(f'[data-assembly-mode="{view}"]'); page.wait_for_timeout(250)
        problems, rings = stacked_pin1(page)
        check(f"the default build as the form opens{at}, {view} view: the two boards' pin-1 rings differ in colour, do not overlap, neither "
              "takes in the other board's triangle and each rounds its own", valid(page) and problems == [], (problems, rings))
        covered, counts = pin1_strokes(page)
        check(f"the default build as the form opens{at}, {view} view: both pin-1 rings drawn above both boards (each ring's stroke its own "
              "colour over the other board)", covered == [], (covered, counts))
        shaped, shapes = pin1_shapes(page)
        check(f"the default build as the form opens{at}, {view} view: each pin-1 ring drawn as its board's ring lies on screen (each semi-axis "
              "within 5 %, the centre within 1 px: section 27.9)", shaped == [], (shaped, shapes))
    page.click('[data-assembly-mode="exploded"]'); page.wait_for_timeout(100)
    cases = [(rows, columns, sides, tails, "bottom") for rows, columns in ((2, 2), (3, 2), (2, 3), (3, 3)) for sides in ("both", "left")
             for tails in (("12", "7.5"), ("12", "12"), ("7.5", "7.5"))]
    cases += [(2, 2, "both", ("12", "11.5"), "bottom"), (2, 2, "both", ("12", "12"), "left"), (2, 2, "both", ("12", "11.5"), "left")]
    cases += [(12, 32, sides, tails, "bottom") for sides in ("both", "left") for tails in (("12", "7.5"), ("12", "12"))]
    seen_over = {"exploded": 0, "plan": 0}  # views where the bottom FPC's ring crosses the top FPC (the stroke check bites)
    for rows, columns, sides, (top, bottom), exit_side in cases:
        name = f"{rows} x {columns} {sides}, tails {top} / {bottom} mm" + ("" if exit_side == "bottom" else f", leaving {exit_side}") + at
        page.fill("#rows", str(rows)); page.fill("#columns", str(columns)); page.select_option("#rowSides", sides)
        page.fill("#topTailLength", top); page.fill("#bottomTailLength", bottom); page.select_option("#connectorSide", exit_side)
        page.click("#regenerate" if page.is_visible("#regenerate") else "#generate"); settle(page)
        for view in ("exploded", "plan"):
            page.click(f'[data-assembly-mode="{view}"]'); page.wait_for_timeout(250)
            problems, rings = stacked_pin1(page)
            check(f"stacked pin 1, {name}, {view} view: the two boards' pin-1 rings differ in colour, do not overlap, neither takes in the "
                  "other board's triangle and each rounds its own", valid(page) and problems == [], (problems, rings))
            page.evaluate(PIN1_HOME)
            home, _ = stacked_pin1(page, margin=2.0)
            steps = sorted((ring["layer"], ring["step"]) for ring in rings)
            check(f"stacked pin 1, {name}, {view} view: the rings move only where the two round their triangles would clash",
                  (home == []) == (steps == [("lower", "0,0"), ("upper", "0,0")]), (home, steps))
            page.evaluate("() => window.dispatchEvent(new Event('resize'))"); page.wait_for_timeout(100)
            again, placed = stacked_pin1(page)
            check(f"stacked pin 1, {name}, {view} view: a resize places the rings again", again == [] and [(ring["x"], ring["y"]) for ring in placed]
                  == [(ring["x"], ring["y"]) for ring in rings], (again, placed, rings))
            # Both rings above both boards (P5-diagonal-bus.md section 27.8: the bottom FPC's ring had lain under the top FPC's
            # translucent face, its stroke broken over the gold fingers of the top FPC's tail).
            covered, counts = pin1_strokes(page)
            check(f"stacked pin 1, {name}, {view} view: both pin-1 rings drawn above both boards (each ring's stroke its own colour "
                  "over the other board)", covered == [], (covered, counts))
            # Each drawn as its board's ring lies on screen (section 27.9: at the ring's box, 1.28 times the ring in the exploded view).
            shaped, shapes = pin1_shapes(page)
            check(f"stacked pin 1, {name}, {view} view: each pin-1 ring drawn as its board's ring lies on screen (each semi-axis within 5 %, "
                  "the centre within 1 px)", shaped == [], (shaped, shapes))
            seen_over[view] += counts.get("lower", (0, 0))[0] > 0
            if view == "exploded" and (rows, columns, sides, top, bottom, exit_side) == (12, 32, "both", "12", "12", "bottom"):
                # Seen from straight above (the exploded view turned to tilt 0, arrow keys) the boards' 96 px apart still
                # overlap, so the bottom FPC's ring crosses the top FPC there too and the stroke check bites in this view
                # (not on a 2 x 2: beside the coin for scale it sits left of the camera's axis, the top FPC drawn off it).
                # Turned 40 degrees more (spin -60): since the views' light of 2026-11-05 the top FPC's shadow falls away
                # from the key, down and to the right on screen, and at spin -20 no longer lies under the bottom FPC's
                # ring, which crossed only it there; at -60 the ring crosses the top FPC itself.
                page.focus("#stackedPreview")
                for key in ["ArrowDown"] * 12 + ["ArrowRight"] * 8:
                    page.keyboard.press(key)
                page.wait_for_timeout(250)
                covered, counts = pin1_strokes(page)
                check(f"stacked pin 1, {name}, exploded view from straight above, turned to spin -60: both pin-1 rings drawn above both boards",
                      covered == [] and page.evaluate("() => document.getElementById('stackedPreview').dataset.orbit") == "0,-60", (covered, counts))
                seen_over[view] += counts.get("lower", (0, 0))[0] > 0
                page.keyboard.press("0"); page.wait_for_timeout(200)
            if (rows, columns, sides, exit_side) == (2, 2, "both", "bottom") and top in ("12",):
                page.locator(".stacked-review").screenshot(path=f"{SHOTS}/stacked_pin1_2x2_both_{top}_{bottom}_{view}_{width}.png")
        page.click('[data-assembly-mode="exploded"]'); page.wait_for_timeout(100)
    page.select_option("#connectorSide", "bottom")
    check(f"stacked pin 1{at}: the stroke check saw the bottom FPC's ring cross the top FPC in both views", all(seen_over.values()), seen_over)
    check(f"stacked pin 1 part{at}: no console errors", not console_errors(page), console_errors(page))
    page.close()


def part_stale(browser):
    page = new_page(browser)
    boot(page)
    first_id = build_of(page)
    edits = {"name": "Tactile FPC 12x32 b", "rows": "11", "columns": "31", "pitchX": "2.1", "pitchY": "2.1", "rowWidth": "1.3",
             "columnWidth": "1.3", "topTailLength": "13", "bottomTailLength": "8", "connectorSide": "left", "rowLayer": "bottom",
             "scanOrder": "reverse", "rowPins": "16", "columnPins": "40"}
    bad = []
    for control, new in edits.items():
        tag = page.eval_on_selector(f"#{control}", "e => e.tagName")
        old = page.input_value(f"#{control}")
        (page.select_option if tag == "SELECT" else page.fill)(f"#{control}", new)
        page.wait_for_timeout(30)
        on = stale(page) and all(downloads_disabled(page)) and "tactile-fpc-" not in page.inner_text("#staleBanner")
        (page.select_option if tag == "SELECT" else page.fill)(f"#{control}", old)
        page.wait_for_timeout(30)
        off = not stale(page) and not any(downloads_disabled(page))
        if not (on and off):
            bad.append((control, on, off))
    check("editing each of the 14 controls shows the stale banner (without build ids) and disables all 7 downloads; reverting restores them", not bad, bad)
    page.fill("#rows", "10")
    page.wait_for_timeout(1300)
    banner = page.inner_text("#staleBanner")
    page.click("#regenerate"); settle(page)
    new_id = build_of(page)
    check("the live verdict says the changed form validates, without a build id; Regenerate clears the stale state with a new build",
          not stale(page) and not any(downloads_disabled(page)) and new_id != first_id and "The changed form validates." in banner
          and "tactile-fpc-" not in banner and "Regenerate" in banner, [banner[:160], new_id])
    page.screenshot(path=f"{SHOTS}/stale_cleared.png")
    # an edit while a build runs leaves the arriving result stale
    held = []
    page.route("**/api/generate", lambda route: held.append(route))
    page.fill("#rows", "9"); page.click("#generate"); page.wait_for_timeout(200)
    during = all(downloads_disabled(page)) and page.is_disabled("#generate")
    page.fill("#rows", "8")
    held[0].continue_(); page.unroute("**/api/generate"); settle(page)
    check("downloads and Generate are disabled during a build; an edit made meanwhile leaves the result stale",
          during and stale(page) and all(downloads_disabled(page)), page.inner_text("#staleBanner")[:120])
    page.screenshot(path=f"{SHOTS}/stale_banner.png")
    page.close()
    # The design name follows Rows x Columns until the visitor edits it (UI review 2026-12-14, 3.2).
    page = new_page(browser)
    boot(page)
    page.fill("#rows", "16"); page.fill("#columns", "16")
    followed = page.input_value("#name")
    page.click("#generate"); settle(page)
    page.fill("#name", "My pad"); page.fill("#rows", "8")
    check("the design name follows Rows x Columns (a 16 x 16 build is tactile-fpc-16x16-...) until the name is edited",
          followed == "Tactile FPC 16x16" and "tactile-fpc-16x16-" in page.inner_text("#downloadNote") and page.input_value("#name") == "My pad",
          [followed, page.input_value("#name")])
    # Each electrode is half its pitch and follows it until the visitor edits that electrode (UI review 2026-12-14, 5.1).
    page.fill("#pitchX", "4"); page.fill("#pitchY", "1")
    halves = [page.input_value("#columnWidth"), page.input_value("#rowWidth")]
    page.fill("#columnWidth", "1.5"); page.fill("#pitchX", "3")
    check("the electrodes follow their pitch (half of it) until the electrode is edited", halves == ["2", "0.5"]
          and page.input_value("#columnWidth") == "1.5" and page.input_value("#rowWidth") == "0.5", [halves, page.input_value("#columnWidth")])
    page.close()
    # In two columns the form stays in sight as the results scroll by; "Downloads" under Generate scrolls to them and keeps
    # the mode (UI review 2026-12-14, 5.3).
    page = new_page(browser, width=1440)
    boot(page)
    page.evaluate("() => window.scrollTo(0, document.body.scrollHeight)"); page.wait_for_timeout(100)
    sticky = page.evaluate("() => { const g = document.getElementById('generate').getBoundingClientRect(); return g.top >= 0 && g.bottom <= innerHeight; }")
    page.evaluate("() => window.scrollTo(0, 0)"); page.click("#toDownloads"); page.wait_for_timeout(1200)
    there = page.evaluate("() => { const d = document.querySelector('.downloads').getBoundingClientRect(); return [d.top < innerHeight && d.bottom > 0, document.body.dataset.mode, location.hash]; }")
    check("the form column stays in sight at the page's end; Downloads under Generate scrolls to the Downloads card, the mode kept",
          sticky and there == [True, "rect", "#rect"], [sticky, there])
    page.close()


def part_zoom(browser):
    page = new_page(browser)
    boot(page)
    page.evaluate("() => window.scrollTo(0, 0)")
    page.evaluate("() => document.querySelector('#rowPreview').scrollIntoView({block: 'center'})")
    page.wait_for_timeout(100)
    base = page.get_attribute("#rowPreview svg", "viewBox")
    box = page.evaluate("() => { const b = document.querySelector('#rowPreview').getBoundingClientRect(); return [b.left, b.top, b.width, b.height]; }")
    cx, cy = round(box[0] + box[2] * 0.3), round(box[1] + box[3] * 0.55)
    to_user = "([x, y]) => { const m = document.querySelector('#rowPreview svg').getScreenCTM().inverse(); const p = new DOMPoint(x, y).matrixTransform(m); return [p.x, p.y]; }"
    before = page.evaluate(to_user, [cx, cy])
    page.mouse.move(cx, cy)
    y0 = page.evaluate("() => window.scrollY")
    page.mouse.wheel(0, -400); page.wait_for_timeout(120)
    after = page.evaluate(to_user, [cx, cy])
    drift = math.hypot(after[0] - before[0], after[1] - before[1])
    zoomed = page.get_attribute("#rowPreview svg", "viewBox")
    check("wheel up zooms about the cursor (point under the cursor fixed) and does not scroll the page",
          zoomed != base and drift < 1e-3 and page.evaluate("() => window.scrollY") == y0, f"drift {drift:.6f} mm; {base} -> {zoomed}")
    ring = page.evaluate("""() => { const svg = document.querySelector('#rowPreview svg'); const r = svg.querySelector('.pin1-ring');
        const s = svg.getScreenCTM().a; return [+r.getAttribute('r'), s, r.getBoundingClientRect().width]; }""")
    check("the pin-1 ring keeps a screen radius of 9 px (but at least 1 mm) after zooming",
          abs(ring[0] - max(1, 9 / ring[1])) < 1e-5 and abs(ring[2] - 2 * ring[0] * ring[1]) < 1.0, ring)
    vb = [float(v) for v in zoomed.split()]
    scale = page.evaluate("() => document.querySelector('#rowPreview svg').getScreenCTM().a")
    page.mouse.move(cx, cy); page.mouse.down(); page.mouse.move(cx + 100, cy + 60, steps=5); page.mouse.up()
    panned = [float(v) for v in page.get_attribute("#rowPreview svg", "viewBox").split()]
    check("drag pans the view by the drag distance", abs((vb[0] - panned[0]) * scale - 100) < 0.5 and abs((vb[1] - panned[1]) * scale - 60) < 0.5,
          f"dx {(vb[0] - panned[0]) * scale:.2f}px dy {(vb[1] - panned[1]) * scale:.2f}px")
    page.click("#rowZoomTools [data-zoom=reset]")
    check("Reset restores the fit view", page.get_attribute("#rowPreview svg", "viewBox") == base)
    page.click("#rowZoomTools [data-zoom=in]"); page.click("#rowZoomTools [data-zoom=in]")
    page.dblclick("#rowPreview")
    check("double-click restores the fit view", page.get_attribute("#rowPreview svg", "viewBox") == base)
    page.focus("#rowPreview"); page.keyboard.press("+"); page.keyboard.press("ArrowRight")
    keyed = page.get_attribute("#rowPreview svg", "viewBox")
    page.keyboard.press("0")
    check("keyboard + / arrows / 0 zoom, pan and reset the focused pane", keyed != base and page.get_attribute("#rowPreview svg", "viewBox") == base)
    for _ in range(30):
        page.click("#rowZoomTools [data-zoom=in]")
    level = page.inner_text("#rowZoomLevel")
    check("zoom is capped at 400x", level.startswith("400.0×"), level)
    # The level alone in sight (the user's request of 2026-11-06), the scale on screen in its tooltip and accessible text.
    shown = page.evaluate("""() => { const out = document.getElementById('rowZoomLevel'); const hidden = out.querySelector('.cad-sr-only');
        return [out.firstChild.textContent, out.title, hidden ? hidden.textContent : null, hidden ? hidden.getBoundingClientRect().width : null]; }""")
    check("the zoom's level alone in sight (400.0×), the px/mm in its tooltip and, visually hidden, its text",
          shown[0] == "400.0×" and re.fullmatch(r"400\.0× · \d+\.\d px/mm", shown[1] or "") and shown[2] == shown[1][len("400.0×"):] and shown[3] <= 1, shown)
    page.click("#rowZoomTools [data-zoom=reset]")
    # the wheel at fit view scrolls the page (no scroll trap); ctrl+wheel never zooms the page
    page.evaluate("() => window.scrollTo(0, 200)"); page.wait_for_timeout(80)
    box = page.evaluate("() => { const b = document.querySelector('#rowPreview').getBoundingClientRect(); return [b.left + b.width / 2, b.top + b.height / 2]; }")
    page.mouse.move(round(box[0]), round(box[1]))
    y1 = page.evaluate("() => window.scrollY")
    for _ in range(3):
        page.mouse.wheel(0, 300); page.wait_for_timeout(60)
    y2 = page.evaluate("() => window.scrollY")
    check("wheel down over a preview at fit view scrolls the page and leaves the view unchanged",
          y2 > y1 and page.get_attribute("#rowPreview svg", "viewBox") == base, f"scrollY {y1} -> {y2}")
    prevented = page.evaluate("""() => { const pane = document.querySelector('#rowPreview'); const b = pane.getBoundingClientRect();
        const e = new WheelEvent('wheel', {deltaY: 120, ctrlKey: true, cancelable: true, bubbles: true, clientX: b.left + 50, clientY: b.top + 50});
        return !pane.dispatchEvent(e); }""")
    check("ctrl+wheel (pinch) over a preview is consumed even at a zoom limit", prevented)
    # the column pane at its own fit view: ring inside the pane at three widths
    page.close()
    for width in (1600, 1280, 900, 420):
        page = new_page(browser, width=width)
        boot(page)
        clips = []
        for side in ("bottom", "top", "left", "right"):
            page.select_option("#connectorSide", side); page.click("#generate"); settle(page)
            for key in ("row", "column"):
                r = page.evaluate("""key => { const pane = document.getElementById(key + 'Preview'); pane.scrollIntoView({block: 'center'});
                    const p = pane.getBoundingClientRect(); const g = pane.querySelector('.pin1-ring').getBoundingClientRect();
                    return [p.left - g.left, p.top - g.top, g.right - p.right, g.bottom - p.bottom, g.width]; }""", key)
                clips.append((side, key, round(max(r[:4] + [0]), 2), round(r[4], 1)))
        worst = max(c[2] for c in clips)
        check(f"viewport {width}px: every 2D pin-1 ring is inside its pane for all sides", worst <= 0 and min(c[3] for c in clips) >= 17, clips)
        overflow = page.evaluate("() => document.documentElement.scrollWidth - document.documentElement.clientWidth")
        check(f"viewport {width}px: no horizontal page overflow", overflow <= 0, f"{overflow}px")
        page.close()
    # large board: ring stays visible at fit view
    page = new_page(browser)
    boot(page)
    page.fill("#rows", "40"); page.fill("#columns", "32"); page.fill("#pitchX", "6"); page.fill("#pitchY", "5"); page.click("#generate"); settle(page)
    big = page.evaluate("""() => ['row', 'column'].map(key => { const pane = document.getElementById(key + 'Preview'); const svg = pane.querySelector('svg');
        const m = svg.querySelector('.pin1-marker').getBoundingClientRect(); const g = svg.querySelector('.pin1-ring').getBoundingClientRect();
        const p = pane.getBoundingClientRect();
        return {scale: svg.getScreenCTM().a, marker: Math.max(m.width, m.height), ring: g.width, inside: g.left >= p.left && g.right <= p.right && g.top >= p.top && g.bottom <= p.bottom}; })""")
    check("40x32 at 6/5 mm (about 1.3 px/mm): the pin-1 ring is 18 px across and inside the pane although the marker is about 1 px",
          valid(page) and all(b["ring"] >= 17 and b["inside"] for b in big), big)
    page.locator(".previews").screenshot(path=f"{SHOTS}/large_board_previews.png")
    page.close()


def part_drc_and_failures(browser):
    page = new_page(browser)
    seen = []
    page.on("response", lambda r: seen.append(r.json()) if r.url.endswith("/api/generate") and r.request.method == "POST" else None)
    boot(page)
    for design in ({}, {"rows": "20", "columns": "17", "pitchX": "2.5"}):
        if design:
            for k, v in design.items():
                page.fill(f"#{k}", v)
            page.click("#generate"); settle(page)
        result = seen[-1]
        bad = []
        for key in ("row", "column"):
            checks = result["boards"][key]["verification"]["checks"]
            rows = page.evaluate("""key => [...document.querySelectorAll('#drc-' + key + ' tbody tr')].map(tr => ({rule: tr.dataset.rule,
                cells: [...tr.children].map(td => td.innerText)}))""", key)
            got = {r["rule"]: r["cells"] for r in rows}
            # the registration once, in the Row FPC's table (UI review 2026-12-14, 5.5: the headers add up to the total)
            want = set(checks) | ({"registration"} if key == "row" else set())
            if set(got) != want:
                bad.append((key, "rules", sorted(set(got) ^ want)))
            for rule, record in checks.items():
                cells = got.get(rule)
                if not cells:
                    continue
                measured = record["measured_mm"]
                if measured is None:
                    want = "—" if record["required_mm"] is None else "no pair within reach"
                    ok = cells[1].strip() == want
                else:
                    ok = fixed(measured) in cells[1] or (rule in ("outline_simple", "connectivity") and cells[1].strip() == str(round(measured)))
                finger = record.get("finger_section")
                if finger and finger["measured_mm"] is not None:
                    # route_route_clearance also lists the tail pieces' finger-section gap and its rule
                    ok = ok and f"{fixed(finger['measured_mm'])} mm tail pieces" in cells[1] and f"≥ {fixed(finger['required_mm'])} mm tail pieces" in cells[2]
                verdict = cells[3].split()[0]
                if not ok or verdict != ("PASS" if record["passed"] else "FAIL"):
                    bad.append((key, rule, cells, measured, record["passed"]))
        check(f"DRC panel lists every rule of both boards with its measured value and pass/fail, the tail pieces' finger section too ({result['manifest']['build_id']})", not bad, bad[:4])
    # a DRC failure (injected) keeps the failing geometry and marks the row
    def fail_one(route):
        response = route.fetch(); data = response.json()
        rec = data["boards"]["column"]["verification"]["checks"]["route_route_clearance"]
        rec.update({"measured_mm": 0.15, "passed": False, "violation_count": 3})
        data["boards"]["column"]["verification"]["all_checks_passed"] = False
        data["ok"] = False
        data["validation"]["errors"].append({"code": "E_DRC_ROUTE_CLEARANCE", "message": "injected", "field": "boards.column.route_route_clearance"})
        route.fulfill(response=response, body=json.dumps(data))
    page.route("**/api/generate", fail_one)
    page.fill("#rows", "12"); page.fill("#columns", "32"); page.fill("#pitchX", "2"); page.click("#generate"); settle(page)
    page.unroute("**/api/generate")
    row = page.evaluate("() => { const tr = document.querySelector('#drc-column tr[data-rule=route_route_clearance]'); return [tr.className, tr.innerText]; }")
    check("an injected DRC failure shows FAIL with the measured value, the card is marked, downloads are disabled",
          row[0] == "is-fail" and "0.150 mm" in row[1] and "FAIL" in row[1] and "3 violations" in row[1]
          and page.evaluate("() => document.querySelector('#columnCard').classList.contains('has-drc-failure')") and all(downloads_disabled(page)), row)
    page.screenshot(path=f"{SHOTS}/drc_failure.png", full_page=True)
    # the issue's "Column FPC DRC" is a button (the review of 2026-12-14, 3.3): it opens the folded panel at that board's
    # table and leaves the address, and so the mode, as it is; an unknown hash (#drc-row) keeps the mode too
    page.evaluate("() => { document.getElementById('drcPanel').open = false; scrollTo(0, 0); }")
    page.click("#summary [data-drc=column]"); page.wait_for_timeout(200)
    drc_link = page.evaluate("""() => ({tag: document.querySelector('#summary [data-drc=column]').tagName, open: document.getElementById('drcPanel').open,
        hash: location.hash, mode: document.body.dataset.mode, top: Math.round(document.getElementById('drc-column').getBoundingClientRect().top), height: innerHeight})""")
    page.evaluate("() => { location.hash = '#drc-row'; }"); page.wait_for_timeout(200)
    drc_link["mode_after_hash"] = page.evaluate("() => document.body.dataset.mode")
    page.evaluate("() => { location.hash = '#rect'; }"); page.wait_for_timeout(200)
    check("a failed build's \"Column FPC DRC\" is a button that opens the design checks at the Column FPC's table; the address and the mode stay, and an unknown hash (#drc-row) keeps Rectangular",
          drc_link["tag"] == "BUTTON" and drc_link["open"] and drc_link["hash"] == "#rect" and drc_link["mode"] == "rect"
          and 0 <= drc_link["top"] < drc_link["height"] and drc_link["mode_after_hash"] == "rect", drc_link)
    # failures clear previous previews
    cases = [("json500", lambda r: r.fulfill(status=500, content_type="application/json", body=json.dumps({"ok": False, "code": "E_INTERNAL", "error": "boom"})), "E_INTERNAL"),
             ("html502", lambda r: r.fulfill(status=502, content_type="text/html", body="<h1>bad gateway</h1>"), "HTTP_502"),
             ("abort", lambda r: r.abort(), "E_NETWORK"),
             ("contract", lambda r: r.fulfill(status=200, content_type="application/json", body="{}"), "E_CLIENT_CONTRACT")]
    for name, handler, code in cases:
        page.click("#generate"); settle(page)  # a good build first
        page.route("**/api/generate", handler)
        page.fill("#rows", "13" if name != "json500" else "14")
        page.click("#generate"); settle(page)
        page.unroute("**/api/generate")
        INJECTED.append(name)
        cleared = page.evaluate("""() => ['rowPreview', 'columnPreview', 'rowPreview3d', 'columnPreview3d', 'stackedPreview', 'drcTables']
            .every(id => !document.getElementById(id).querySelector('svg, table'))""")
        check(f"failed generation ({name}) clears previews, assembly and DRC and shows {code}",
              cleared and code in status(page) and code in page.inner_text("#summary") and all(downloads_disabled(page)) and not stale(page), status(page)[:120])
        page.fill("#rows", "12")
    page.screenshot(path=f"{SHOTS}/failure_cleared.png")
    page.close()


def part_aria(browser):
    page = new_page(browser)
    boot(page)
    attrs = page.evaluate("""() => [...document.querySelectorAll('[role=tab]')].map(t => {
        const panel = document.getElementById(t.getAttribute('aria-controls'));
        return [t.id, t.getAttribute('aria-selected'), t.tabIndex, panel.getAttribute('role'), panel.getAttribute('aria-labelledby') === t.id, panel.hidden]; })""")
    ok = all(a[3] == "tabpanel" and a[4] and ((a[1] == "true") == (a[2] == 0) == (not a[5])) for a in attrs)
    check("tabs: aria-selected, roving tabindex, aria-controls -> tabpanel with aria-labelledby, inactive panel hidden", ok, attrs)
    # The tabs "3D view" then "2D view" (the user's request of 2026-11-06), the 2D view selected as the card opens.
    order = page.evaluate("() => [...document.querySelectorAll('#rowCard [role=tab]')].map(t => [t.id, t.textContent, t.getAttribute('aria-selected')])")
    check("tabs: 3D view first, then 2D view, the 2D view selected as the card opens", order == [["rowTab3d", "3D view", "false"], ["rowTab2d", "2D view", "true"]], order)
    page.focus("#rowTab2d"); page.keyboard.press("ArrowRight")
    s1 = page.evaluate("() => [document.activeElement.id, document.querySelector('#rowTab3d').getAttribute('aria-selected'), document.querySelector('#rowPreview').hidden]")
    page.keyboard.press("ArrowRight")
    s2 = page.evaluate("() => document.activeElement.id")
    page.keyboard.press("End"); s3 = page.evaluate("() => document.activeElement.id")
    page.keyboard.press("Home"); s4 = page.evaluate("() => document.activeElement.id")
    page.keyboard.press("ArrowLeft"); s5 = page.evaluate("() => document.activeElement.id")
    check("keyboard: ArrowRight selects/focuses the next tab (wrapping), End/Home/ArrowLeft work",
          s1 == ["rowTab3d", "true", True] and s2 == "rowTab2d" and s3 == "rowTab2d" and s4 == "rowTab3d" and s5 == "rowTab2d", [s1, s2, s3, s4, s5])
    labels = page.evaluate("() => [...document.querySelectorAll('svg[aria-label]')].map(s => s.getAttribute('aria-label'))")
    check("the six SVG copies have distinct aria-labels", len(labels) == 6 and len(set(labels)) == 6, labels)
    texts = page.evaluate("() => document.body.innerText")
    check("stale texts are gone (Phase 2 gating, Flexible 3D, '1 lanes')", "Phase 2" not in texts and "Flexible" not in texts and " 1 lanes" not in texts)
    # oblique view fits its pane (rigid tilt) for wide and tall boards
    cdp = page.context.new_cdp_session(page); cdp.send("DOM.enable"); cdp.send("Runtime.enable")
    for rows, cols in ((12, 32), (1, 32), (64, 1), (64, 32), (1, 1)):
        page.click("#rowTab2d"); page.click("#columnTab2d")
        page.fill("#rows", str(rows)); page.fill("#columns", str(cols)); page.click("#generate"); settle(page)
        for key in ("row", "column"):
            page.click(f"#{key}Tab3d"); page.wait_for_timeout(120)
            pane = page.evaluate(f"() => {{ const b = document.getElementById('{key}Preview3d').getBoundingClientRect(); return [b.left, b.top, b.right, b.bottom]; }}")
            # The board's outline and its coin for scale (fitOblique fits the two together: beside a 24.26 mm quarter a
            # 1 x 1 board is small, as it is).
            spans = []
            for selector in (f"#{key}Preview3d polygon.outline", f"#{key}Preview3d .coin-layer-top"):
                obj = cdp.send("Runtime.evaluate", {"expression": f"document.querySelector('{selector}')"})["result"]["objectId"]
                quads = cdp.send("DOM.getContentQuads", {"objectId": obj})["quads"]
                spans.append(([q[i] for q in quads for i in range(0, 8, 2)], [q[i] for q in quads for i in range(1, 8, 2)]))
            xs = spans[0][0] + spans[1][0]; ys = spans[0][1] + spans[1][1]
            clip = max(pane[0] - min(xs), pane[1] - min(ys), max(xs) - pane[2], max(ys) - pane[3], 0)
            span = max(max(xs) - min(xs), max(ys) - min(ys)); own = max(max(spans[0][0]) - min(spans[0][0]), max(spans[0][1]) - min(spans[0][1]))
            check(f"{rows}x{cols} {key}: oblique outline and coin inside the pane and not tiny (the two over 150 px, the outline over 60 px)",
                  clip < 1 and span > 150 and own > 60, f"overflow {clip:.1f}px span {span:.0f}px outline {own:.0f}px")
            if rows == 1 and cols == 32 and key == "column":
                page.locator("#columnCard").screenshot(path=f"{SHOTS}/oblique_1x32_column.png")
    page.close()


def part_downloads_and_http(browser):
    page = new_page(browser)
    exports = {}
    page.on("response", lambda r: exports.__setitem__(r.url.rsplit("/", 1)[-1], dict(r.headers)) if "/api/export/" in r.url and r.status == 200 else None)
    results = []
    page.on("response", lambda r: results.append(r.json()) if r.url.endswith("/api/generate") and r.request.method == "POST" else None)
    boot(page)
    result = results[-1]; build = result["manifest"]["build_id"]
    names = {}
    for selector in DOWNLOAD_SELECTORS:
        with page.expect_download() as info:
            page.click(selector)
        download = info.value
        path = f"{DOWNLOADS}/{download.suggested_filename}"
        download.save_as(path)
        names[selector] = (download.suggested_filename, path)
        settle(page)
    check("every download name starts with the build id", all(n.startswith(build + "-") for n, _ in names.values()), [n for n, _ in names.values()])
    for kind, selector in (("project", '[data-export="project"]'), ("top-gerber", '[data-export="top-gerber"]'), ("bottom-gerber", '[data-export="bottom-gerber"]'),
                           ("easyeda-pro", '[data-export="easyeda-pro"]')):
        header = exports[kind].get("content-disposition", "")
        check(f"{kind} ZIP saved under the Content-Disposition name", names[selector][0] in header, [names[selector][0], header])
    with zipfile.ZipFile(names['[data-export="easyeda-pro"]'][1]) as projects:
        members = projects.namelist()
    roles = {board["physical_side"]: board["role"] for board in result["boards"].values()}
    check("the EasyEDA Pro download is {build}-easyeda-pro.zip with one .epro2 per board and README_EASYEDA.txt",
          names['[data-export="easyeda-pro"]'][0] == f"{build}-easyeda-pro.zip"
          and sorted(member for member in members if member.endswith(".epro2")) == sorted(f"easyeda_pro/{build}-{side}-{roles[side]}.epro2" for side in ("top", "bottom"))
          and "easyeda_pro/README_EASYEDA.txt" in members, [names['[data-export="easyeda-pro"]'][0], members])
    with open(names['[data-download="layout"]'][1], encoding="utf-8") as handle:
        layout = json.load(handle)
    check("derived-layout download equals {format: manifest.layout_format, units: 'mm', boards} (key order kept)",
          list(layout) == ["format", "units", "boards"] and layout == {"format": result["manifest"]["layout_format"], "units": "mm", "boards": result["boards"]})
    with zipfile.ZipFile(names['[data-export="project"]'][1]) as bundle:
        member = json.loads(bundle.read("derived-layout.json"))
    check("and it equals the review bundle's derived-layout.json in value", member == layout)
    with open(names['[data-download="design"]'][1], encoding="utf-8") as handle:
        design = json.load(handle)
    with open(names['[data-download="manifest"]'][1], encoding="utf-8") as handle:
        manifest = json.load(handle)
    check("design and manifest downloads equal result.design and result.manifest", design == result["design"] and manifest == result["manifest"])
    # 503 twice then pass-through; 408 once
    count = {"n": 0}

    def busy(route):
        count["n"] += 1
        if count["n"] <= 2:
            route.fulfill(status=503, headers={"Retry-After": "1"}, content_type="application/json", body=json.dumps({"ok": False, "code": "E_HTTP_BUSY", "error": "busy"}))
        else:
            route.continue_()
    page.route("**/api/generate", busy)
    page.fill("#rows", "11"); page.click("#generate"); settle(page)
    page.unroute("**/api/generate")
    INJECTED.append("503")
    check("503 E_HTTP_BUSY with Retry-After is retried until the build succeeds", count["n"] == 3 and valid(page), [count["n"], status(page)[:80]])
    count["n"] = 0

    def timeout(route):
        count["n"] += 1
        if count["n"] == 1:
            route.fulfill(status=408, content_type="application/json", body=json.dumps({"ok": False, "code": "E_HTTP_TIMEOUT", "error": "slow"}))
        else:
            route.continue_()
    page.route("**/api/generate", timeout)
    page.fill("#rows", "12"); page.click("#generate"); settle(page)
    page.unroute("**/api/generate")
    INJECTED.append("408")
    check("408 E_HTTP_TIMEOUT is retried once", count["n"] == 2 and valid(page), count["n"])
    page.route("**/api/export/top-gerber", lambda r: r.fulfill(status=422, content_type="application/json", body=json.dumps(
        {"ok": False, "code": "E_EXPORT_BLOCKED", "error": "blocked", "validation": {"errors": [{"code": "E_ROWS_RANGE", "message": "rows", "field": "matrix.rows"}], "warnings": []}})))
    page.click('[data-export="top-gerber"]'); page.wait_for_timeout(500)
    page.unroute("**/api/export/top-gerber")
    INJECTED.append("422")
    check("422 E_EXPORT_BLOCKED shows its code and puts its validation into the summary",
          "Export failed: E_EXPORT_BLOCKED" in status(page) and "E_ROWS_RANGE" in page.inner_text("#summary"), status(page)[:100])
    # a late export does not overwrite the status of a newer build
    page.click("#generate"); settle(page)
    old = build_of(page)
    held = []
    page.route("**/api/export/project", lambda route: held.append(route))
    page.click('[data-export="project"]'); page.wait_for_timeout(300)
    page.fill("#rows", "10"); page.click("#generate"); settle(page)
    new = build_of(page)
    with page.expect_download() as info:
        held[0].continue_()
    page.unroute("**/api/export/project"); page.wait_for_timeout(400)
    final = status(page)
    check("an export finishing after a regenerate names the previous build and keeps the new build's note",
          info.value.suggested_filename.startswith(old) and "previous build " + old in final and new in final
          and new in page.inner_text("#downloadNote"), final)
    # field mapping of server errors (aliases, role mapping, alias values)
    def rewrite(route):
        response = route.fetch(); data = response.json()
        data["ok"] = False
        data["validation"]["errors"] = [
            {"code": "E_TAIL_SIDE", "message": "side", "field": "connector_side"},
            {"code": "E_ROLE_MAPPING", "message": "roles", "field": "role_mapping.top"},
            {"code": "E_CHANNEL_ORDER", "message": "order", "field": "scan_order"},
            {"code": "E_ROWS_RANGE", "message": "rows", "field": "row_num"},
            {"code": "E_CONNECTOR_PINS", "message": "pins", "field": "connector.column_pins"},
        ]
        data["validation"]["normalization"]["aliases_applied"] = [{"alias": "row_num", "field": "matrix.rows"}]
        for key in data["boards"]:
            data["boards"][key].pop("svg", None)
        route.fulfill(response=response, body=json.dumps(data))
    page.route("**/api/generate", rewrite)
    page.click("#generate"); settle(page)
    page.unroute("**/api/generate")
    marked = page.evaluate("() => ['connectorSide', 'rowLayer', 'scanOrder', 'rows', 'columnPins'].map(id => document.getElementById(id).getAttribute('aria-invalid'))")
    check("server errors map to inputs by field path (alias paths, role_mapping.top, aliases_applied, nested connector)", marked == ["true"] * 5, marked)
    page.click("#summary .field-link >> nth=3")
    check("summary entries focus their input", page.evaluate("() => document.activeElement.id") == "rows", page.evaluate("() => document.activeElement.id"))
    errors = console_errors(page, allowed=("status of 503", "status of 408", "status of 422"))
    check("no unexpected console errors (downloads/HTTP part)", not errors, errors)
    page.close()


SHOWN = """(ids) => ids.map(id => { const node = document.getElementById(id); return [id, Boolean(node && node.checkVisibility())]; })"""
# One step to a sensor (the user's request of 2026-11-02): rows, columns, pitch and Generate in sight; the rest under
# Advanced Customization, More options folded inside it.
BASIC_CONTROLS = ["rows", "columns", "pitchX", "pitchY", "generate"]
CUSTOMIZE_CONTROLS = ["name", "rowWidth", "columnWidth", "topTailLength", "bottomTailLength", "connectorSide"]
ADVANCED_CONTROLS = ["rowLayer", "scanOrder", "rowPins", "columnPins", "traceWidth", "traceSpace", "rowSides", "lockedRules", "profileBadge"]
FOLDS = ["formCustomize", "formAdvanced", "drcPanel", "moreFiles", "manufacturingNote"]


# The GitHub card's counts as app.py served them ("served"), none (null) or the two given; then the header's fit.
HEADER_COUNTS = """(counts) => { const card = document.querySelector('[data-gh-badge]'), stats = card.querySelector('[data-gh-stats]');
    const stars = card.querySelector('[data-gh-stars]'), forks = card.querySelector('[data-gh-forks]');
    window.servedCounts = window.servedCounts || [stats.hidden, stars.textContent, forks.textContent];
    const [hidden, starText, forkText] = counts === 'served' ? window.servedCounts : counts ? [false, ...counts] : [true, '', ''];
    stats.hidden = hidden; stars.textContent = starText; forks.textContent = forkText; }"""
# The gap from the title's text to the header's right (its first item, the look's toggle since 2026-11-06), and the
# boxes of the toggle and the community links ([width, height]).
HEADER_FIT = """() => { const range = document.createRange(); range.selectNodeContents(document.querySelector('.masthead h1'));
    const links = [...document.querySelectorAll('.masthead-link')], right = document.querySelector('.masthead-end').firstElementChild;
    return {gap: Math.round((right.getBoundingClientRect().left - range.getBoundingClientRect().right) * 10) / 10,
            overflow: document.documentElement.scrollWidth - document.documentElement.clientWidth,
            named: links.map(link => link.querySelector(':scope > span').checkVisibility()),
            sizes: [right, ...links].map(n => { const r = n.getBoundingClientRect(); return [Math.round(r.width * 10) / 10, Math.round(r.height * 10) / 10]; })}; }"""


def header_sizes_ok(width, sizes):
    """The header's right as large as the line has room for (the review of 2026-11-06): up to 410 px the toggle and the
    community links equal circles of 44, 40, 36 or 32 px by the width (styles.css), above it the toggle 44 x 44 and the
    community's pills 44 px tall."""
    if width <= 410:
        size = 44.0 if width > 394 else 40.0 if width > 382 else 36.0 if width > 370 else 32.0
        return sizes == [[size, size]] * 3
    return sizes[0] == [44.0, 44.0] and all(height == 44.0 for _, height in sizes[1:])


HEADER_LINE = """() => { const m = document.querySelector('.masthead'), H = m.getBoundingClientRect(), s = getComputedStyle(m);
    const toggle = document.getElementById('themeToggle').getBoundingClientRect(), lib = document.querySelector('.masthead-library').getBoundingClientRect();
    const last = [...document.querySelectorAll('.masthead-link')].at(-1).getBoundingClientRect();
    return {clear: Math.round((toggle.left - lib.right) * 10) / 10, pad: Math.round((H.right - last.right) * 10) / 10, padding: parseFloat(s.paddingRight),
            overflow: document.documentElement.scrollWidth - document.documentElement.clientWidth, height: Math.round(H.height),
            discord: document.querySelector('.masthead-discord > span').checkVisibility()}; }"""


def flip_a_check(route):
    """The real /api/generate reply with the Row FPC's first DRC rule failing (a failing build the UI must show)."""
    response = route.fetch()
    body = response.json()
    checks = body.get("boards", {}).get("row", {}).get("verification", {}).get("checks", {})
    if checks:
        first = next(iter(checks.values()))
        first["passed"] = False
        first["violation_count"] = 1
    route.fulfill(response=response, json=body)


def part_clean_interface(browser):
    """The rectangular mode as it opens, folded (no unfold()): rows, columns, pitch and Generate in sight, the rest under
    Advanced Customization with More options folded inside it (2026-11-02); the header without its old eyebrow and profile
    badge; a clean pass without the summary box, the design checks one line ("all N checks pass") and folded, the stacked
    view open with no legend or notes under it (2026-11-06), the other files and the ordering notes folded, the two Gerber ZIPs in sight; a failing check opens
    the design checks listing only the failing rules, "Show all checks" the rest."""
    page = new_page(browser, width=1440, folded=True)
    boot(page)
    shown = dict(page.evaluate(SHOWN, BASIC_CONTROLS + ADVANCED_CONTROLS))
    check("clean: the basic controls are in sight", all(shown[name] for name in BASIC_CONTROLS), shown)
    shown = dict(page.evaluate(SHOWN, BASIC_CONTROLS + CUSTOMIZE_CONTROLS + ADVANCED_CONTROLS))
    check("clean: the other controls are folded under Advanced Customization", not any(shown[name] for name in CUSTOMIZE_CONTROLS + ADVANCED_CONTROLS), shown)
    folds = page.evaluate("(ids) => ids.map(id => [id, document.getElementById(id).open])", FOLDS)
    check("clean: Advanced Customization, More options, the design checks, the other files and the ordering notes start folded",
          not any(open_ for _, open_ in folds), folds)
    page.click("#formCustomize > summary"); page.wait_for_timeout(100)
    opened = dict(page.evaluate(SHOWN, CUSTOMIZE_CONTROLS + ADVANCED_CONTROLS))
    check("clean: opening Advanced Customization shows its controls, More options still folded",
          all(opened[name] for name in CUSTOMIZE_CONTROLS) and not any(opened[name] for name in ADVANCED_CONTROLS), opened)
    page.click("#formAdvanced > summary"); page.wait_for_timeout(100)
    opened = dict(page.evaluate(SHOWN, ADVANCED_CONTROLS))
    check("clean: opening More options shows its controls", all(opened.values()), opened)
    header = page.inner_text(".masthead")
    check("clean: the header holds the title, its line on FlexiTac, the mode switch and the community links only",
          "LOCAL" not in header and "Generic Matrix" not in header and "FlexiTac-Gen" in header, header)
    # The user's requests of 2026-10-30: the title FlexiTac-Gen with a line on FlexiTac (the paper, the website), the mode
    # switch larger and right after them, its modes "Rectangular" and "Gen by Surface"; the page never says "CAD".
    # Since 2026-11-02 the title, the mode switch and the community links share one line, centred on the title (the
    # title block's own box is the grid's: display contents).
    title = page.evaluate("""() => { const block = document.querySelector('.masthead-title'); const m = document.getElementById('modePicker');
        const [a, b] = [block.querySelector('h1').getBoundingClientRect(), m.getBoundingClientRect()]; const span = m.querySelector('span');
        const mid = r => (r.top + r.bottom) / 2; const tag = block.querySelector('.masthead-tagline'); const head = document.querySelector('.masthead').getBoundingClientRect();
        return {title: document.title, h1: block.querySelector('h1').textContent, next: block.nextElementSibling === m, gap: b.left - a.right,
                middle: Math.abs(mid(a) - mid(b)), height: b.height, font: parseFloat(getComputedStyle(span).fontSize),
                community: [...document.querySelectorAll('.masthead-link')].map(l => [(l.querySelector('.masthead-gh-name') || l).textContent.trim(), l.href, l.target, l.rel, Math.abs(mid(l.getBoundingClientRect()) - mid(a)) < 2,
                  Boolean(l.querySelector('svg path'))]),
                linksRight: head.right - [...document.querySelectorAll('.masthead-link')].at(-1).getBoundingClientRect().right,
                tagLines: Math.round(tag.getBoundingClientRect().height / parseFloat(getComputedStyle(tag).lineHeight)), tagBelow: tag.getBoundingClientRect().top >= a.bottom,
                modes: [...m.querySelectorAll('span')].map(s => s.textContent), line: block.querySelector('.masthead-tagline').textContent.replace(/\\s+/g, ' ').trim(),
                links: [...block.querySelectorAll('a')].map(a => [a.textContent, a.href, a.target, a.rel])}; }""")
    check("clean: the title is FlexiTac-Gen (the page's; the tab's 'Rectangular · FlexiTac-Gen', UI review 2026-12-14 section 10), "
          "the mode switch right after it (beside it, under 48 px off) and large (at least 40 px tall, 16 px text), its modes Rectangular and Gen by Surface",
          title["title"] == "Rectangular · FlexiTac-Gen" and title["h1"] == "FlexiTac-Gen" and title["next"] and 0 <= title["gap"] < 48 and title["middle"] < 6
          and title["height"] >= 40 and title["font"] >= 16 and title["modes"] == ["Rectangular", "Gen by Surface"], title)
    check("clean: on the header's right FlexiTac's GitHub and Discord with their marks (as on flexitac.github.io), each in a new tab, "
          "centred on the title's line like the mode switch, at the header's right padding",
          title["community"] == [["FlexiTac", "https://github.com/FlexiTac/FlexiTac", "_blank", "noopener noreferrer", True, True],
                                 ["Discord", "https://discord.gg/6gw887Vxms", "_blank", "noopener noreferrer", True, True]]
          and 60 <= title["linksRight"] <= 80, title)
    # app.py writes the star and fork counts it read from GitHub into the page (none: the name alone); the page asks no other host.
    counts = page.evaluate("""() => { const card = document.querySelector('[data-gh-badge]'), stats = card.querySelector('[data-gh-stats]');
        return {hidden: stats.hidden, shown: stats.checkVisibility(), stars: card.querySelector('[data-gh-stars]').textContent,
                forks: card.querySelector('[data-gh-forks]').textContent, label: card.getAttribute('aria-label'),
                asked: performance.getEntriesByType('resource').some(e => e.name.includes('api.github.com'))}; }""")
    shown = (not counts["hidden"] and counts["shown"] and all(re.fullmatch(r"\d+|\d+(\.\d)?k", counts[key]) for key in ("stars", "forks"))
             and re.fullmatch(r"FlexiTac on GitHub: \d+ stars, \d+ forks", counts["label"] or ""))
    alone = counts["hidden"] and not counts["shown"] and counts["stars"] == counts["forks"] == "" and counts["label"] == "FlexiTac on GitHub"
    check("clean: under app.py the GitHub card shows the stars and forks app.py read from GitHub (or, without them, its name alone), "
          "and the page asks GitHub nothing", bool(shown or alone) and not counts["asked"], counts)
    check("clean: the line on FlexiTac under the title is one line at 1440 px", title["tagLines"] == 1 and title["tagBelow"], title)
    check("clean: the line under the title links FlexiTac to its paper and the FlexiTac website, each in a new tab",
          title["line"] == "A customizer for FlexiTac sensors. For assembly instructions and applications, see the FlexiTac website."
          and title["links"] == [["FlexiTac", "https://arxiv.org/abs/2604.28156", "_blank", "noopener noreferrer"],
                                 ["FlexiTac website", "https://flexitac.github.io/", "_blank", "noopener noreferrer"]], title)
    words = page.evaluate("""() => [document.title, document.body.innerText, ...[...document.querySelectorAll('[title], [aria-label], [placeholder]')]
        .flatMap(node => ['title', 'aria-label', 'placeholder'].map(name => node.getAttribute(name) || ''))].filter(text => /\\bCAD\\b/i.test(text))""")
    check("clean: the Rectangular mode's page never says CAD (its text in sight, the tab, tooltips and labels)", words == [], [word[:200] for word in words])
    total = page.inner_text("#drcTotal")
    check("clean: a clean pass shows no summary box, the status line and the design checks' one line",
          valid(page) and not page.is_visible("#summary") and total == "✓ all pass", (status(page), total))
    buttons = page.evaluate("() => [...document.querySelectorAll('[data-download], [data-export]')].map(b => [b.textContent.trim(), b.checkVisibility(), !b.disabled])")
    check("clean: the two Gerber ZIPs are in sight and enabled, the other five files folded under More files (enabled)",
          len(buttons) == 7 and [name for name, seen, _ in buttons if seen] == ["Top FPC Gerber ZIP", "Bottom FPC Gerber ZIP"] and all(ready for *_, ready in buttons), buttons)
    page.click("#moreFiles > summary"); page.wait_for_timeout(100)
    # The two Gerber ZIPs first and set off (the user's request of 2026-10-30): filled, bold (semibold, 600, as the other large
    # pills since the Apple-style theme of 2026-11-04, web/theme.css), taller than the others.
    # Advanced Customization's five saves under More files are Gen by Surface's (UI review 2026-12-14, 4.6): in Rectangular
    # not rendered at all (display none: not shown, not focusable, not announced), so the order is the buttons in sight.
    twins = page.evaluate("""() => [...document.querySelectorAll('#moreFiles [data-cad-save]')].map(b =>
        [b.textContent.trim(), b.checkVisibility(), getComputedStyle(b).display])""")
    check("clean: Advanced Customization's five saves (Gen by Surface's) are not rendered under More files in Rectangular",
          len(twins) == 5 and all(not seen and display == "none" for _, seen, display in twins), twins)
    order = page.evaluate("""() => [...document.querySelectorAll('.download-actions button')].filter(b => b.checkVisibility()).map(b => { const s = getComputedStyle(b);
        return [b.textContent.trim(), Number(s.fontWeight), s.backgroundColor, Math.round(b.getBoundingClientRect().height)]; })""")
    check("clean: the Top and Bottom FPC Gerber ZIPs come first among the downloads, filled, bold and taller than the others",
          len(order) == 7 and [name for name, *_ in order[:2]] == ["Top FPC Gerber ZIP", "Bottom FPC Gerber ZIP"] and all(weight >= 600 for _, weight, _, _ in order[:2])
          and all(fill != "rgb(255, 255, 255)" for _, _, fill, _ in order[:2]) and all(fill == "rgb(255, 255, 255)" for _, _, fill, _ in order[2:])
          and min(height for *_, height in order[:2]) > max(height for *_, height in order[2:]), order)
    # No legend or notes under it since the user's request of 2026-11-06 ("这部分的解释说明可以去掉").
    gone = page.evaluate("() => ['#assemblyLegend', '#onPartLegend', '#assemblyMore', '#assemblyNotes', '#assemblyRowBus', '.assembly-key']"
                         ".filter(s => document.querySelector(s))")
    check("clean: the stacked view open (the user's request of 2026-11-02), no legend or notes under it",
          page.is_visible("#stackedPreview .assembly-board") and gone == [] and "About this view" not in page.inner_text(".stacked-review"), gone)
    # Nor its caption ("Exploded 3D registration review · ...", the user's request of 2026-11-06), in either view.
    bare = [stacked_bare(page)]
    page.click('[data-assembly-mode="plan"]'); page.wait_for_timeout(200)
    bare.append(stacked_bare(page))
    page.click('[data-assembly-mode="exploded"]'); page.wait_for_timeout(200)
    check("clean: no caption in the stacked view, exploded or plan", all(ok for ok, _ in bare), bare)
    # Nor the board cards' layer legends since the user's request of 2026-11-06 ("这个部分也可以去掉,没必要的介绍"): each
    # card ends with its preview, rounded as the card's foot, in both looks.
    for look in ("diagram", "photo"):
        page.click(f'button[data-look="{look}"]'); page.wait_for_timeout(200)
        cards = page.evaluate("""() => ['rowCard', 'columnCard'].map(id => { const card = document.getElementById(id); const last = card.lastElementChild;
            return [last.className, getComputedStyle(last).borderBottomLeftRadius, Math.round(card.getBoundingClientRect().bottom - last.getBoundingClientRect().bottom),
                    Boolean(card.querySelector('.layer-legend, .swatch')), /Top copper|Coin for scale/.test(card.innerText)]; })""")
        check(f"clean: {look}: no layer legend under the board cards (2026-11-06), each ending with its preview, rounded as the card's foot",
              all(row[0] == "canvas-wrap" and row[1] != "0px" and row[2] <= 1 and not row[3] and not row[4] for row in cards), cards)
    page.set_viewport_size({"width": 900, "height": 1000}); page.wait_for_timeout(200)
    overflow = page.evaluate("() => document.documentElement.scrollWidth - document.documentElement.clientWidth")
    check("clean: no horizontal page overflow at 900 px", overflow <= 0, f"{overflow}px")
    # The header from 360 to 720 px (2026-11-04: from 521 to 544 px the GitHub card with its counts ran over the title's
    # end): with the counts app.py served, without counts and with four-character ones, the title's text 8 px or more
    # clear of the header's right (the look's toggle before the community links since 2026-11-06), no horizontal page
    # overflow, the links' icons alone up to 600 px and named above, but Discord's mark alone up to 630 px (the toggle's
    # room: with 9.9k counts the title ran into it at 601 px); up to 410 px the three circles as large as the line has
    # room for (44, 40, 36, 32 px; the review of 2026-11-06), every width from 360 to 410 px.
    misfits = []
    for counts in ("served", None, ["9.9k", "999"]):
        page.evaluate(HEADER_COUNTS, counts)
        for width in list(range(360, 411)) + list(range(412, 722, 2)):
            page.set_viewport_size({"width": width, "height": 1000})
            fit = page.evaluate(HEADER_FIT)
            if fit["gap"] < 8 or fit["overflow"] > 0 or fit["named"] != [width > 600, width > 630] or not header_sizes_ok(width, fit["sizes"]):
                misfits.append([counts, width, fit])
    page.evaluate(HEADER_COUNTS, "served")
    check("clean: from 360 to 720 px the title clears the header's right, the look's toggle first (with the counts served, none and "
          "9.9k / 999), no horizontal overflow, the community links' icons alone up to 600 px, Discord's up to 630 px; up to 410 px "
          "the three circles 44, 40, 36 or 32 px by the width", misfits == [], misfits[:6])
    # The one line from 1101 to 1240 px (2026-11-06): the Library link clear of the toggle (8 px or more), the community
    # links at the header's right padding, no overflow, with each set of counts; Discord's mark alone up to 1220 px.
    misfits = []
    for counts in ("served", None, ["9.9k", "999"]):
        page.evaluate(HEADER_COUNTS, counts)
        for width in range(1101, 1241, 3):
            page.set_viewport_size({"width": width, "height": 1000})
            line = page.evaluate(HEADER_LINE)
            if line["clear"] < 8 or line["pad"] < line["padding"] - 0.5 or line["overflow"] > 0 or line["discord"] != (width > 1220) or line["height"] != 104:
                misfits.append([counts, width, line])
    page.evaluate(HEADER_COUNTS, "served")
    check("clean: from 1101 to 1240 px the header one line (104 px), the Library link 8 px or more clear of the look's toggle, the community "
          "links within the right padding, no overflow (the counts served, none and 9.9k / 999), Discord's mark alone up to 1220 px", misfits == [], misfits[:6])
    page.set_viewport_size({"width": 1440, "height": 1000}); page.wait_for_timeout(100)
    page.route("**/api/generate", flip_a_check)
    page.fill("#rows", "11"); page.click("#regenerate" if page.is_visible("#regenerate") else "#generate"); settle(page)
    failing = page.evaluate("""() => { const panel = document.getElementById('drcPanel');
        const rows = [...panel.querySelectorAll('tbody tr')];
        return [panel.open, document.getElementById('drcTotal').textContent, rows.filter(r => r.checkVisibility()).map(r => r.className),
                document.getElementById('drcShowAll').checkVisibility()]; }""")
    check("clean: a failing check opens the design checks, listing only the failing rule, with Show all checks",
          failing[0] is True and failing[1].startswith("1 of ") and failing[2] == ["is-fail"] and failing[3] is True, failing)
    page.click("#drcShowAll"); page.wait_for_timeout(100)
    every = page.evaluate("() => [...document.querySelectorAll('#drcPanel tbody tr')].filter(r => !r.checkVisibility()).length")
    check("clean: Show all checks lists every rule", every == 0 and not page.is_visible("#drcShowAll"), every)
    page.unroute("**/api/generate")
    check("clean part: no console errors", not console_errors(page), console_errors(page))
    page.close()



# The header's Library link (gen.html and the Library, index.html, since 2026-11-16; the user's requests of 2026-11-05): the header's height, the link
# beside the mode switch (12 px after it) or on a line of its own, and the boxes of the header (the masthead, the title's
# text, the switch, the link, the community links, the line under the title) to compare the two pages.
LIBRARY_HEADER = """() => { const m = document.querySelector('.masthead .mode-picker'), lib = document.querySelector('.masthead-library');
    const box = r => [r.left, r.top, r.width, r.height].map(v => Math.round(v * 10) / 10);
    const range = document.createRange(); range.selectNodeContents(document.querySelector('.masthead h1'));
    const M = m.getBoundingClientRect(), L = lib.getBoundingClientRect(), H = document.querySelector('.masthead').getBoundingClientRect();
    return {mast: Math.round(H.height * 10) / 10, after: Math.round((L.left - M.right) * 10) / 10, beside: Math.abs((L.top + L.bottom) / 2 - (M.top + M.bottom) / 2) < 3,
            overflow: document.documentElement.scrollWidth - document.documentElement.clientWidth,
            boxes: [H, range.getBoundingClientRect(), M, L, ...[...document.querySelectorAll('#themeToggle, .masthead-link')].map(n => n.getBoundingClientRect()),
                    document.querySelector('.masthead-tagline').getBoundingClientRect()].map(box)}; }"""
# The masthead's height (px; Chromium on Linux, DejaVu Sans) with the link: as before it everywhere (from 1101 to 1130 px
# its one line kept with the grid's gaps 18 px; the review of 2026-11-05) but at 479 px and below, where the link takes
# its own line (+46).
LIBRARY_MAST = {1440: 104, 1200: 104, 1131: 104, 1130: 104, 1120: 104, 1110: 104, 1101: 104, 1100: 158, 900: 158, 800: 178, 601: 178,
                600: 178, 521: 178, 520: 173, 500: 173, 486: 173, 481: 173, 480: 173, 479: 219, 430: 219, 390: 239, 360: 239}
# The same header where the system font (system-ui, fontconfig's choice) is Noto Sans, narrower than DejaVu Sans (this
# machine since 2026-12; the review of 2026-12-14 found the table above failing on the unchanged page): the line under
# the title on one line from 760 px (800: 158), the link beside the switch down to 443 px (479: 173); the rest the same.
LIBRARY_MAST_NOTO = {**LIBRARY_MAST, 800: 158, 479: 173}
# The narrowest width with the link beside the mode switch, by the system font.
LIBRARY_BESIDE_FROM = {"Noto Sans": 443}


def system_font():
    """The family Chromium on Linux takes for system-ui (fontconfig), or "" where fc-match is missing."""
    try:
        return subprocess.run(["fc-match", "-f", "%{family}", "system-ui"], capture_output=True, text=True, timeout=10).stdout.split(",")[0].strip()
    except (OSError, subprocess.SubprocessError):
        return ""
# Below 360 px (an iPhone SE with Display Zoom: 320; the review of 2026-11-05): the header within the window's 20 px gutters
# and the title clear of the community links, on both pages (styles.css's and theme.css's rules below 360 px); and from
# 360 to 374 px (the review of 2026-11-06: the mode switch had left 5 to 15 px on its right there).
LIBRARY_NARROW = (374, 370, 365, 360, 359, 340, 320)


def narrow_header(page, page_overflow=False):
    """The widths of LIBRARY_NARROW where the header leaves the window's 20 px gutters, the title runs within 8 px of the
    community links or (``page_overflow``) the page scrolls sideways: [[width, the header's right, the gap, the overflow]]."""
    misfits = []
    for width in LIBRARY_NARROW:
        page.set_viewport_size({"width": width, "height": 1000}); page.wait_for_timeout(40)
        header, fit = page.evaluate(LIBRARY_HEADER), page.evaluate(HEADER_FIT)
        right = max(box[0] + box[2] for box in header["boxes"][1:])
        if right > width - 20 + 0.5 or fit["gap"] < 8 or (page_overflow and header["overflow"] > 0):
            misfits.append([width, right, fit["gap"], header["overflow"]])
    return misfits


def part_library_header(browser):
    """The header's Library link (the user's requests of 2026-11-05): on gen.html right after the mode switch, 12 px after it
    and on its line from 480 to 1440 px, on a line of its own below (the user accepted +46 px at 480 px and below); the
    header 104 px at 1440 px and as before everywhere else (1101 to 1130 px included); below 360 px the header within the
    window and the title clear of the community links; the link opens the Library in the same tab (the user's request of
    2026-11-15: no new tab, no other page opened; Back comes back to the generator), at ./ since the Library is the first
    page (the user's decision of 2026-11-16; library.html before).  The Library's header has
    the same geometry (within 0.5 px at 1440, 900, 600 and 390 px), passes the 360-720 px sweep too, and below 360 px
    the page itself does not scroll sideways."""
    page = new_page(browser, width=1440, folded=True)
    boot(page)
    misfits, index_boxes = [], {}
    font = system_font()
    for width, mast in (LIBRARY_MAST_NOTO if font == "Noto Sans" else LIBRARY_MAST).items():
        page.set_viewport_size({"width": width, "height": 1000}); page.wait_for_timeout(40)
        header = page.evaluate(LIBRARY_HEADER)
        index_boxes[width] = header["boxes"]
        beside = width >= LIBRARY_BESIDE_FROM.get(font, 480)
        if abs(header["mast"] - mast) > 0.5 or header["beside"] != beside or (beside and header["after"] != 12) or header["overflow"] > 0:
            misfits.append([width, header["mast"], header["beside"], header["after"], header["overflow"]])
    check(f"library header: on gen.html the Library link 12 px after the mode switch, on its line from {LIBRARY_BESIDE_FROM.get(font, 480)} to 1440 px and on its own "
          f"below; the header 104 px at 1440 px and as before everywhere but there (+46 px) (system font {font or 'unknown'})", misfits == [], misfits[:6])
    narrow = narrow_header(page)
    check("library header: below 375 px (374 to 360, 359, 340, 320) gen.html's header within the window, the title clear of the community links",
          narrow == [], narrow[:3])
    page.set_viewport_size({"width": 1440, "height": 1000}); page.wait_for_timeout(60)
    link = page.evaluate("() => { const a = document.querySelector('.masthead-library'); return [a.textContent, a.getAttribute('href'), a.target, a.rel, a.title, a.classList.contains('masthead-link')]; }")
    # The same tab (the user's request of 2026-11-15, "改成直接跳过去 不重开页面"): the click opens no page, this one goes to
    # the Library, and Back comes back to the generator.
    pages = []
    page.context.on("page", lambda opened: pages.append(opened))
    with page.expect_navigation():
        page.click(".masthead-library")
    page.wait_for_load_state()
    there = page.url
    page.go_back(); page.wait_for_load_state()
    check("library header: the link reads Library and opens the Library (./, the first page since 2026-11-16) in the same tab (no target, "
          "no other page), its title without '(opens in a new tab)'; Back comes back to the generator",
          link == ["Library", "./", "", "", "Sensors already fitted to open-source grippers", False]
          and there == URL and not pages and page.url == RECT_URL, (link, there, len(pages), page.url))
    page.close()
    page = new_page(browser, width=1440, folded=True)
    page.goto(URL)
    wait_until(page, "() => document.querySelectorAll('.lib-card').length > 0", 30)
    differs = []
    for width in (1440, 900, 600, 390):
        page.set_viewport_size({"width": width, "height": 1000}); page.wait_for_timeout(60)
        boxes = page.evaluate(LIBRARY_HEADER)["boxes"]
        if any(abs(a - b) > 0.5 for one, other in zip(boxes, index_boxes[width]) for a, b in zip(one, other)) or len(boxes) != len(index_boxes[width]):
            differs.append([width, boxes, index_boxes[width]])
    check("library header: the Library's header has gen.html's geometry (within 0.5 px at 1440, 900, 600 and 390 px)", differs == [], differs[:2])
    misfits = []
    for width in list(range(360, 411)) + list(range(412, 722, 2)):
        page.set_viewport_size({"width": width, "height": 1000})
        fit = page.evaluate(HEADER_FIT)
        if fit["gap"] < 8 or fit["overflow"] > 0 or fit["named"] != [width > 600, width > 630] or not header_sizes_ok(width, fit["sizes"]):
            misfits.append([width, fit])
    check("library header: on the Library from 360 to 720 px the title clears the header's right (the look's toggle first), no horizontal "
          "overflow, up to 410 px the three circles as on the generator", misfits == [], misfits[:6])
    narrow = narrow_header(page, page_overflow=True)
    check("library header: below 375 px (374 to 360, 359, 340, 320) the Library's header within the window, the title clear of the links, the page "
          "not scrolling sideways", narrow == [], narrow[:3])
    check("library header: no console errors", not console_errors(page), console_errors(page))
    page.close()

# The FlexiTac team's footer on the generator (the user's request of 2026-11-15): its links (text, address, target, rel),
# its headings, the boxes of <main>, the guide and the footer at the page's end, and the guide's top halfway down.
FOOTER_LINKS = """() => { const f = document.querySelector('footer.site-footer'); if (!f) return null;
  const box = n => (r => [r.left, r.top, r.width, r.height].map(v => Math.round(v * 10) / 10))(n.getBoundingClientRect());
  const guide = document.getElementById('flowGuide');
  return {links: [...f.querySelectorAll('a')].map(a => [a.textContent, a.getAttribute('href'), a.target, a.rel]),
          headings: [...f.querySelectorAll('h2')].map(h => h.textContent), shown: f.checkVisibility(), main: box(document.querySelector('main')),
          footer: box(f), guide: guide.checkVisibility() ? box(guide) : null, guideSticky: getComputedStyle(guide).position}; }"""
FOOTER_WANT = [["Maintained by the FlexiTac Team", "https://flexitac.github.io/", "_blank", "noopener"],
               ["GitHub", "https://github.com/FlexiTac/FlexiTac", "_blank", "noopener noreferrer"],
               ["Discord", "https://discord.gg/6gw887Vxms", "_blank", "noopener noreferrer"],
               ["YouTube", "https://www.youtube.com/watch?v=HYmMbsrwWFA", "_blank", "noopener noreferrer"],
               ["binghao.huang@columbia.edu", "mailto:binghao.huang@columbia.edu", "", ""]]


# Gen by Surface's default part loaded and its sensor built (or stopped), nothing in flight: cad_checks.DEFAULT_SETTLED.
GEN_SETTLED = """() => { const s = JSON.parse(document.getElementById('cadState').textContent);
    return ['loaded', 'skipped', 'failed'].includes(s.default_part) && !['pending', 'running'].includes(s.default_build) && s.busy.length === 0
      && s.pending_build === null && (s.default_part !== 'loaded' || s.mesh !== null); }"""


def part_footer(browser):
    """The FlexiTac team's footer on the generator (the user's request of 2026-11-15), under both modes at 1440 x 900 and
    390 x 844: Awesome-FlexiTac's links (the team's site, GitHub, Discord and YouTube each in a new tab, the mail a mailto:
    link) and headings, right under <main> (its top <main>'s bottom) and the page's end; in Gen by Surface the guide still
    sticky at 1440 px (its top 0 halfway down the page) and at the page's end its bottom on <main>'s, never over the footer
    (its layout above the footer as before); a click on GitHub opens a new page, this one staying; no console error."""
    page = new_page(browser, width=1440, height=900, folded=True)
    misses = []
    for width, height in ((1440, 900), (390, 844)):
        page.set_viewport_size({"width": width, "height": height})
        for mode, url in (("Gen by Surface", GEN_URL), ("Rectangular", RECT_URL)):
            page.goto(url)
            settle(page)
            # (Gen by Surface's default part and its sensor on the part arrive after the build: its build waited for (the
            # review of 2026-11-16: under load the build outlasted the scrolls below, the page 1085 px tall at 1440 px and
            # the guide's "middle" read at -185 px), then scrolled to the end until the page's height holds.)
            if mode == "Gen by Surface":
                wait_until(page, GEN_SETTLED, 120)
            for _ in range(20):
                height_before = page.evaluate("() => document.documentElement.scrollHeight")
                page.evaluate("() => window.scrollTo(0, document.documentElement.scrollHeight)"); page.wait_for_timeout(250)
                if page.evaluate("() => document.documentElement.scrollHeight") == height_before and page.evaluate("() => Math.abs(scrollY + innerHeight - document.documentElement.scrollHeight) < 1"):
                    break
            end = page.evaluate(FOOTER_LINKS)
            middle = None
            if mode == "Gen by Surface" and width == 1440:
                page.evaluate("() => window.scrollTo(0, document.documentElement.scrollHeight / 3)"); page.wait_for_timeout(120)
                middle = page.evaluate(FOOTER_LINKS)
            ok = (end and end["shown"] and end["links"] == FOOTER_WANT and end["headings"] == ["Maintained by the FlexiTac Team", "Community", "Contact"]
                  and abs(end["footer"][1] - (end["main"][1] + end["main"][3])) <= 1.5 and abs(end["footer"][1] + end["footer"][3] - height) <= 1.5)
            if mode == "Gen by Surface" and width == 1440:
                ok = ok and end["guideSticky"] == "sticky" and end["guide"] and end["guide"][1] + end["guide"][3] <= end["footer"][1] + 0.5 \
                    and middle and middle["guide"] and abs(middle["guide"][1]) <= 0.5
            if not ok:
                misses.append([width, mode, end, middle])
    check("footer: on the generator under both modes (1440 and 390 px) Awesome-FlexiTac's links, each in a new tab but the mail, and headings, "
          "right under <main> and at the page's end; Gen by Surface's guide still sticky above it, never over it", misses == [], misses[:2])
    page.set_viewport_size({"width": 1440, "height": 900})
    page.goto(GEN_URL); settle(page)
    page.evaluate("() => window.scrollTo(0, document.documentElement.scrollHeight)")
    opened = []
    page.context.on("page", lambda other: opened.append(other))
    page.context.route("https://github.com/**", lambda route: route.fulfill(status=200, content_type="text/html", body="<!doctype html><title>GitHub</title>"))
    page.click("footer.site-footer a[href='https://github.com/FlexiTac/FlexiTac']")
    page.wait_for_timeout(500)
    check("footer: GitHub opens in a new page, the generator staying where it is", len(opened) == 1 and page.url == GEN_URL, [len(opened), page.url])
    for other in opened:
        other.close()
    check("footer: no console errors", not console_errors(page), console_errors(page))
    page.close()

# The look, its pressed buttons, then the outline's fill and the ENIG's display in the 2D preview, the oblique view and the
# stacked view's lower board.
LOOK_STATE = """() => { const svgs = ['#rowPreview svg', '#rowCard .oblique-board svg', '#stackedPreview .assembly-board.is-lower svg'].map(s => document.querySelector(s));
    return [document.body.dataset.look, [...document.querySelectorAll('button[data-look]')].filter(b => b.getAttribute('aria-pressed') === 'true').map(b => b.dataset.look),
            svgs.map(svg => [getComputedStyle(svg.querySelector('.outline')).fill, getComputedStyle(svg.querySelector('.lk-gold')).display])]; }"""


def part_looks(browser):
    """The looks (app.js setLook): Photo by default (the outline the photo's open PI #df8401 under the coverlay, the look's
    extra layers shown) in the 2D preview, the oblique view and the stacked view's boards; Diagram the server SVG's own
    colours (the extra layers hidden); the choice kept across a reload; in Photo the exploded view's pin-1 rings placed and
    drawn as in Diagram."""
    page = new_page(browser, width=1440)
    boot(page)
    look = page.evaluate(LOOK_STATE)
    check("looks: Photo by default, its button pressed, the outline the photo's open PI and the ENIG shown in every view",
          look[0] == "photo" and look[1] == ["photo"] and all(view == ["rgb(223, 132, 1)", "inline"] for view in look[2]), look)
    # The switch sits in the Row FPC card's title row, at its right, with no row of its own (UI review 2026-12-14, 5.7).
    place = page.evaluate("""() => { const bar = document.querySelector('.look-bar'), title = document.getElementById('rowTitle').getBoundingClientRect();
        const box = bar.getBoundingClientRect(), heads = ['rowCard', 'columnCard'].map(id => document.querySelector('#' + id + ' > header').getBoundingClientRect().height);
        return [bar.parentElement.matches('#rowCard > header'), box.left > title.right, box.top < title.bottom && box.bottom > title.top, heads[0] === heads[1]]; }""")
    check("looks: the switch in the Row FPC card's title row, right of the title, the two cards' headers level", place == [True] * 4, place)
    page.click('button[data-look="diagram"]'); page.wait_for_timeout(200)
    diagram = page.evaluate(LOOK_STATE)
    check("looks: Diagram gives the server SVG's colours and hides the look's layers in every view",
          diagram[0] == "diagram" and diagram[1] == ["diagram"] and all(view == ["rgb(244, 215, 161)", "none"] for view in diagram[2]), diagram)
    page.reload(); settle(page)
    kept = page.evaluate(LOOK_STATE)
    check("looks: the choice is kept across a reload", kept[0] == "diagram" and kept[1] == ["diagram"], kept)
    page.click('button[data-look="photo"]'); page.wait_for_timeout(200)
    check("looks: back to Photo", page.evaluate(LOOK_STATE)[0] == "photo")
    page.evaluate("() => document.querySelector('#stackedPreview').scrollIntoView({block: 'center'})"); page.wait_for_timeout(200)
    mode = page.evaluate("() => document.getElementById('stackedPreview').dataset.mode")
    check("looks: the stacked view opens in Exploded 3D", mode == "exploded", mode)
    problems, rings = stacked_pin1(page)
    check("looks: in Photo the two boards' pin-1 rings differ in colour, do not overlap, neither takes in the other board's triangle and each rounds its own",
          problems == [], (problems, rings))
    shaped, shapes = pin1_shapes(page)
    check("looks: in Photo each pin-1 ring drawn as its board's ring lies on screen", shaped == [], (shaped, shapes))
    page.locator(".stacked-review").screenshot(path=f"{SHOTS}/stacked_exploded_photo.png")
    check("looks part: no console errors", not console_errors(page), console_errors(page))
    page.close()


ORBIT_STATE = """() => { const view = document.getElementById('stackedPreview');
    return [view.dataset.orbit || '', getComputedStyle(view.querySelector('.assembly-camera')).transform, document.getElementById('stackedReset').hidden]; }"""


def part_stacked_orbit(browser):
    """The exploded view turns with the mouse (app.js attachOrbit): a drag across turns the stack in its plane and a drag
    down tilts it toward the view from above (0.4 degrees a pixel), the tilt held between straight above and from under
    the stack; the pin-1 rings drawn on the boards as they now lie and placed again once the drag ends; the arrow keys
    turn it by 5 degrees and 0 or a double click sets it back to 57 / -20 degrees; the angles held across a new design;
    the plan view keeps still and hides Reset view, which (in the 3D view's top right since 2026-11-06, the drag hint hidden)
    takes it home as 0 does."""
    page = new_page(browser, width=1440)
    boot(page)
    page.evaluate("() => document.querySelector('#stackedPreview').scrollIntoView({block: 'center'})")
    home = page.evaluate(ORBIT_STATE)
    box = page.locator("#stackedPreview").bounding_box()
    x, y = box["x"] + box["width"] / 2, box["y"] + box["height"] / 2
    page.mouse.move(x, y); page.mouse.down(); page.mouse.move(x + 60, y + 25, steps=6); page.mouse.move(x + 120, y + 50, steps=6); page.mouse.up()
    page.wait_for_timeout(150)
    turned = page.evaluate(ORBIT_STATE)
    check("orbit: a drag 120 px right and 50 px down turns the exploded view to tilt 37, spin -68 degrees (Reset view shown)",
          home[0] == "" and turned[0] == "37,-68" and turned[1] != home[1] and turned[2] is False, (home, turned))
    problems, rings = stacked_pin1(page)
    check("orbit: after the drag the two pin-1 rings are placed again, apart, each round its own triangle",
          problems == [], (problems, rings))
    shaped, shapes = pin1_shapes(page)
    check("orbit: after the drag each pin-1 ring is drawn as its board's ring lies on screen", shaped == [], (shaped, shapes))
    page.mouse.move(x, y); page.mouse.down(); page.mouse.move(x, y - 400, steps=8); page.mouse.up(); page.wait_for_timeout(150)
    low = page.evaluate(ORBIT_STATE)[0]
    for _ in range(2):
        page.mouse.move(x, y); page.mouse.down(); page.mouse.move(x, y + 400, steps=8); page.mouse.up()
    page.wait_for_timeout(150)
    high = page.evaluate(ORBIT_STATE)[0]
    check("orbit: the tilt is held between 0 (straight above) and 180 degrees (from under the stack)", low == "180,-68" and high == "0,-68", (low, high))
    page.focus("#stackedPreview"); page.keyboard.press("ArrowLeft"); page.keyboard.press("ArrowUp"); page.wait_for_timeout(150)
    keys = page.evaluate(ORBIT_STATE)[0]
    page.keyboard.press("0"); page.wait_for_timeout(150)
    reset = page.evaluate(ORBIT_STATE)
    check("orbit: ArrowLeft and ArrowUp turn it by 5 degrees, 0 sets it back to 57 / -20 (the view as it opened)",
          keys == "5,-63" and reset[0] == "57,-20" and reset[1] == home[1], (keys, reset, home))
    page.mouse.move(x, y); page.mouse.down(); page.mouse.move(x - 50, y, steps=5); page.mouse.up(); page.wait_for_timeout(150)
    page.fill("#rows", "8"); page.click("#regenerate" if page.is_visible("#regenerate") else "#generate"); settle(page)
    kept = page.evaluate(ORBIT_STATE)
    check("orbit: the angles hold across a new design", kept[0] == "57,0" and valid(page), kept)
    page.evaluate("() => document.querySelector('#stackedPreview').scrollIntoView({block: 'center'})")
    box = page.locator("#stackedPreview").bounding_box()
    x, y = box["x"] + box["width"] / 2, box["y"] + box["height"] / 2
    page.mouse.dblclick(x, y); page.wait_for_timeout(150)
    check("orbit: a double click sets it back to 57 / -20", page.evaluate(ORBIT_STATE)[0] == "57,-20", page.evaluate(ORBIT_STATE))
    page.focus("#stackedPreview"); page.keyboard.press("ArrowLeft"); page.keyboard.press("ArrowDown"); page.wait_for_timeout(150)
    turned = page.evaluate(ORBIT_STATE)[0]
    page.click("#stackedReset"); page.wait_for_timeout(150)
    check("orbit: Reset view (the 3D view's top right, 2026-11-06) sets it back to 57 / -20 as 0 does", turned == "52,-15"
          and page.evaluate(ORBIT_STATE)[0] == "57,-20", (turned, page.evaluate(ORBIT_STATE)))
    page.click('[data-assembly-mode="plan"]'); page.wait_for_timeout(200)
    before = page.evaluate(ORBIT_STATE)
    page.mouse.move(x, y); page.mouse.down(); page.mouse.move(x + 100, y + 100, steps=5); page.mouse.up(); page.wait_for_timeout(150)
    after = page.evaluate(ORBIT_STATE)
    check("orbit: the plan view keeps still under a drag and hides Reset view", before == after and after[1] == "none" and after[2] is True, (before, after))
    page.click('[data-assembly-mode="exploded"]'); page.wait_for_timeout(150)
    check("orbit part: no console errors", not console_errors(page), console_errors(page))
    page.close()


SIDE_AT_CENTRE = """(selector) => { const node = document.querySelector(selector); const box = node.getBoundingClientRect();
    const hit = document.elementFromPoint(box.left + box.width / 2, box.top + box.height / 2);
    return hit ? (hit.closest('.board-back-face') ? 'back' : hit.closest('svg') ? 'front' : 'none') : 'none'; }"""


def part_two_sided(browser):
    """The 3D views draw each single-sided FPC's two sides (app.js boardBackSvg, backFace): its copper side where that
    faces the camera, else its polyimide with the copper seen through it, the stiffener outermost and no coverlay window
    or ENIG: the stacked view's top FPC (turned over, copper down) shows its polyimide from above and the bottom FPC its
    copper; seen from under the stack the bottom FPC shows its polyimide.  The board cards' oblique views turn with the
    mouse as the stacked view does (0.4 degrees a pixel, double click back to 56 / -22 degrees), each board showing its
    other side once turned over."""
    page = new_page(browser, width=1440, height=1000)
    boot(page)
    page.evaluate("() => document.querySelector('#stackedPreview').scrollIntoView({block: 'center'})"); page.wait_for_timeout(200)
    backs = page.evaluate("""() => [...document.querySelectorAll('#stackedPreview .assembly-board')].map(board => {
        const back = board.querySelector('.board-back-face svg');
        return [board.classList.contains('is-upper') ? 'upper' : 'lower', Boolean(back), back ? back.querySelectorAll('.opening, .pin1-marker, .view-label').length : -1,
                back ? back.getAttribute('aria-hidden') : null]; })""")
    check("two sides: each stacked board has its polyimide side, without coverlay windows, pin-1 marker or label, hidden from assistive tech",
          sorted(backs) == [["lower", True, 0, "true"], ["upper", True, 0, "true"]], backs)
    upper, lower = page.evaluate(SIDE_AT_CENTRE, "#stackedPreview .assembly-board.is-upper"), page.evaluate(SIDE_AT_CENTRE, "#stackedPreview .assembly-board.is-lower")
    check("two sides: from above the turned-over top FPC shows its polyimide side", upper == "back", (upper, lower))
    box = page.locator("#stackedPreview").bounding_box(); x, y = box["x"] + box["width"] / 2, box["y"] + box["height"] / 2
    page.mouse.move(x, y); page.mouse.down(); page.mouse.move(x, y - 260, steps=8); page.mouse.up(); page.wait_for_timeout(300)
    below = page.evaluate(SIDE_AT_CENTRE, "#stackedPreview .assembly-board.is-lower")
    check("two sides: from under the stack the bottom FPC shows its polyimide side", below == "back", below)
    page.dblclick("#stackedPreview"); page.wait_for_timeout(200)
    page.click("#rowTab3d"); page.wait_for_timeout(200)
    page.evaluate("() => document.querySelector('#rowCard').scrollIntoView({block: 'center'})"); page.wait_for_timeout(200)
    home = page.evaluate(SIDE_AT_CENTRE, "#rowCard .oblique-board")
    pane = page.locator("#rowPreview3d").bounding_box(); px, py = pane["x"] + pane["width"] / 2, pane["y"] + pane["height"] / 2
    page.mouse.move(px, py); page.mouse.down(); page.mouse.move(px + 150, py - 250, steps=8); page.mouse.up(); page.wait_for_timeout(400)
    turned = page.evaluate("() => document.getElementById('rowPreview3d').dataset.orbit")
    side = page.evaluate(SIDE_AT_CENTRE, "#rowCard .oblique-board")
    check("two sides: the Row FPC's oblique view turns with the mouse (to tilt 156, spin -82) and then shows its polyimide side",
          home == "front" and turned == "156,-82" and side == "back", (home, turned, side))
    page.dblclick("#rowPreview3d"); page.wait_for_timeout(300)
    check("two sides: a double click sets the oblique view back to 56 / -22 degrees, its copper side in front",
          page.evaluate("() => document.getElementById('rowPreview3d').dataset.orbit") == "56,-22" and page.evaluate(SIDE_AT_CENTRE, "#rowCard .oblique-board") == "front")
    check("two sides part: no console errors", not console_errors(page), console_errors(page))
    page.close()


# The page names its files relative to itself, so the static site also works under a subpath.
COIN_HREF = "static/vendor/coin/us-quarter-obverse.jpg"
COIN_2D = r"""(selector) => { const svg = document.querySelector(selector); const coin = svg && svg.querySelector(':scope > .coin-ref');
    if (!coin) return null;
    const board = svg.querySelector(':scope > g[transform]'); const kids = [...svg.children];
    const [x, y, w, h] = svg.getAttribute('viewBox').trim().split(/\s+/).map(Number);
    const photo = coin.querySelector('image.coin-photo'); const box = photo.getBBox();
    const [cx, cy, r] = [box.x + box.width / 2, box.y + box.height / 2, box.width / 2];
    const m = board.transform.baseVal.consolidate().matrix; let clear = Infinity; let inside = false;
    for (const polygon of board.querySelectorAll(':scope > .outline')) {
      const v = polygon.getAttribute('points').trim().split(/[\s,]+/).map(Number); const p = [];
      for (let i = 0; i + 1 < v.length; i += 2) p.push([m.a * v[i] + m.c * v[i + 1] + m.e, m.b * v[i] + m.d * v[i + 1] + m.f]);
      for (let i = 0, j = p.length - 1; i < p.length; j = i, i += 1) {
        const [[x0, y0], [x1, y1]] = [p[j], p[i]]; const [dx, dy] = [x1 - x0, y1 - y0];
        if ((y1 > cy) !== (y0 > cy) && cx < x0 + (cy - y0) * dx / dy) inside = !inside;
        const t = Math.max(0, Math.min(1, ((cx - x0) * dx + (cy - y0) * dy) / (dx * dx + dy * dy)));
        clear = Math.min(clear, Math.hypot(x0 + t * dx - cx, y0 + t * dy - cy) - r);
      }
    }
    const outline = board.querySelector('.outline');
    return {r: +r.toFixed(3), right: +(x + w - cx - r).toFixed(3), bottom: +(y + h - cy - r).toFixed(3), under: kids.indexOf(coin) < kids.indexOf(board), placed: coin.querySelectorAll('[transform]').length,
            clear: +clear.toFixed(3), inside, href: photo.getAttribute('href'), clip: photo.getAttribute('clip-path'),
            ratio: photo.getBoundingClientRect().width / outline.getBoundingClientRect().width, outlineMm: outline.getBBox().width * Math.hypot(m.a, m.b)}; }"""
# Where a 2D view's coin and board lie in their window (CSS px): the coin's gaps to the window's right and bottom edges,
# the board's centre from the window's, the SVG's padding and its scale (px per mm).
COIN_WINDOW = r"""(id) => { const pane = document.getElementById(id); const svg = pane.querySelector('svg');
    const photo = svg.querySelector(':scope > .coin-ref image.coin-photo'); const outline = svg.querySelector(':scope > g[transform] > .outline');
    if (!photo || !outline) return null;
    const [p, c, o] = [pane.getBoundingClientRect(), photo.getBoundingClientRect(), outline.getBoundingClientRect()];
    const style = getComputedStyle(svg); const box = svg.getAttribute('viewBox').trim().split(/\s+/).map(Number);
    const inner = svg.getBoundingClientRect().height - parseFloat(style.paddingTop) - parseFloat(style.paddingBottom);
    return {right: +(p.right - c.right).toFixed(2), bottom: +(p.bottom - c.bottom).toFixed(2), padding: parseFloat(style.paddingRight),
            scale: inner / box[3], centre: +((o.left + o.right) / 2 - (p.left + p.right) / 2).toFixed(2), coinPx: +c.width.toFixed(2)}; }"""
# A 3D view's coin: its layers, how far below the boards its plane lies and its face above it (CSS px, from the computed
# transforms' m43), its gleam's angle and the view's spin, and what lies on top at its face's centre and at eight points
# half way to its projected edge.
COIN_3D = r"""(scope) => { const plane = document.querySelector(`${scope} .coin-plane`); if (!plane) return null;
    const z = node => new DOMMatrixReadOnly(getComputedStyle(node).transform === 'none' ? undefined : getComputedStyle(node).transform).m43;
    const layers = [...plane.children].map(n => n.getAttribute('class').replace('coin-layer coin-layer-', ''));
    const top = plane.querySelector('.coin-layer-top'); const box = top.getBoundingClientRect();
    const hold = document.createElement('style'); hold.textContent = '.coin-plane, .coin-plane * { pointer-events:auto !important; }'; document.head.append(hold);
    const hits = [[0, 0], ...Array.from({length: 8}, (_, k) => [Math.cos(k * Math.PI / 4) * 0.45, Math.sin(k * Math.PI / 4) * 0.45])].map(([u, v]) => {
      // the topmost element there that is not one of the coin's containers (the 3D views' cameras paint nothing)
      const hit = document.elementsFromPoint(box.left + box.width * (0.5 + u / 2), box.top + box.height * (0.5 + v / 2)).find(n => !n.contains(plane));
      return hit && hit.closest('.coin-plane') === plane ? 'coin' : hit ? (hit.closest('svg') ? hit.closest('svg').getAttribute('class') || 'board' : hit.localName) : 'none'; });
    hold.remove();
    const angle = getComputedStyle(plane.querySelector('.coin-layer-gleam')).backgroundImage.match(/^linear-gradient\((-?[\d.]+)deg/);
    const spin = parseFloat(getComputedStyle(plane).getPropertyValue('--coin-spin'));
    return {layers: layers.join(','), plane: +z(plane).toFixed(2), gleam: angle ? Number(angle[1]) : 180, spin, top: +z(top).toFixed(2), expected: +(1.75 / 28.26 * plane.offsetWidth).toFixed(2),
            hidden: getComputedStyle(plane.querySelector('.coin-layer-cast')).backfaceVisibility,
            href: top.querySelector('image').getAttribute('href'), hits: hits.join(',')}; }"""
COIN_PHOTO = """async (href) => { const reply = await fetch(href); const bytes = (await reply.arrayBuffer()).byteLength;
    return [reply.status, reply.headers.get('content-type'), bytes]; }"""


def part_coin(browser):
    """A coin for scale in every view of a board (the user's requests of 2026-10-30): a US quarter (24.26 mm) whose face
    is the US Mint's photo (web/vendor/coin), drawn to scale in the board's millimetres.  In the 2D views it lies under the
    board (drawn before it) at the bottom right of its window (2026-10-31: the view's box takes the window's shape, the
    board centred at its scale), 0.6 mm in from its edges, at least 2 mm clear of the outline (the view grows to hold it),
    there again after a resize, and moving with the scene when zoomed.  In the oblique and stacked 3D views it lies on a plane of its own below the boards
    (28 / 56 px), as thick as a quarter (1.75 mm: its shadow, eight disks of its reeded side, its face, its gleam that
    keeps to the room as the view turns), the boards covering none of it; the plan view lays it flat; no legend names it
    since 2026-11-06 (its drawing carries its name and size)."""
    page = new_page(browser, width=1440)
    boot(page)
    for name in ("row", "column"):
        coin = page.evaluate(COIN_2D, f"#{name}Preview svg")
        check(f"coin: the {name} 2D view's quarter (r 12.13 mm) lies under the board at its bottom right, 0.6 mm in, the "
              "US Mint photo clipped to its circle, placed by coordinates (no transform beside the board group's)",
              coin is not None and coin["r"] == 12.13 and coin["right"] == 0.6 and coin["bottom"] == 0.6 and coin["under"] and coin["placed"] == 0
              and coin["href"] == COIN_HREF and coin["clip"] == "url(#coin-clip)", coin)
        check(f"coin: the {name} 2D view's quarter keeps at least 2 mm clear of the outline, outside it",
              coin is not None and coin["clear"] >= 2 - 1e-6 and not coin["inside"], coin)
        check(f"coin: the {name} 2D view's quarter is drawn to scale with the board (on screen, its width over the outline's "
              "= 24.26 mm over the outline's mm)", coin is not None and abs(coin["ratio"] - 24.26 / coin["outlineMm"]) < 0.01, coin)
    # The user's correction of 2026-10-31: at the bottom right of the window, not of the board's own box (beside the tail).
    def in_corner(spot):
        return spot is not None and all(abs(spot[edge] - spot["padding"] - 0.6 * spot["scale"]) < 1.0 for edge in ("right", "bottom")) and abs(spot["centre"]) < 1.0
    for width in (1440, 1000, 390):
        page.set_viewport_size({"width": width, "height": 1000}); page.wait_for_timeout(300)
        spots = {name: page.evaluate(COIN_WINDOW, f"{name}Preview") for name in ("row", "column")}
        check(f"coin: at {width} px wide each 2D view's quarter lies at the bottom right of its window (its padding and "
              "0.6 mm in), the board centred in the window at its scale", all(in_corner(spot) for spot in spots.values()), spots)
    page.set_viewport_size({"width": 1440, "height": 1000}); page.wait_for_timeout(300)
    page.evaluate("() => document.querySelector('#rowCard').scrollIntoView({block: 'center'})")
    before = page.evaluate(COIN_WINDOW, "rowPreview")
    page.click("#rowZoomTools [data-zoom='in']"); page.wait_for_timeout(150)
    zoomed = page.evaluate(COIN_WINDOW, "rowPreview")
    page.click("#rowZoomTools [data-zoom='reset']"); page.wait_for_timeout(150)
    after = page.evaluate(COIN_WINDOW, "rowPreview")
    check("coin: zoomed in, the quarter grows with the board and moves with the scene (out of the corner); Reset brings "
          "it back to the corner", zoomed is not None and zoomed["coinPx"] > before["coinPx"] + 1 and zoomed["right"] < before["right"] - 1
          and in_corner(after) and after["coinPx"] == before["coinPx"], [before, zoomed, after])
    status_code, kind, size = page.evaluate(COIN_PHOTO, COIN_HREF)
    check("coin: the photo is served from the app (offline, inside its CSP)", status_code == 200 and kind == "image/jpeg" and size > 10000, (status_code, kind, size))
    page.click("#rowTab3d"); page.wait_for_timeout(300)
    page.evaluate("() => document.querySelector('#rowCard').scrollIntoView({block: 'center'})"); page.wait_for_timeout(200)
    layers = "cast," + ",".join(["side"] * 8) + ",top,gleam"
    oblique = page.evaluate(COIN_3D, "#rowCard .oblique-board")
    check("coin: the Row FPC's oblique view lays the quarter 28 px below the board, its face 1.75 mm above its shadow, "
          "the board covering none of it",
          oblique is not None and oblique["layers"] == layers and oblique["plane"] == -28 and abs(oblique["top"] - oblique["expected"]) < 0.05
          and oblique["hits"] == ",".join(["coin"] * 9) and oblique["href"] == COIN_HREF, oblique)
    page.evaluate("() => document.querySelector('#stackedPreview').scrollIntoView({block: 'center'})"); page.wait_for_timeout(300)
    stacked = page.evaluate(COIN_3D, "#stackedPreview .assembly-camera")
    check("coin: the stacked view lays the quarter 56 px below the bottom FPC, its face 1.75 mm above its shadow (hidden "
          "from below), the boards covering none of it",
          stacked is not None and stacked["layers"] == layers and stacked["plane"] == -56 and abs(stacked["top"] - stacked["expected"]) < 0.05
          and stacked["hidden"] == "hidden" and stacked["hits"] == ",".join(["coin"] * 9), stacked)
    page.focus("#stackedPreview"); page.keyboard.press("ArrowLeft"); page.wait_for_timeout(150)
    turned = page.evaluate(COIN_3D, "#stackedPreview .assembly-camera")
    page.keyboard.press("0"); page.wait_for_timeout(150)
    check("coin: turned 5 degrees (ArrowLeft) the stacked view's gleam turns back by as much",
          turned is not None and turned["spin"] == -15 and abs(turned["gleam"] + turned["spin"] - 165) < 1e-6, turned)
    page.click('[data-assembly-mode="plan"]'); page.wait_for_timeout(300)
    plan = page.evaluate(COIN_3D, "#stackedPreview .assembly-camera")
    check("coin: its gleam keeps to the room as the view turns (its angle undoes the spin: angle + spin = 165 degrees)",
          oblique is not None and stacked is not None and abs(oblique["gleam"] + oblique["spin"] - 165) < 1e-6
          and abs(stacked["gleam"] + stacked["spin"] - 165) < 1e-6, (oblique, stacked))
    check("coin: the plan view lays the quarter flat beside the boards (no rise), none of it covered",
          plan is not None and plan["plane"] == 0 and plan["top"] == 0 and plan["hits"] == ",".join(["coin"] * 9), plan)
    page.click('[data-assembly-mode="exploded"]'); page.wait_for_timeout(200)
    # No legend names it since the user's requests of 2026-11-06 (the stacked view's keys, then the board cards' legends):
    # the drawings' coins carry its name and size.
    named = page.evaluate("""() => [[...document.querySelectorAll('#rowPreview .coin-ref, #columnPreview .coin-ref')].map(c => [c.dataset.coin, c.dataset.diameterMm]),
        ['#rowLegend', '#columnLegend', '#assemblyLegend', '.layer-legend', '.swatch'].filter(s => document.querySelector(s))]""")
    check("coin: no legend names it (2026-11-06), each 2D view's coin carries its name and size (US quarter, 24.26 mm)",
          named[0] == [["US quarter", "24.26"], ["US quarter", "24.26"]] and named[1] == [], named)
    check("coin part: no console errors", not console_errors(page), console_errors(page))
    page.close()


# A 3D view's boards: their stack-up, the depth of a millimetre on screen (the board's own scale, at least 2 px for the
# FPC), each wall layer's kind, depth (mm) and computed translateZ (px), the other side's and the copper side's.
DEPTH_STATE = r"""(selector) => [...document.querySelectorAll(selector)].map(board => {
    const z = node => { const t = node ? getComputedStyle(node).transform : 'none'; return t === 'none' ? 0 : +new DOMMatrixReadOnly(t).m43.toFixed(3); };
    const fpc = Number(board.dataset.fpcMm); const own = board.offsetWidth / Number(board.style.getPropertyValue('--view-mm'));
    return {fpc, stiffener: Number(board.dataset.stiffenerMm), own: +own.toFixed(4), scale: +Math.max(own, 2 / fpc).toFixed(4),
            layers: [...board.querySelectorAll('svg.board-edge')].map(e => [e.getAttribute('class').replace('board-edge board-edge-', ''),
              Number(e.style.getPropertyValue('--depth-mm')), z(e), getComputedStyle(e).display, getComputedStyle(e).pointerEvents]),
            back: z(board.querySelector('.board-back-face')), front: z(board.querySelector(':scope > svg, :scope > .assembly-face > svg'))}; })"""


def depth_problems(state):
    """What is wrong with a board's thickness (DEPTH_STATE): the stack-up 0.11 + 0.1 mm (the PI stiffener 0.225 mm until the
    user's decision of 2026-11-06), three FPC wall rings and five
    stiffener rings at the middles of their layers, the stiffener's outer face at 0.21 mm, the other side at 0.11 mm,
    each at its depth times the scale (within 0.02 px), the copper side at 0, never a pointer target."""
    fpc, stiffener, scale = state["fpc"], state["stiffener"], state["scale"]
    expected = [("fpc", fpc * (k + 0.5) / 3) for k in range(3)] + [("stiffener", fpc + stiffener * (k + 0.5) / 5) for k in range(5)]
    expected.append(("stiffener-face", fpc + stiffener))
    problems = []
    if (fpc, stiffener) != (0.11, 0.1):
        problems.append(("stack-up", fpc, stiffener))
    if [kind for kind, *_ in state["layers"]] != [kind for kind, _ in expected]:
        problems.append(("layers", [kind for kind, *_ in state["layers"]]))
    for (kind, depth, z, display, events), (_, want) in zip(state["layers"], expected):
        if abs(depth - want) > 1e-6 or abs(z + want * scale) > 0.02 or display == "none" or events != "none":
            problems.append((kind, depth, z, display, events))
    if abs(state["back"] + fpc * scale) > 0.02 or state["front"] != 0:
        problems.append(("sides", state["back"], state["front"]))
    return problems


def part_depth(browser):
    """The boards' thickness in the 3D views (the user's request of 2026-10-30): the stack-up of each board's result
    (board.fpc.stackup: 0.11 mm of PI, copper, coverlay adhesive and coverlay, the PI stiffener 0.1 mm below it) behind
    the copper side, which stays in its place; to scale where that is 2 px or more on screen, else the FPC drawn 2 px
    thick and the stiffener in proportion; the walls rings along the edges, so the turned-over top FPC stays see-through
    over the taxel field; none in the plan view; the oblique views' caption says so (the stacked view has none since
    2026-11-06)."""
    page = new_page(browser, width=1440)
    boot(page)
    page.click("#rowTab3d"); page.click("#columnTab3d"); page.wait_for_timeout(300)
    oblique = page.evaluate(DEPTH_STATE, ".three-d-pane .oblique-board")
    check("depth: both oblique views draw the board 0.11 mm thick with its 0.1 mm stiffener behind the copper side (walls, the "
          "stiffener's outer face and the other side each at its depth, the copper side in place)",
          len(oblique) == 2 and all(depth_problems(state) == [] for state in oblique), [(state, depth_problems(state)) for state in oblique])
    check("depth: at the oblique views' scale (under 18.2 px a mm) the FPC is drawn 2 px thick, the stiffener in proportion",
          all(state["own"] < 2 / 0.11 and abs(state["back"] + 2) < 0.02 for state in oblique), oblique)
    widths = page.evaluate("() => [...document.querySelectorAll('.oblique-board')].map(board => board.style.width)")
    page.evaluate("() => document.querySelectorAll('.oblique-board').forEach(board => { board.style.width = '4000px'; })")
    page.wait_for_timeout(100)
    large = page.evaluate(DEPTH_STATE, ".three-d-pane .oblique-board")
    page.evaluate("(widths) => document.querySelectorAll('.oblique-board').forEach((board, index) => { board.style.width = widths[index]; })", widths)
    check("depth: drawn larger than 2 px (a board 4000 px wide), the thickness is to the board's own scale",
          all(state["own"] > 2 / 0.11 and state["scale"] == state["own"] and depth_problems(state) == [] for state in large), large)
    page.evaluate("() => document.querySelector('#stackedPreview').scrollIntoView({block: 'center'})"); page.wait_for_timeout(300)
    stacked = page.evaluate(DEPTH_STATE, "#stackedPreview .assembly-board")
    check("depth: both stacked boards are as thick, behind their copper sides (the top FPC's turned over with it)",
          len(stacked) == 2 and all(depth_problems(state) == [] for state in stacked), [(state, depth_problems(state)) for state in stacked])
    # The top FPC stays see-through over the field: its walls paint nothing inside its projected taxel field.
    cdp = page.context.new_cdp_session(page); cdp.send("DOM.enable"); cdp.send("Runtime.enable")
    obj = cdp.send("Runtime.evaluate", {"expression": "document.querySelector('#stackedPreview .is-upper rect.taxel-field')"})["result"]["objectId"]
    quad = cdp.send("DOM.getContentQuads", {"objectId": obj})["quads"][0]
    from PIL import Image, ImageChops
    import io
    shot = lambda: Image.open(io.BytesIO(page.screenshot())).convert("RGB")
    shown = shot()
    hide = page.add_style_tag(content=".board-edge{visibility:hidden !important}"); page.wait_for_timeout(80)
    hidden = shot(); page.evaluate("s => s.remove()", hide)
    xs, ys = quad[0::2], quad[1::2]
    inner = (int(min(xs)) + 4, int(min(ys)) + 4, int(max(xs)) - 4, int(max(ys)) - 4)
    corners = [(quad[i], quad[i + 1]) for i in range(0, 8, 2)]
    worst = 0
    for i in range(1, 10):
        for j in range(1, 8):
            u, v = i / 10, j / 8
            x = (1 - u) * (1 - v) * corners[0][0] + u * (1 - v) * corners[1][0] + u * v * corners[2][0] + (1 - u) * v * corners[3][0]
            y = (1 - u) * (1 - v) * corners[0][1] + u * (1 - v) * corners[1][1] + u * v * corners[2][1] + (1 - u) * v * corners[3][1]
            worst = max(worst, max(abs(a - b) for a, b in zip(shown.getpixel((int(x), int(y))), hidden.getpixel((int(x), int(y))))))
    edges = ImageChops.difference(shown, hidden).getbbox()
    check("depth: the walls change nothing inside the top FPC's projected taxel field (it stays see-through) and show at its edges",
          worst <= 2 and edges is not None, (worst, edges, inner))
    panes = page.evaluate("() => ['rowPreview3d', 'columnPreview3d'].map(id => getComputedStyle(document.getElementById(id), '::after').content)")
    check("depth: the oblique views' caption says the thickness is drawn at least 2 px (the stacked view has no caption)",
          all("thickness at least 2 px" in pane for pane in panes) and page.locator("#stackedPreview .assembly-caption").count() == 0, panes)
    page.click('[data-assembly-mode="plan"]'); page.wait_for_timeout(300)
    plan = page.evaluate(DEPTH_STATE, "#stackedPreview .assembly-board")
    check("depth: the plan view draws no thickness (no walls, the other side in the copper side's plane)",
          all(state["back"] == 0 and all(display == "none" for _, _, _, display, _ in state["layers"]) for state in plan), plan)
    page.click('[data-assembly-mode="exploded"]'); page.wait_for_timeout(150)
    check("depth part: no console errors", not console_errors(page), console_errors(page))
    page.close()


# The 3D views' light (app.js lightBoard, lightView; the user's request of 2026-11-05): what a view holds of it.  Each
# board's leaves (two veils, a shadow), their paths' rings against its outline's and cutouts', and the wall parts' bins.
LIGHT_LEAVES = r"""(selector) => [...document.querySelectorAll(selector)].map(board => {
    const host = board.querySelector(':scope > .assembly-face') || board; const art = host.querySelector(':scope > svg');
    const rings = art.querySelectorAll(':scope > g[transform] > :is(.outline, .cutout)').length;
    const leaves = [...host.querySelectorAll(':scope > svg.board-light, :scope > svg.board-shadow')];
    return {leaves: leaves.map(leaf => leaf.getAttribute('class')).join(','), rings,
            paths: leaves.map(leaf => [...leaf.querySelectorAll('path')].map(path => (path.getAttribute('d').match(/M/g) || []).length + ':' + (path.getAttribute('fill-rule') || '')).join(' ')),
            hidden: leaves.every(leaf => leaf.getAttribute('aria-hidden') === 'true' && getComputedStyle(leaf).pointerEvents === 'none'),
            bins: [...new Set([...board.querySelectorAll('svg.board-edge path[data-wall]')].map(path => path.dataset.wall))].length}; })"""
# Where a board's shadow lies on screen from its copper side's (CSS px between their boxes' centres).
SHADOW_OFFSET = r"""(selector) => { const board = document.querySelector(selector); const host = board.querySelector(':scope > .assembly-face') || board;
    const [art, shadow] = [host.querySelector(':scope > svg'), host.querySelector(':scope > svg.board-shadow')].map(node => node.getBoundingClientRect());
    return [+((shadow.left + shadow.right - art.left - art.right) / 2).toFixed(2), +((shadow.top + shadow.bottom - art.top - art.bottom) / 2).toFixed(2),
            +getComputedStyle(host.querySelector(':scope > svg.board-shadow')).opacity]; }"""
# A wall part's colour (its stroke's sRGB luminance) by bin, on a board's first ring.
WALL_LEVELS = r"""(selector) => { const ring = document.querySelector(selector).querySelector('svg.board-edge-fpc');
    const level = paint => { const value = paint.match(/[\d.]+/g).slice(-3).map(Number); const scale = /color\(/.test(paint) ? 255 : 1;
      return +(0.2126 * value[0] * scale + 0.7152 * value[1] * scale + 0.0722 * value[2] * scale).toFixed(1); };
    return Object.fromEntries([...ring.querySelectorAll('path[data-wall]')].map(path => [path.dataset.wall, level(getComputedStyle(path).stroke)])); }"""


def light_pixels(page, pane, board, others):
    """A board's face in a 3D view's light, from three shots of ``pane`` with the light's neighbours hidden (the shadows,
    the walls, the coin, the rings, the oblique views' caption and the ``others``): lit, the veils hidden, and the board
    hidden too (the pane's background).  Its face: the pixels the board changes (more than 12 sRGB levels), less 2 px round; just
    outside it: those 2 to 3 px beyond.  Returns (the lit face's mean luminance over the unlit one's, the largest change
    the light makes just outside the face, the largest change it makes on the face with its sweep hidden, the face's
    size in pixels)."""
    from PIL import Image, ImageChops, ImageFilter, ImageStat
    import io
    quiet = page.add_style_tag(content=".board-shadow, .board-edge, .coin-plane, .pin1-overlay, .three-d-pane::after"
                               f"{', ' + others if others else ''} {{ visibility:hidden !important; }}")
    page.wait_for_timeout(120)

    def shot(css=""):
        tag = page.add_style_tag(content=css) if css else None
        page.wait_for_timeout(120)
        image = Image.open(io.BytesIO(page.locator(pane).screenshot())).convert("RGB")
        if tag:
            page.evaluate("s => s.remove()", tag)
        return image
    lit = shot()
    bare = shot(".board-light { visibility:hidden !important; }")
    flat = shot(".board-light-sheen { visibility:hidden !important; }")
    ground = shot(f".board-light, {board} {{ visibility:hidden !important; }}")
    page.evaluate("s => s.remove()", quiet)
    page.wait_for_timeout(80)
    face = ImageChops.difference(bare, ground).convert("L").point(lambda value: 255 if value > 12 else 0)
    inner = face.filter(ImageFilter.MinFilter(5))
    ring = ImageChops.subtract(face.filter(ImageFilter.MaxFilter(7)), face.filter(ImageFilter.MaxFilter(5)))
    pixels = ImageStat.Stat(inner).sum[0] / 255
    if not pixels:
        return None, None, None, 0
    ratio = ImageStat.Stat(lit.convert("L"), mask=inner).mean[0] / max(1e-6, ImageStat.Stat(bare.convert("L"), mask=inner).mean[0])
    outside = max(high for _, high in ImageStat.Stat(ImageChops.difference(lit, ground), mask=ring).extrema)
    shaded = max(high for _, high in ImageStat.Stat(ImageChops.difference(flat, bare), mask=inner).extrema)
    return round(ratio, 4), outside, shaded, int(pixels)


def part_view_light(browser):
    """The 3D views in the light of the sensor on the part (the user's request of 2026-11-05: "the new light and shade on
    every 3D view"; app.js lightBoard, lightView): each board's sides veiled (their shade and satin sweep) and its shadow
    a leaf of its own, their paths the outline less its cutouts; each board's face, in the stacked view (the bottom FPC)
    and a board card's oblique view (the Row FPC), lit as it faces the viewer-fixed lights: at the home view as drawn
    (with the sweep hidden, within 3 sRGB levels) and a little lighter with it, darker seen from straight above, darkest
    turned over to show its underside (its face then turned down, from the key); nothing painted just outside the face
    (those pixels the pane's background, the shadows and walls hidden); the walls lit by the way they face (the near wall,
    turned from the key, darker than the left one, which faces it) and changing as the view turns; the shadows down and
    to the right of their boards on screen at the home view, turned (30 / 40 degrees) and spun half round, where they had
    turned with the board; the plan view unlit."""
    page = new_page(browser, width=1440)
    boot(page)
    page.click("#rowTab3d"); page.wait_for_timeout(300)
    for selector in ("#stackedPreview .assembly-board", "#rowPreview3d .oblique-board"):
        leaves = page.evaluate(LIGHT_LEAVES, selector)
        expected = [{"leaves": "board-light,board-shadow,board-light is-back", "rings": state["rings"],
                     "paths": [f"{state['rings']}:evenodd {state['rings']}:evenodd", f"{state['rings']}:evenodd", f"{state['rings']}:evenodd {state['rings']}:evenodd"],
                     "hidden": True, "bins": state["bins"]} for state in leaves]
        check(f"light: {selector}'s boards each have their two sides' veils and their shadow, each path the outline less its cutouts "
              "(even-odd), hidden from assistive tech and the pointer; their walls in parts by the way they face",
              leaves and leaves == expected and all(state["bins"] >= 4 for state in leaves), leaves)
    cases = (("#stackedPreview", "#stackedPreview .assembly-board.is-lower", "#stackedPreview .assembly-board.is-upper", 57),
             ("#rowPreview3d", "#rowPreview3d .oblique-board", "", 56))
    for pane, board, others, home in cases:
        page.evaluate(f"() => document.querySelector('{pane}').scrollIntoView({{block: 'center'}})"); page.wait_for_timeout(200)
        page.focus(pane); page.keyboard.press("0"); page.wait_for_timeout(200)
        results = {}
        for name, keys in (("home", []), ("above", ["ArrowDown"] * 8), ("under", ["ArrowUp"] * 19)):
            page.focus(pane); page.keyboard.press("0")
            for key in keys:
                page.keyboard.press(key)
            page.wait_for_timeout(250)
            results[name] = (page.evaluate(f"() => document.querySelector('{pane}').dataset.orbit || ''"),) + light_pixels(page, pane, board, others)
        page.focus(pane); page.keyboard.press("0"); page.wait_for_timeout(200)
        home_state, above, under = results["home"], results["above"], results["under"]
        check(f"light: {board}'s face at the home view ({home} degrees) as drawn with the sweep hidden (within 3 sRGB levels) and "
              "no darker with it (its mean luminance 1 to 1.06 times the unlit face's)",
              home_state[3] is not None and home_state[3] <= 3 and 1 <= home_state[1] <= 1.06 and home_state[4] > 2000, results)
        check(f"light: {board}'s face changes with the tilt as it faces the key: darker from straight above ({above[0]}) than at the "
              f"home view, darker still turned over ({under[0]}), its face then turned down from the key",
              None not in (home_state[1], above[1], under[1]) and under[1] < above[1] - 0.05 and above[1] < home_state[1] - 0.03, results)
        check(f"light: nothing painted just outside {board}'s face at any of these tilts (those pixels the pane's background, within "
              "2 sRGB levels, its shadow and walls hidden)", all(state[2] is not None and state[2] <= 2 for state in results.values()), results)
    walls = {}
    for name, keys in (("home", []), ("spun", ["ArrowLeft"] * 36)):
        page.focus("#rowPreview3d"); page.keyboard.press("0")
        for key in keys:
            page.keyboard.press(key)
        page.wait_for_timeout(300)
        walls[name] = page.evaluate(WALL_LEVELS, "#rowPreview3d .oblique-board")
    check("light: the Row FPC's walls lit by the way they face: at the home view the near wall (turned down, from the key) darker "
          "than the left one (facing the key) by 15 levels or more; spun half round the near wall's part and the far wall's change "
          "places",
          walls["home"].get("3", 999) < walls["home"].get("6", 0) - 15 and walls["spun"].get("3", 0) > walls["spun"].get("9", 999) - 1
          and walls["spun"] != walls["home"], walls)
    page.focus("#rowPreview3d"); page.keyboard.press("0"); page.wait_for_timeout(200)
    shadows = {}
    for pane, board in (("#stackedPreview", "#stackedPreview .assembly-board.is-lower"), ("#rowPreview3d", "#rowPreview3d .oblique-board")):
        page.evaluate(f"() => document.querySelector('{pane}').scrollIntoView({{block: 'center'}})"); page.wait_for_timeout(200)
        for name, keys in (("home", []), ("turned", ["ArrowDown"] * 5 + ["ArrowLeft"] * 12), ("spun", ["ArrowLeft"] * 36)):
            page.focus(pane); page.keyboard.press("0")
            for key in keys:
                page.keyboard.press(key)
            page.wait_for_timeout(250)
            shadows[f"{pane} {name}"] = (page.evaluate(f"() => document.querySelector('{pane}').dataset.orbit || ''"),) + tuple(page.evaluate(SHADOW_OFFSET, board))
        page.focus(pane); page.keyboard.press("0"); page.wait_for_timeout(200)
    check("light: each shadow lies down and to the right of its board on screen (2 px or more each way) at the home view, tilted and "
          "turned (32 / 40 degrees) and spun half round, and it is seen", all(dx >= 2 and dy >= 2 and opacity > 0.1 for _, dx, dy, opacity in shadows.values()), shadows)
    page.click('[data-assembly-mode="plan"]'); page.wait_for_timeout(300)
    plan = page.evaluate("() => [...document.querySelectorAll('#stackedPreview :is(.board-light, .board-shadow)')].map(leaf => getComputedStyle(leaf).display)")
    check("light: the plan view stays a flat plan, unlit (no veil, no shadow)", plan and set(plan) == {"none"}, plan)
    page.click('[data-assembly-mode="exploded"]'); page.wait_for_timeout(150)
    check("light part: no console errors", not console_errors(page), console_errors(page))
    page.close()


FOCUS_RING = """() => { const node = document.activeElement; const style = getComputedStyle(node);
    return [node.id || node.dataset.zoom || node.dataset.assemblyMode || node.textContent.trim(), style.outlineStyle, parseFloat(style.outlineWidth)]; }"""


def part_figure_controls(browser):
    """The figures' controls in their frames (the user's request of 2026-11-06: "这个可以把button做进示意图框里面放在左侧
    排列 更简洁; 同时字可以更简略; 而且可以统一, 3d view/2d view"), Rectangular mode as it opens at 1440, 900, 390 and 360 px
    wide: no bar over the board cards' previews (the frame right under the header); each frame's controls in one row 12 px
    from its top left (the cards' "3D view" and "2D view" tabs and, with the 2D view, its zoom; the registration's "3D view"
    and "2D view"), Reset view 12 px from the registration's top right in its 3D view only, every button 24 x 24 px or more,
    and at each view's home nothing drawn under them (rp.figure_controls: the 2D views, the oblique views, the exploded and
    the plan view); the default boards' 2D windows as before (they lie clear of the controls, no band); the zoom's level
    "1.0×", its scale in the tooltip; no caption under the registration in either view (2026-11-06).  At 1440 px Tab goes
    from the 2D view's tab through the zoom's buttons and from the registration's switch through its view to Reset view,
    each with its focus ring."""
    for width in (1440, 900, 390, 360):
        page = new_page(browser, width=width, height=900, folded=True)
        boot(page)
        page.wait_for_timeout(300)
        problems, data = figure_controls(page)
        labels = {name: item["labels"] for name, item in data.items()}
        check(f"figure controls {width}: the 2D views and the exploded view: in one row 12 px in, Reset view top right, 24 px targets, nothing drawn under them",
              problems == [] and labels == {"row": [["3D view", "2D view"], ["−", "+", "Reset"]], "column": [["3D view", "2D view"], ["−", "+", "Reset"]],
                                            "registration": [["3D view", "2D view"]]} and len(data["registration"]["reset"]) == 1, (problems, labels, data))
        frame = page.evaluate("""() => ['row', 'column'].map(key => { const card = document.getElementById(key + 'Card');
            return [Math.round(card.querySelector(':scope > header').getBoundingClientRect().bottom), Math.round(card.querySelector(':scope > .canvas-wrap').getBoundingClientRect().top),
                    document.querySelector('#' + key + 'Preview svg').style.paddingTop]; })""")
        check(f"figure controls {width}: each board card's preview right under its header (no bar), the default boards' 2D windows as before (no band)",
              all(abs(bottom - top) <= 1 and pad == "" for bottom, top, pad in frame), frame)
        level = page.evaluate("() => [document.getElementById('rowZoomLevel').firstChild.textContent, document.getElementById('rowZoomLevel').title]")
        check(f"figure controls {width}: the zoom's level 1.0× alone in sight, its scale in the tooltip", level[0] == "1.0×" and re.fullmatch(r"1\.0× · \d+\.\d px/mm", level[1]), level)
        page.click('[data-assembly-mode="plan"]'); page.wait_for_timeout(300)
        problems, data = figure_controls(page)
        check(f"figure controls {width}: the plan view: its switch in one row 12 px in, no Reset view, nothing drawn under it",
              problems == [] and data["registration"]["reset"] == [] and data["registration"]["labels"] == [["3D view", "2D view"]], (problems, data["registration"]))
        bare = [stacked_bare(page)]
        page.click('[data-assembly-mode="exploded"]'); page.wait_for_timeout(150)
        bare.append(stacked_bare(page))
        check(f"figure controls {width}: no caption under the registration in the plan or the exploded view (2026-11-06)", all(ok for ok, _ in bare), bare)
        page.click("#rowTab3d"); page.click("#columnTab3d"); page.wait_for_timeout(400)
        problems, data = figure_controls(page)
        check(f"figure controls {width}: the oblique views: their tabs alone (no zoom), 12 px in, nothing drawn under them",
              problems == [] and data["row"]["labels"] == [["3D view", "2D view"]] and data["column"]["labels"] == [["3D view", "2D view"]], (problems, data["row"], data["column"]))
        page.click("#rowTab2d"); page.click("#columnTab2d"); page.wait_for_timeout(200)
        if width == 1440:
            page.locator("#rowCard").screenshot(path=f"{SHOTS}/figure_controls_row_1440.png")
            page.locator(".stacked-review").screenshot(path=f"{SHOTS}/figure_controls_stacked_1440.png")
            page.focus("#rowTab2d")
            rings = []
            for _ in range(3):
                page.keyboard.press("Tab"); rings.append(page.evaluate(FOCUS_RING))
            page.focus('[data-assembly-mode="exploded"]'); page.keyboard.press("Tab")
            rings.append(page.evaluate(FOCUS_RING))
            for _ in range(2):
                page.keyboard.press("Tab"); rings.append(page.evaluate(FOCUS_RING))
            check("figure controls: Tab from the 2D view's tab to −, + and Reset, from the registration's 3D view to its 2D view, the view and Reset view, each "
                  "with its focus ring", [ring[0] for ring in rings] == ["out", "in", "reset", "plan", "stackedPreview", "stackedReset"]
                  and all(style != "none" and size >= 2 for _, style, size in rings), rings)
        check(f"figure controls {width}: no console errors", not console_errors(page), console_errors(page))
        page.close()


def part_mode_keys(browser):
    """The header's mode switch by the keyboard (the review of 2026-12-14): on gen.html an arrow key moves the focus to the
    other mode and leaves the page's mode as it was (a radio group's arrows had switched the page); Enter, or Space, then
    chooses it.  On the Library the same switch is two links: an arrow key leaves the page where it is, Enter follows."""
    page = new_page(browser, width=1440, height=900, folded=True)
    page.goto(GEN_URL); page.wait_for_timeout(800)
    mode = lambda: page.evaluate("() => [document.body.dataset.mode, location.hash, document.activeElement.id]")
    page.focus("#modeCad")
    steps = {}
    for key in ("ArrowLeft", "Enter", "ArrowRight", "Space", "ArrowDown"):
        page.keyboard.press(key); page.wait_for_timeout(300)
        steps[key] = mode()
    check("mode keys: on gen.html an arrow moves the focus and keeps the mode, Enter and Space choose the focused mode",
          steps == {"ArrowLeft": ["cad", "", "modeRect"], "Enter": ["rect", "#rect", "modeRect"], "ArrowRight": ["rect", "#rect", "modeCad"],
                    "Space": ["cad", "", "modeCad"], "ArrowDown": ["cad", "", "modeRect"]}, steps)
    check("mode keys: on gen.html the focused mode's ring drawn", page.evaluate(
        "() => getComputedStyle(document.querySelector('#modeRect + span')).outlineStyle") == "solid")
    check("mode keys: gen.html no console errors", not [m for m in page.logs if m[0] in ("error", "pageerror")], page.logs[:4])
    page.goto(URL); page.wait_for_timeout(800)
    page.focus("nav.mode-links a >> nth=0")
    page.keyboard.press("ArrowRight"); page.wait_for_timeout(300)
    stayed = page.url
    page.keyboard.press("Enter"); page.wait_for_load_state(); page.wait_for_timeout(500)
    check("mode keys: on the Library an arrow on the switch leaves the page where it is, Enter follows the link",
          stayed == URL and page.url == RECT_URL, (stayed, page.url))
    page.close()


def part_skip_link(browser):
    """Skip to main content (the review of 2026-12-14): on both pages the first Tab reaches it, drawn only while focused;
    Enter moves the focus into <main> (the next Tab lands inside it) and leaves the address, and so the mode, as it was."""
    for path, inside in ((RECT_URL, "rect"), (URL, None)):
        page = new_page(browser, width=1440, height=900, folded=True)
        page.goto(path); page.wait_for_timeout(1000)
        hidden = page.evaluate("() => { const r = document.querySelector('.skip-link').getBoundingClientRect(); return r.width <= 1 && r.height <= 1; }")
        page.keyboard.press("Tab"); page.wait_for_timeout(150)
        first = page.evaluate("() => { const n = document.activeElement; const r = n.getBoundingClientRect(); return [n.textContent, r.width > 100 && r.height > 20 && r.top >= 0]; }")
        page.keyboard.press("Enter"); page.wait_for_timeout(200)
        page.keyboard.press("Tab"); page.wait_for_timeout(150)
        after = page.evaluate("() => [Boolean(document.activeElement.closest('main')), location.href, document.body.dataset.mode || null]")
        check(f"skip link {path}: hidden until focused, the first Tab's, Enter moves the focus into <main>, the address and the mode kept",
              hidden and first == ["Skip to main content", True] and after == [True, path, inside], (hidden, first, after))
        page.close()


def main():
    with sync_playwright() as p:
        browser = p.chromium.launch()
        parts = (part_boot_and_limits, part_clean_interface, part_looks, part_row_traces, part_stacked_pin1, part_stacked_pin1_phone, part_stacked_orbit, part_two_sided, part_coin, part_depth, part_view_light, part_nudges_and_advice, part_stale, part_zoom, part_drc_and_failures,
                 part_aria, part_downloads_and_http, part_figure_controls)
        parts += (part_library_header,)  # the header's Library link (2026-11-05)
        parts += (part_footer,)  # the FlexiTac team's footer (2026-11-15)
        parts += (part_mode_keys,)  # the header's mode switch by the keyboard (the review of 2026-12-14)
        parts += (part_skip_link,)  # Skip to main content on both pages (the review of 2026-12-14)
        chosen = [part for part in parts if len(sys.argv) < 2 or part.__name__ in sys.argv[1:]]
        for part in chosen:
            print(f"--- {part.__name__}", flush=True)
            try:
                part(browser)
            except Exception as error:  # noqa: BLE001 - report and continue
                check(f"{part.__name__} ran to completion", False, repr(error))
        browser.close()
    return summary()


if __name__ == "__main__":
    sys.exit(0 if main() else 1)
