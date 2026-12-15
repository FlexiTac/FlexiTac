// The CAD-mode 3D view (three.js 0.186.1, vendored): the part, the selected
// facets, the selection outline and base edge, the user's border with its drag
// handles, and the sensor overlay mapped by /api/surface/map.  Loaded by main.js
// on the first entry to CAD mode only.
// Display coordinates are millimetres re-centred on the bounding-box centre;
// every point passed in or out of this module is in the STL frame in mm.
//
// The look (the user's request of 2026-11-05: "you only added the new light and shade to the last 3D figure; add it to
// every 3D view", after the sensor on the part's of the same day: real light, not only shadow, a surface with a faint
// frosted reflection so that nothing reads as a black hole): the studio the sensor on the part is drawn in (studio.js:
// its lights hung on the camera, its studio's reflections, Khronos PBR Neutral tone mapping, one warning a cause and a
// fallback to the lights alone, the studio made again when a lost context comes back).  The part's facets keep their
// meaning colours (paint: the part's grey, the hidden facets', the selected area's orange, a refused selection's red),
// lit as a matte surface with the studio's reflections only (VIEW_LOOK); every marker (the selection's outline, the base
// edge, the border and its handles, the hover, the overlay's lines, end markers and taxels, the axes) is drawn unlit in
// its own colour, past the tone mapping.  Picking, the handles and the drags are the geometry's: the look changes none.

import * as THREE from "../vendor/three/three.module.js";
import {OrbitControls} from "../vendor/three/OrbitControls.js";
import {LIGHTS, lookOf, studioLights, toneMap} from "./studio.js";

const CLICK_PX = 4;
// The arrow keys turn the view by this much (degrees), as the sensor on the part's and the same way (onpart.js
// KEY_TURN_DEG: ArrowLeft as a drag to the left, ArrowUp as a drag up); with Shift they pan it, as they did alone
// before (UI review 2026-12-14, section 9: the two 3D views beside each other answered the arrow keys differently).
const KEY_TURN_DEG = 5;
const DEG = Math.PI / 180;
// A touch turns the view once it has gone this far across (CSS px) and more across than along; a vertical swipe is the
// page's scroll (touch-action pan-y) and turns nothing, as on the sensor on the part (onpart.js TOUCH_SLOP_PX; UI review
// 2026-12-14, section 9: on a phone the view filled the screen's width and swallowed every swipe).
const TOUCH_SLOP_PX = 6;
// The base edge's dashes on the surface, [dash, gap] in the short dash of beyond the surface (setSide).
const SIDE_DASH = [3, 1];
// Where a board leaves the surface: a ring (a hollow circle facing the camera), its line this share of its radius.
const LEAVE_RING = 0.3;
// The view's ground is the style sheet's (.cad-view's background in theme.css: Apple's grey; a clear colour, no tone
// mapping), read from the host and again when the page's look changes; GROUND while no sheet gives one.  A marker's
// colour likewise: its own (COLORS) unless the view's sheet gives --cad-ink-<name> (a lighter one over a dark ground).
// So a look is the style sheets' alone (UI review 2026-12-14, 8.1: this file is hashed by the Library's pictures).
const GROUND = 0xf5f5f7;
function cssGround(host) {
  const rgb = /^rgba?\((\d+), (\d+), (\d+)(?:, ([\d.]+))?\)$/.exec(getComputedStyle(host).backgroundColor);
  return rgb && rgb[4] !== "0" ? (Number(rgb[1]) << 16) | (Number(rgb[2]) << 8) | Number(rgb[3]) : GROUND;
}
function cssInk(host, name) {
  const value = getComputedStyle(host).getPropertyValue(`--cad-ink-${name}`).trim();
  return /^#[0-9a-f]{6}$/i.test(value) ? parseInt(value.slice(1), 16) : COLORS[name];
}
const SIDE_PICK_PX = 14;
// Near a corner (several runs within TIE_PX of the nearest on screen) the longer run wins.
const TIE_PX = 2;
// A point counts as visible when the first surface on the camera's ray to it lies no more than
// max(SIGHT_TOLERANCE_MM, SIGHT_TOLERANCE_REL x the part's radius) in front of it.
const SIGHT_TOLERANCE_MM = 0.01;
const SIGHT_TOLERANCE_REL = 0.002;
// Border handles: drawn radius (px, constant on screen) and the grab distance (px).
const HANDLE_PX = {vertex: 6, edge: 5};
const HANDLE_PICK_PX = 12;
// A press this close to a border edge's line (in sight, no handle under it) drags the edge.
const EDGE_PICK_PX = 8;
// Handles closer on screen than this many times the sum of their radii overlap: the later in the list is not drawn.
const HANDLE_GAP = 1.4;
// Beyond the surface a drag follows the nearest facet's plane unless that plane is seen almost edge-on
// (the hit would run away): then the plane through the handle facing the camera.
const DRAG_REACH_RADII = 8;
const TAXEL_LIFT_MM = 0.05;
const COLORS = {
  base: [0.8, 0.82, 0.83], hidden: [0.42, 0.45, 0.48], selected: [0.97, 0.55, 0.16], rejected: [0.86, 0.3, 0.3],
  hinted: [0.9, 0.74, 0.58],  // the facets under the pointer (setHint): between the part's grey and the selection's orange
  outline: 0x0b3d91, side: 0xc2185b, row: 0xd7771f, column: 0x087e8b, field: 0x132033, taxel: 0x1a7f3c, stale: 0x9aa5aa,
  leave: 0x5b1a8f, hover: 0xff4fa3, border: 0x1e88e5, borderOutside: 0x546e7a, handle: 0xffffff, handleRing: 0x0d47a1,
  handleHot: 0xffb300, handleSelected: 0xe53935,
};
const VIEWS = {"-x": [-1, 0, 0], "+x": [1, 0, 0], "-y": [0, -1, 0], "+y": [0, 1, 0], "-z": [0, 0, -1], "+z": [0, 0, 1], iso: [-0.62, -0.55, 0.56]};
// The part's look (2026-11-05): the sensor on the part's matte part (onpart.js PART_LOOK: roughness 0.6, no metal) with
// the studio's reflections at VIEW_LOOK.envMapIntensity (reflections only: a faint frosted sheen, 2 to 6 sRGB levels and
// up to about 15 at a grazing angle, that keeps a face turned from the lights from reading as a hole), its facets'
// colours lifted VIEW_LOOK.gain: the view frames the selection face-on, where the studio's key falls at about 56 degrees
// (the old sun lay nearly along the view), and at a gain of 1 the selected orange drew (194, 148, 75) there against
// (221, 174, 100) before; at 1.3 it draws (219, 169, 88), and the faces toward the key stay under the view's grey
// (235 to 240 against #f5f5f7's 245: Khronos PBR Neutral rolls them off), those turned from it about 150 (measured on
// the default part and the Library's WidowX 250 and I2RT YAM at 1440 x 900; the look's checks: cad_checks part_view_look).
const VIEW_LOOK = {gain: 1.3, roughness: 0.6, metalness: 0, envMapIntensity: 1};
// A software renderer (no GPU: SwiftShader, llvmpipe), by its WebGL renderer's name.  There the look's fragments cost 2 to
// 3 times the view's Lambert of before (the studio's lookup and the lights' highlights: at DPR 2 on SwiftShader a drag's
// frame took 51, 119 and 97 ms against 24, 37 and 38 ms before on the default part, the I2RT YAM and the WidowX AI, the
// Library's largest mesh), so while a drag turns the view or moves a border handle the part is drawn without them: the
// same facets under the same lights' diffuse light (diffuseMaterial; three.js lights MeshLambertMaterial as it lights
// MeshStandardMaterial's diffuse: 1 to 4 sRGB levels from the look), 26, 45 and 43 ms; the look again as the drag ends.
// A GPU draws the look all the time.
const SOFTWARE_RENDERER = /SwiftShader|llvmpipe|softpipe|Software Rasterizer/i;
// The checks' reads (pixels, probe only): a normal toward the key (LIGHTS.key.at) by this cosine at least, or turned from
// it by less than TURNED_FROM; a pixel the studio or the tone mapping changes by PROBE_LEVEL sRGB levels or more.
const TOWARD_KEY = 0.6;
const TURNED_FROM = 0.1;
const PROBE_LEVEL = 1;

// The view's warnings ("3D view: ...", each cause once), the studio's reflections-only patch and its studio (studio.js).
const {reflectionsOnly, studioFor} = lookOf("3D view", {studied: "3d-view studio", without: "the part is drawn"});

// The markers keep their own colours (the meaning colours): unlit and past the tone mapping (studio.js toneMap), the sRGB
// of before the look of 2026-11-05.
const markerMaterial = parameters => new THREE.MeshBasicMaterial({...parameters, toneMapped: false});
const lineMaterial = parameters => new THREE.LineBasicMaterial({...parameters, toneMapped: false});
const spriteMaterial = parameters => new THREE.SpriteMaterial({...parameters, toneMapped: false});  // a marker facing the camera

// The leave markers' ring: white on clear (the sprite's colour tints it), its line LEAVE_RING of its radius.
let ringMap = null;
function ringTexture() {
  if (ringMap) return ringMap;
  const px = 128; const canvas = document.createElement("canvas");
  canvas.width = px; canvas.height = px;
  const context = canvas.getContext("2d");
  const line = (px / 2) * LEAVE_RING / (1 + LEAVE_RING / 2);
  context.strokeStyle = "#fff"; context.lineWidth = line;
  context.beginPath(); context.arc(px / 2, px / 2, px / 2 - line / 2 - 1, 0, 2 * Math.PI); context.stroke();
  ringMap = new THREE.CanvasTexture(canvas);
  ringMap.colorSpace = THREE.SRGBColorSpace;
  return ringMap;
}

function dispose(object) {
  object?.traverse?.(node => {
    node.geometry?.dispose();
    (Array.isArray(node.material) ? node.material : [node.material]).forEach(material => material?.dispose());
    node.userData.look?.dispose();  // the part's look, when a drag's material stands in for it (SOFTWARE_RENDERER)
  });
}

const isPoint = value => Array.isArray(value) && value.length === 3 && value.every(Number.isFinite);
const distance3 = (a, b) => Math.hypot(a[0] - b[0], a[1] - b[1], a[2] - b[2]);

/**
 * Polylines (lists of STL points) from a run, a list of runs, or a loop: a list of points is closed
 * (its last point joined to its first) unless `closed` is false; null entries cut a run (a gap), and a
 * loop with gaps is read from the point after a gap.  Runs of fewer than two points are dropped.
 */
function polylines(value, {closed = false} = {}) {
  if (!Array.isArray(value) || !value.length) return [];
  const flat = value.some(isPoint) || value.every(item => item === null);
  if (!flat) return value.flatMap(run => polylines(run, {closed: false}));
  // Repeated points are dropped (a loop may or may not repeat its first point at its end).
  let points = value.map(item => (isPoint(item) ? item : null))
    .filter((point, i, all) => !(point && i > 0 && all[i - 1] && distance3(point, all[i - 1]) < 1e-9));
  const gap = points.indexOf(null);
  if (gap >= 0 && closed) points = [...points.slice(gap + 1), ...points.slice(0, gap + 1)];
  else if (closed && points.length > 2 && distance3(points[0], points[points.length - 1]) >= 1e-9) points = [...points, points[0]];
  const runs = [[]];
  for (const point of points) {
    if (point) runs[runs.length - 1].push(point);
    else if (runs[runs.length - 1].length) runs.push([]);
  }
  return runs.filter(run => run.length > 1);
}

/**
 * Tubes along polylines (display coordinates, THREE.Vector3): instanced cylinders, one per segment
 * (or per dash with `dash` = [dash, gap] in mm), and spheres where a run turns, so corners stay sharp.
 */
function tubes(runs, radius, color, {opacity = 1, dash = null} = {}) {
  const pieces = [];
  const joints = [];
  for (const run of runs) {
    if (dash) {
      // Dash k covers [k (dash + gap), k (dash + gap) + dash] of the distance along the run; each segment
      // draws its share of the dashes it spans (an integer walk: it always ends).
      const period = dash[0] + dash[1];
      let along = 0;
      for (let i = 0; i + 1 < run.length; i += 1) {
        const a = run[i]; const b = run[i + 1]; const length = a.distanceTo(b);
        if (!(length > 1e-9)) continue;
        for (let k = Math.floor(along / period); k * period < along + length; k += 1) {
          const start = Math.max(0, k * period - along); const end = Math.min(length, k * period + dash[0] - along);
          if (end - start > 1e-6) pieces.push([a.clone().lerp(b, start / length), a.clone().lerp(b, end / length)]);
        }
        along += length;
      }
      continue;
    }
    for (let i = 0; i + 1 < run.length; i += 1) if (run[i].distanceToSquared(run[i + 1]) > 1e-12) pieces.push([run[i], run[i + 1]]);
    const closed = run.length > 2 && run[0].distanceToSquared(run[run.length - 1]) < 1e-12;
    for (let i = closed ? 0 : 1; i < run.length - 1; i += 1) {
      const before = run[i].clone().sub(run[i === 0 ? run.length - 2 : i - 1]);
      const after = run[i + 1].clone().sub(run[i]);
      // A sphere only where the run turns by more than about 3 degrees (a densified curve needs none).
      if (before.lengthSq() > 0 && after.lengthSq() > 0 && before.angleTo(after) > 0.05) joints.push(run[i]);
    }
  }
  const material = markerMaterial({color, transparent: opacity < 1, opacity, depthWrite: opacity >= 1});
  const group = new THREE.Group();
  const matrix = new THREE.Matrix4(); const rotation = new THREE.Quaternion(); const scale = new THREE.Vector3();
  const yAxis = new THREE.Vector3(0, 1, 0); const middle = new THREE.Vector3(); const direction = new THREE.Vector3();
  if (pieces.length) {
    const cylinders = new THREE.InstancedMesh(new THREE.CylinderGeometry(1, 1, 1, 10, 1, false), material, pieces.length);
    pieces.forEach(([a, b], index) => {
      direction.subVectors(b, a);
      const length = direction.length();
      rotation.setFromUnitVectors(yAxis, direction.divideScalar(length));
      cylinders.setMatrixAt(index, matrix.compose(middle.addVectors(a, b).multiplyScalar(0.5), rotation, scale.set(radius, length, radius)));
    });
    cylinders.instanceMatrix.needsUpdate = true;
    cylinders.computeBoundingSphere();
    group.add(cylinders);
  }
  if (joints.length) {
    const spheres = new THREE.InstancedMesh(new THREE.SphereGeometry(1, 12, 8), material, joints.length);
    rotation.identity();
    joints.forEach((point, index) => spheres.setMatrixAt(index, matrix.compose(point, rotation, scale.set(radius, radius, radius))));
    spheres.instanceMatrix.needsUpdate = true;
    spheres.computeBoundingSphere();
    group.add(spheres);
  }
  group.userData.segments = pieces.length;
  return group;
}

/** The part's grey (linear RGB), as the 3D view paints it: the sensor on the part (onpart.js) starts from it (its PART_LOOK). */
export const PART_RGB = COLORS.base;

function partMaterial(look) {
  // The part (VIEW_LOOK): its facets' colours (paint) lit by the studio's lights, mirroring the studio (look.environment,
  // turned with the camera by look.rotation) without its diffuse light; both sides (an STL's facets may face either way),
  // a little behind what is drawn on it (polygon offset).  Without the studio the same material lit by the lights alone.
  const {gain, ...matte} = VIEW_LOOK;
  const material = new THREE.MeshStandardMaterial({vertexColors: true, color: new THREE.Color(gain, gain, gain), ...matte,
    envMap: look.environment?.texture || null, side: THREE.DoubleSide, polygonOffset: true, polygonOffsetFactor: 1, polygonOffsetUnits: 1});
  material.envMapRotation = look.rotation;
  material.onBeforeCompile = shader => { shader.fragmentShader = reflectionsOnly(shader.fragmentShader); };
  material.customProgramCacheKey = () => "view-part";
  return material;
}

function diffuseMaterial() {
  // The part's diffuse light alone (a drag's frames on a software renderer, SOFTWARE_RENDERER): its facets' colours times
  // VIEW_LOOK.gain under the same lights, both sides, the same polygon offset.
  const {gain} = VIEW_LOOK;
  return new THREE.MeshLambertMaterial({vertexColors: true, color: new THREE.Color(gain, gain, gain), side: THREE.DoubleSide,
    polygonOffset: true, polygonOffsetFactor: 1, polygonOffsetUnits: 1});
}

/**
 * Create the viewer in `host`; throws when WebGL is unavailable.  probe: the checks' reads of the drawn pixels (pixels:
 * each a render and a gl.readPixels, which stalls the GPU), off for a visitor (main.js: the page's ?probe).
 */
export function createViewer(host, {onClick = null, probe = false} = {}) {
  const renderer = new THREE.WebGLRenderer({antialias: true});
  renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, 2));
  toneMap(renderer);
  renderer.domElement.className = "cad-canvas";
  host.append(renderer.domElement);
  const scene = new THREE.Scene();
  scene.background = new THREE.Color(cssGround(host));  // .cad-view's in theme.css
  // The page's look changed (the header's toggle sets <html data-theme>): the ground and the inked markers again.
  new MutationObserver(() => requestAnimationFrame(() => {
    scene.background.setHex(cssGround(host));
    scene.traverse(node => { const name = node.material?.userData?.ink; if (name) { node.material.userData.color = cssInk(host, name); node.material.color.setHex(node.material.userData.color); } });
    setOverlayStale(overlayStale);
    requestRender();
  })).observe(document.documentElement, {attributes: true, attributeFilter: ["data-theme"]});
  const camera = new THREE.PerspectiveCamera(35, 1, 0.1, 10000);
  camera.up.set(0, 0, 1);
  const lights = studioLights(scene, camera);
  // The part's look: the studio (null without it) and its rotation, the camera's (the part's material shares it); and the
  // drag's material (diffuseMaterial) on a software renderer, null on a GPU (set once the renderer's name is read, below).
  const look = {environment: studioFor(renderer), rotation: new THREE.Euler()};
  let dragMaterial = null;
  const controls = new OrbitControls(camera, renderer.domElement);
  controls.enableDamping = false;
  // The arrow keys while the view itself has the focus (not a tool on it): a turn, with Shift a pan (KEY_TURN_DEG).
  host.addEventListener("keydown", event => {
    if (event.target !== host || event.altKey || event.ctrlKey || event.metaKey) return;
    const turn = {ArrowLeft: [-1, 0], ArrowRight: [1, 0], ArrowUp: [0, -1], ArrowDown: [0, 1]}[event.key];
    if (!turn) return;
    event.preventDefault();
    if (event.shiftKey) controls._pan(-turn[0] * controls.keyPanSpeed, -turn[1] * controls.keyPanSpeed);
    else if (turn[0]) controls.rotateLeft(turn[0] * KEY_TURN_DEG * DEG);
    else controls.rotateUp(turn[1] * KEY_TURN_DEG * DEG);
    controls.update();
  });
  const raycaster = new THREE.Raycaster();
  const sightRay = new THREE.Raycaster();  // occlusion tests (near/far set per test)
  const dragRay = new THREE.Raycaster();
  const groups = {mesh: null, outline: null, side: null, overlay: null, axes: null, hover: null, border: null, handles: null};
  const model = {center: [0, 0, 0], radius: 1, facets: 0, hidden: new Set(), selection: [], rejected: false, hint: []};
  // The markers' size (the exit's and the border's tubes, their dashes, the overlay's end markers) goes with the part's
  // radius, or with a smaller one main.js gives (setMarkScale: a whole gripper's finger, its markers as on that finger
  // alone; the review of 2026-11-06); each new mesh takes its own again.
  let markRadius = null;
  const marks = () => (markRadius > 0 ? Math.min(markRadius, model.radius) : model.radius);
  function setMarkScale(radiusMm) { markRadius = radiusMm > 0 ? radiusMm : null; }
  // The border editor: the handles (STL points), the one under the pointer or held ("kind:index"),
  // whether editing is on, the drag in progress and its listener; the selection's facets as a mesh
  // of their own for the drag's ray (built on demand).
  // and the border's edges on the part (runs of STL points by edge, or a function giving them) for a press on a line;
  // shown: the handles drawn at the last render (in sight, not overlapping a handle before them in the list)
  const border = {handles: [], hot: null, editing: false, drag: null, onDrag: null, surface: null, edges: null, shown: null};
  let pending = false;
  let overlayStale = false;

  function render() {
    // The studio turns with the camera (three.js looks it up through this rotation's inverse: in the camera's frame), the
    // hemisphere's up is the camera's and the lamp at its place for the camera's distance (a zoom moves it with the
    // camera): the light falls alike whatever the turn, as on the sensor on the part.
    placeHandles();
    look.rotation.setFromQuaternion(camera.quaternion);
    lights.turn();
    lights.place(camera.position.distanceTo(controls.target));
    renderer.render(scene, camera);
  }
  function requestRender() {
    if (pending) return;
    pending = true;
    requestAnimationFrame(() => { pending = false; render(); });
  }
  controls.addEventListener("change", requestRender);
  function dragging(on) {
    // A drag's frames on a software renderer (SOFTWARE_RENDERER): the part's diffuse light alone while it lasts, its look
    // drawn as it ends.
    const part = groups.mesh;
    if (!dragMaterial || !part) return;
    part.material = on ? dragMaterial : part.userData.look;
    if (!on) requestRender();
  }
  controls.addEventListener("start", () => dragging(true));
  controls.addEventListener("end", () => dragging(false));

  function resize() {
    const width = host.clientWidth; const height = host.clientHeight;
    if (!(width > 0 && height > 0)) return;
    renderer.setSize(width, height);
    camera.aspect = width / height;
    camera.updateProjectionMatrix();
    requestRender();
  }
  new ResizeObserver(resize).observe(host);

  const local = point => new THREE.Vector3(point[0] - model.center[0], point[1] - model.center[1], point[2] - model.center[2]);
  function replace(key, object) {
    if (groups[key]) { scene.remove(groups[key]); dispose(groups[key]); }
    groups[key] = object;
    if (object) scene.add(object);
    requestRender();
  }

  function paint() {
    const mesh = groups.mesh;
    if (!mesh) return;
    const colors = mesh.geometry.getAttribute("color");
    const array = colors.array;
    const fill = (facet, rgb) => { for (let j = 0; j < 9; j += 3) { array[9 * facet + j] = rgb[0]; array[9 * facet + j + 1] = rgb[1]; array[9 * facet + j + 2] = rgb[2]; } };
    for (let facet = 0; facet < model.facets; facet += 1) fill(facet, model.hidden.has(facet) ? COLORS.hidden : COLORS.base);
    for (const facet of model.hint) if (facet >= 0 && facet < model.facets && !model.hidden.has(facet)) fill(facet, COLORS.hinted);
    const chosen = model.rejected ? COLORS.rejected : COLORS.selected;
    for (const facet of model.selection) if (facet >= 0 && facet < model.facets) fill(facet, chosen);
    colors.needsUpdate = true;
    requestRender();
  }

  /** Show a mesh: positions in file units (9 floats per facet), scaled to mm. */
  function setMesh(positions, scaleToMm, hiddenFacets = []) {
    const facets = positions.length / 9;
    if (!(facets >= 1)) throw new Error("setMesh needs at least one facet.");
    const low = [Infinity, Infinity, Infinity]; const high = [-Infinity, -Infinity, -Infinity];
    for (let i = 0; i < positions.length; i += 1) {
      const value = positions[i] * scaleToMm; const axis = i % 3;
      if (value < low[axis]) low[axis] = value;
      if (value > high[axis]) high[axis] = value;
    }
    model.center = [0, 1, 2].map(axis => 0.5 * (low[axis] + high[axis]));
    model.radius = Math.max(1e-3, 0.5 * Math.hypot(high[0] - low[0], high[1] - low[1], high[2] - low[2]));
    markRadius = null;
    model.facets = facets;
    model.hidden = new Set(hiddenFacets);
    model.selection = [];
    model.rejected = false;
    model.hint = [];
    const display = new Float32Array(positions.length);
    const normals = new Float32Array(positions.length);
    for (let facet = 0; facet < facets; facet += 1) {
      const p = [];
      for (let k = 0; k < 9; k += 1) { p.push(positions[9 * facet + k] * scaleToMm); display[9 * facet + k] = p[k] - model.center[k % 3]; }
      // Flat normals from the winding (stored STL normals may be zero).
      const ux = p[3] - p[0], uy = p[4] - p[1], uz = p[5] - p[2], vx = p[6] - p[0], vy = p[7] - p[1], vz = p[8] - p[2];
      let nx = uy * vz - uz * vy, ny = uz * vx - ux * vz, nz = ux * vy - uy * vx;
      const length = Math.hypot(nx, ny, nz) || 1;
      nx /= length; ny /= length; nz /= length;
      for (let j = 0; j < 9; j += 3) { normals[9 * facet + j] = nx; normals[9 * facet + j + 1] = ny; normals[9 * facet + j + 2] = nz; }
    }
    const geometry = new THREE.BufferGeometry();
    geometry.setAttribute("position", new THREE.BufferAttribute(display, 3));
    geometry.setAttribute("normal", new THREE.BufferAttribute(normals, 3));
    geometry.setAttribute("color", new THREE.BufferAttribute(new Float32Array(display.length), 3));
    geometry.computeBoundingSphere();
    // Non-indexed and in file order: the raycaster's faceIndex is the STL facet id.
    const mesh = new THREE.Mesh(geometry, partMaterial(look));
    mesh.userData.look = mesh.material;
    endDrag();
    ["outline", "side", "overlay", "hover", "border", "handles"].forEach(key => replace(key, null));
    border.handles = [];
    border.hot = null;
    replace("mesh", mesh);
    forgetSurface();
    const axes = new THREE.AxesHelper(model.radius * 0.25);
    axes.position.copy(local(low));
    replace("axes", axes);
    paint();
    view("iso");
  }

  /** Remove the mesh and everything drawn on it (a file the server refused). */
  function clear() {
    endDrag();
    ["mesh", "outline", "side", "overlay", "axes", "hover", "border", "handles"].forEach(key => replace(key, null));
    model.facets = 0;
    model.hidden = new Set();
    model.selection = [];
    model.rejected = false;
    model.hint = [];
    border.handles = [];
    border.hot = null;
    forgetSurface();
  }

  /**
   * Tint facets faintly (what a click would take: main.js's hint under the pointer), or none; the selection's and the
   * hidden facets keep their colours (UI review 2026-12-14, 4.3).
   */
  function setHint(facets) {
    const next = Array.isArray(facets) ? facets : [];
    if (next.length === model.hint.length && next.every((facet, index) => facet === model.hint[index])) return;
    model.hint = next;
    paint();
  }

  function setSelection(facets, {rejected = false} = {}) {
    model.selection = Array.isArray(facets) ? facets : [];
    model.rejected = rejected;
    forgetSurface();
    paint();
  }

  function polyline(points, color, closed = false) {
    const geometry = new THREE.BufferGeometry().setFromPoints(points.map(local));
    const material = lineMaterial({color});
    return closed ? new THREE.LineLoop(geometry, material) : new THREE.Line(geometry, material);
  }

  /** The selection's outer boundary (a loop of STL points in mm). */
  function setOutline(loop) {
    const outline = Array.isArray(loop) && loop.length > 1 ? polyline(loop, cssInk(host, "outline"), true) : null;
    outline?.traverse(node => { if (node.material) Object.assign(node.material.userData, {color: cssInk(host, "outline"), ink: "outline"}); });
    replace("outline", outline);
  }

  /**
   * Highlight the tail exit with tubes: one run of STL points in mm, a list of runs, or none; `outsideRuns`
   * (runs of STL points: a border edge's parts beyond the surface) are dashed in the same colour.
   */
  function setSide(points, {outsideRuns = null} = {}) {
    const runs = (Array.isArray(points?.[0]?.[0]) ? points : [points]).filter(run => Array.isArray(run) && run.length > 1);
    const outside = polylines(outsideRuns).map(run => run.map(local));
    if (!runs.length && !outside.length) { replace("side", null); return; }
    const radius = Math.max(0.15, marks() * 0.006);
    const group = new THREE.Group();
    // Long dashes on the surface (UI review 2026-12-14, section 9: the exit told from the border's solid line and the
    // selection's outline by its shape, not by its colour alone), SIDE_DASH of the short dash of beyond the surface.
    const dash = Math.max(0.5, marks() * 0.025);
    if (runs.length) group.add(tubes(runs.map(run => run.map(local)), radius, COLORS.side, {dash: [SIDE_DASH[0] * dash, SIDE_DASH[1] * dash]}));
    // Dashed short like the border beyond the surface (setBorder), at the exit's thickness (over the border's dashes).
    const dashed = outside.length ? tubes(outside, radius, COLORS.side, {dash: [dash, 0.7 * dash]}) : null;
    if (dashed) group.add(dashed);
    group.userData = {segments: runs.reduce((total, run) => total + run.length - 1, 0), outsideSegments: dashed?.userData.segments || 0};
    replace("side", group);
  }

  function segments(runs) {
    const points = [];
    for (const run of Array.isArray(runs) ? runs : []) {
      for (let i = 0; i + 1 < run.length; i += 1) points.push(local(run[i]), local(run[i + 1]));
    }
    return new THREE.BufferGeometry().setFromPoints(points);
  }

  function edgeEnds(runs) {
    // The ends of a board's mapped outline runs that meet no other run's end: where the board leaves the
    // surface (a closed run, or two runs joined at the outline's first point, has none).
    const ends = [];
    for (const run of Array.isArray(runs) ? runs : []) if (Array.isArray(run) && run.length > 1) ends.push(run[0], run[run.length - 1]);
    const same = (a, b) => Math.hypot(a[0] - b[0], a[1] - b[1], a[2] - b[2]) < 1e-6;
    return ends.filter((point, index) => !ends.some((other, k) => k !== index && same(point, other)));
  }

  /** The mapped sensor: overlay runs, markers where a board leaves the surface, and taxel discs; null clears it. */
  function setOverlay(map, {taxelRadiusMm = 0.5} = {}) {
    if (!map) { replace("overlay", null); return; }
    const group = new THREE.Group();
    for (const key of ["row", "column", "field"]) {
      const material = lineMaterial({color: COLORS[key], transparent: true});
      material.userData.color = COLORS[key];
      group.add(new THREE.LineSegments(segments(map.overlay?.[key]), material));
    }
    let markers = 0;
    for (const key of ["row", "column"]) {
      const ends = edgeEnds(map.overlay?.[key]);
      if (!ends.length) continue;
      // Large and in one dark colour of their own, so that they stand out against the board's line where it leaves;
      // rings facing the camera (sprites), told from the taxels' discs by their shape (UI review 2026-12-14, section 9).
      const size = 2 * Math.max(0.6, marks() * 0.02) * (1 + LEAVE_RING / 2);
      const material = spriteMaterial({map: ringTexture(), color: cssInk(host, "leave"), transparent: true});
      Object.assign(material.userData, {color: cssInk(host, "leave"), ink: "leave"});
      for (const point of ends) {
        const ring = new THREE.Sprite(material);
        ring.position.copy(local(point));
        ring.scale.set(size, size, 1);
        group.add(ring);
      }
      markers += ends.length;
    }
    group.userData.markers = markers;
    const taxels = Array.isArray(map.taxels) ? map.taxels : [];
    if (taxels.length) {
      const disc = new THREE.CircleGeometry(Math.max(0.05, taxelRadiusMm), 16);
      const material = markerMaterial({color: COLORS.taxel, side: THREE.DoubleSide, transparent: true});
      material.userData.color = COLORS.taxel;
      const instances = new THREE.InstancedMesh(disc, material, taxels.length);
      const matrix = new THREE.Matrix4(); const rotation = new THREE.Quaternion(); const unit = new THREE.Vector3(1, 1, 1);
      const zAxis = new THREE.Vector3(0, 0, 1);
      taxels.forEach((taxel, index) => {
        const normal = new THREE.Vector3(...taxel.normal).normalize();
        rotation.setFromUnitVectors(zAxis, normal);
        const position = local(taxel.xyz_mm).addScaledVector(normal, TAXEL_LIFT_MM);
        instances.setMatrixAt(index, matrix.compose(position, rotation, unit));
      });
      instances.instanceMatrix.needsUpdate = true;
      group.add(instances);
    }
    group.userData.taxels = taxels.length;
    replace("overlay", group);
    setOverlayStale(overlayStale);
  }

  /** Grey the overlay while the form no longer matches the mapped build. */
  function setOverlayStale(stale) {
    overlayStale = Boolean(stale);
    groups.overlay?.traverse(node => {
      if (!node.material?.userData?.color) return;
      node.material.color.setHex(overlayStale ? COLORS.stale : node.material.userData.color);
      node.material.opacity = overlayStale ? 0.45 : 1;
    });
    requestRender();
  }

  // The bands of the view its tools cover (CSS px: `top` at its top and bottom, `side` at its left and right), kept clear
  // when the camera frames the part or a selection (setClearance; main.js measures them).
  let clearance = {top: 0, side: 0};
  function setClearance(next = {}) { clearance = {top: Math.max(0, next.top || 0), side: Math.max(0, next.side || 0)}; }
  function room(bands) {
    // The half size a framed sphere may take: the view's smaller half less the tools' bands (a third of it at least).
    const rect = renderer.domElement.getBoundingClientRect();
    const [halfW, halfH] = [Math.max(rect.width, 1) / 2, Math.max(rect.height, 1) / 2];
    return {halfH, basis: Math.min(halfH, halfW), room: Math.max(Math.min(halfH - bands.top, halfW - bands.side), Math.min(halfH, halfW) / 3)};
  }

  function view(direction, bands = clearance) {
    const d = VIEWS[direction] || VIEWS.iso;
    const length = Math.hypot(...d);
    controls.target.set(0, 0, 0);
    camera.up.set(0, 0, 1);
    if (direction === "+z" || direction === "-z") camera.up.set(0, 1, 0);
    // 3.4 radii away, farther by as much as the tools' bands take from the view.
    const space = room({top: bands.top || 0, side: bands.side || 0});
    const distance = model.radius * 3.4 * space.basis / space.room;
    camera.position.set(d[0] / length * distance, d[1] / length * distance, d[2] / length * distance);
    camera.near = model.radius * 0.01;
    camera.far = model.radius * 40;
    camera.updateProjectionMatrix();
    controls.update();
    requestRender();
  }

  /** Look at a point along a normal (both STL frame), framing a sphere of `radius` mm around it, centred and clear of
   *  `bands` (CSS px of the view covered by tools: `top` at its top and bottom, `side` at its left and right). */
  function lookAt(point, normal, radius = model.radius, bands = clearance) {
    const target = local(point);
    const n = new THREE.Vector3(...normal);
    if (!(n.length() > 0)) return;
    n.normalize();
    controls.target.copy(target);
    camera.up.set(0, 0, 1);
    if (Math.abs(n.z) > 0.9) camera.up.set(0, 1, 0);
    // A length r at distance d spans r / (d tan(fov / 2)) of the half height; the sphere keeps to the room the tools
    // leave (without any, the half of the smaller side, as before).
    const space = room({top: bands.top || 0, side: bands.side || 0});
    const tan = Math.tan(THREE.MathUtils.degToRad(camera.fov / 2));
    camera.position.copy(target).addScaledVector(n, Math.max(radius, 0.5) * 1.15 * space.halfH / (space.room * tan));
    controls.update();
    requestRender();
  }

  function ndc(clientX, clientY) {
    const rect = renderer.domElement.getBoundingClientRect();
    return new THREE.Vector2(((clientX - rect.left) / rect.width) * 2 - 1, -((clientY - rect.top) / rect.height) * 2 + 1);
  }

  /** The facet under a screen point: {facet, point (STL mm)} or null. */
  function pick(clientX, clientY) {
    if (!groups.mesh) return null;
    raycaster.setFromCamera(ndc(clientX, clientY), camera);
    const hit = raycaster.intersectObject(groups.mesh, false)[0];
    if (!hit) return null;
    return {facet: hit.faceIndex, point: [hit.point.x + model.center[0], hit.point.y + model.center[1], hit.point.z + model.center[2]]};
  }

  /** Screen position (client px) of an STL point in mm, or null behind the camera. */
  function project(point) {
    const v = local(point).project(camera);
    if (v.z > 1) return null;
    const rect = renderer.domElement.getBoundingClientRect();
    return [rect.left + (v.x + 1) / 2 * rect.width, rect.top + (1 - v.y) / 2 * rect.height];
  }

  /**
   * The point of the runs (side polylines, STL mm) nearest a screen point within SIDE_PICK_PX:
   * {index (of the run), point (STL mm, interpolated on the nearest segment)}, or null.
   */
  function nearestPoint(runs, clientX, clientY) {
    let best = null;
    runs.forEach((run, index) => {
      for (let i = 0; i + 1 < run.length; i += 1) {
        const a = project(run[i]); const b = project(run[i + 1]);
        if (!a || !b) continue;
        const dx = b[0] - a[0]; const dy = b[1] - a[1];
        const t = Math.max(0, Math.min(1, ((clientX - a[0]) * dx + (clientY - a[1]) * dy) / (dx * dx + dy * dy || 1)));
        const distance = Math.hypot(clientX - a[0] - t * dx, clientY - a[1] - t * dy);
        if (!best || distance < best.distance) best = {index, distance, point: [0, 1, 2].map(k => run[i][k] + t * (run[i + 1][k] - run[i][k]))};
      }
    });
    return best && best.distance <= SIDE_PICK_PX ? {index: best.index, point: best.point} : null;
  }
  /** Index of the run nearest a screen point within SIDE_PICK_PX, or null. */
  function nearestRun(runs, clientX, clientY) {
    return nearestPoint(runs, clientX, clientY)?.index ?? null;
  }

  // -- occlusion-aware picking ----------------------------------------------------------------

  const toStl = v => [v.x + model.center[0], v.y + model.center[1], v.z + model.center[2]];
  const sightTolerance = () => Math.max(SIGHT_TOLERANCE_MM, SIGHT_TOLERANCE_REL * model.radius);
  function eye() {
    camera.updateMatrixWorld();
    return new THREE.Vector3().setFromMatrixPosition(camera.matrixWorld);
  }

  /** Client px and clip w (the depth along the view) of an STL point, or null behind the camera (current matrices). */
  function screenOf(point, rect = renderer.domElement.getBoundingClientRect()) {
    const v = local(point).applyMatrix4(camera.matrixWorldInverse);
    const w = -v.z;
    if (!(w > 0)) return null;
    v.applyMatrix4(camera.projectionMatrix);
    if (v.z > 1) return null;
    return {x: rect.left + (v.x + 1) / 2 * rect.width, y: rect.top + (1 - v.y) / 2 * rect.height, w};
  }

  /**
   * Whether the part hides an STL point from the camera: the camera's ray to the point meets the mesh more
   * than the sight tolerance plus `slackMm` before it.  A point on the mesh's surface facing the camera, or
   * on a silhouette, is visible.
   */
  function occluded(point, slackMm = 0) {
    if (!groups.mesh || !isPoint(point)) return false;
    const origin = eye();
    const direction = local(point).sub(origin);
    const distance = direction.length();
    const tolerance = sightTolerance() + slackMm;
    if (!(distance > tolerance)) return false;
    sightRay.set(origin, direction.divideScalar(distance));
    sightRay.near = 0;
    sightRay.far = distance - tolerance;
    return sightRay.intersectObject(groups.mesh, false).length > 0;
  }
  /** Whether an STL point (mm) is in sight of the camera (not hidden by the part). */
  function isVisible(point) {
    return isPoint(point) && !occluded(point);
  }

  /**
   * nearestPoint for points in sight only: the point of the runs (STL mm) nearest a screen point within
   * SIDE_PICK_PX that the part does not hide, {index (of the run), point (STL mm, on the segment under
   * the cursor's projection, perspective-correct), distance (px)}, or null.  A side behind the part never
   * wins over the visible side under the cursor.  Near a corner (runs within `tiePx` of the nearest) the
   * longest run wins; {tiePx: 0} keeps the nearest.
   */
  function nearestVisiblePoint(runs, clientX, clientY, {tiePx = TIE_PX} = {}) {
    camera.updateMatrixWorld();
    const rect = renderer.domElement.getBoundingClientRect();
    const candidates = []; const lengths = [];
    (Array.isArray(runs) ? runs : []).forEach((run, index) => {
      lengths[index] = 0;
      if (!Array.isArray(run)) return;
      for (let i = 0; i + 1 < run.length; i += 1) {
        if (!isPoint(run[i]) || !isPoint(run[i + 1])) continue;
        lengths[index] += distance3(run[i], run[i + 1]);
        const a = screenOf(run[i], rect); const b = screenOf(run[i + 1], rect);
        if (!a || !b) continue;
        const dx = b.x - a.x; const dy = b.y - a.y;
        const t = Math.max(0, Math.min(1, ((clientX - a.x) * dx + (clientY - a.y) * dy) / (dx * dx + dy * dy || 1)));
        const distance = Math.hypot(clientX - a.x - t * dx, clientY - a.y - t * dy);
        if (distance > SIDE_PICK_PX) continue;
        // The screen parameter t back on the 3D segment: s = t wA / ((1 - t) wB + t wA).
        const s = t * a.w / ((1 - t) * b.w + t * a.w);
        candidates.push({index, distance, point: [0, 1, 2].map(k => run[i][k] + s * (run[i + 1][k] - run[i][k]))});
      }
    });
    candidates.sort((p, q) => p.distance - q.distance || p.index - q.index);
    const inSight = new Map();
    let best = null;
    for (const candidate of candidates) {
      if (best && candidate.distance > best.distance + tiePx) break;
      if (inSight.has(candidate.index) || occluded(candidate.point)) continue;
      inSight.set(candidate.index, candidate);
      best ??= candidate;
    }
    if (!best) return null;
    let chosen = best;
    for (const candidate of inSight.values()) if (lengths[candidate.index] > lengths[chosen.index] + 1e-9) chosen = candidate;
    return {index: chosen.index, point: chosen.point, distance: chosen.distance};
  }

  const sideRadius = () => Math.max(0.15, marks() * 0.006);
  /** Highlight the side under the cursor (a run of STL points, a list of runs, or null), around the exit's tube. */
  function setHoverRun(run) {
    const runs = polylines(run).map(points => points.map(local));
    replace("hover", runs.length ? tubes(runs, 1.6 * sideRadius(), COLORS.hover, {opacity: 0.55}) : null);
  }

  // -- the border ------------------------------------------------------------------------------

  /**
   * The user's border on the part: `loop` is its points on the surface (STL mm; a closed loop, null
   * entries where it leaves the surface; or a list of open runs) drawn as a solid tube, and
   * `outsideRuns` its parts beyond the surface (runs of STL points), dashed: no taxels there.
   * null (and no outside runs) removes it.
   */
  function setBorder(loop, {outsideRuns = null} = {}) {
    const inside = polylines(loop, {closed: true}).map(run => run.map(local));
    const outside = polylines(outsideRuns).map(run => run.map(local));
    if (!inside.length && !outside.length) { replace("border", null); return; }
    const group = new THREE.Group();
    const radius = Math.max(0.1, marks() * 0.004);
    const solid = inside.length ? tubes(inside, radius, COLORS.border) : null;
    const dash = Math.max(0.5, marks() * 0.025);
    const dashed = outside.length ? tubes(outside, radius, COLORS.borderOutside, {dash: [dash, 0.7 * dash]}) : null;
    [solid, dashed].forEach(part => part && group.add(part));
    group.userData = {segments: solid?.userData.segments || 0, outsideSegments: dashed?.userData.segments || 0};
    replace("border", group);
  }

  /** The handle's drawn radius in mm at its distance from the camera (HANDLE_PX on screen). */
  function handleSize(position, kind, from = eye()) {
    const height = renderer.domElement.clientHeight || 1;
    const perPixel = 2 * Math.tan(THREE.MathUtils.degToRad(camera.fov / 2)) / height;
    return Math.max(1e-6, from.distanceTo(position) * perPixel * HANDLE_PX[kind]);
  }

  /**
   * The border's drag handles: [{kind: "vertex"|"edge", index, xyz (STL mm), selected (drawn red)}] or null; shown while
   * editing.  The list's order is the priority where handles overlap on screen (the selected and the hot one first).
   * `edges`: the border's edges on the part, by edge index (runs of STL points, or a function returning them when a
   * press needs them), so a press on an edge's line drags it.
   */
  function setBorderHandles(list, {edges = null} = {}) {
    border.edges = edges;
    border.shown = null;
    border.handles = (Array.isArray(list) ? list : [])
      .filter(handle => handle && (handle.kind === "vertex" || handle.kind === "edge") && Number.isInteger(handle.index) && isPoint(handle.xyz))
      .map(handle => ({kind: handle.kind, index: handle.index, xyz: handle.xyz.slice(), selected: Boolean(handle.selected)}));
    if (!border.handles.length) { replace("handles", null); return; }
    const group = new THREE.Group();
    const shapes = {vertex: new THREE.SphereGeometry(1, 16, 12), edge: new THREE.OctahedronGeometry(1.2)};
    for (const handle of border.handles) {
      // Drawn over the part (a handle half inside the surface stays whole); a handle the part hides is not drawn.
      const node = new THREE.Group();
      node.position.copy(local(handle.xyz));
      node.userData = {kind: handle.kind, key: `${handle.kind}:${handle.index}`, xyz: handle.xyz, selected: handle.selected};
      const ring = new THREE.Mesh(shapes[handle.kind], markerMaterial({color: COLORS.handleRing, side: THREE.BackSide, depthTest: false, transparent: true}));
      const core = new THREE.Mesh(shapes[handle.kind], markerMaterial({color: COLORS.handle, depthTest: false, transparent: true}));
      ring.scale.setScalar(1.4);
      ring.renderOrder = 20;
      core.renderOrder = 21;
      node.add(ring, core);
      group.add(node);
    }
    group.visible = border.editing;
    replace("handles", group);
    placeHandles();
    paintHandles();
  }
  function paintHandles() {
    groups.handles?.children.forEach(node => node.children[1].material.color.setHex(node.userData.key === border.hot ? COLORS.handleHot : node.userData.selected ? COLORS.handleSelected : COLORS.handle));
    requestRender();
  }
  function setHot(key) {
    if (border.hot === key) return;
    border.hot = key;
    paintHandles();
  }
  // Before each render: the handles' size on screen, and the ones the part hides or that overlap a handle before them
  // (a faceted arc's many short edges) left out; zooming in brings them back.
  function placeHandles() {
    const group = groups.handles;
    if (!group || !group.visible) return;
    const from = eye();
    const rect = renderer.domElement.getBoundingClientRect();
    const placed = [];
    border.shown = new Set();
    const first = node => (node.userData.selected ? 0 : node.userData.key === border.hot ? 1 : 2);
    const nodes = group.children.map((node, order) => ({node, order})).sort((a, b) => first(a.node) - first(b.node) || a.order - b.order);
    for (const {node} of nodes) {
      const hot = node.userData.key === border.hot;
      const size = handleSize(node.position, node.userData.kind, from) * (hot ? 1.3 : 1);
      node.scale.setScalar(size);
      const at = occluded(node.userData.xyz, size) ? null : screenOf(node.userData.xyz, rect);
      const radius = HANDLE_PX[node.userData.kind] * (hot ? 1.3 : 1);
      node.visible = Boolean(at) && !placed.some(p => Math.hypot(p.x - at.x, p.y - at.y) < HANDLE_GAP * (p.radius + radius));
      if (!node.visible) continue;
      placed.push({x: at.x, y: at.y, radius});
      border.shown.add(node.userData.key);
    }
  }

  /** The handle under a screen point (within HANDLE_PICK_PX, in sight; a vertex wins a near tie): {kind, index, xyz} or null. */
  function pickHandle(clientX, clientY) {
    if (!border.handles.length) return null;
    camera.updateMatrixWorld();
    const rect = renderer.domElement.getBoundingClientRect();
    const from = eye();
    const near = [];
    for (const handle of border.handles) {
      if (border.shown && !border.shown.has(`${handle.kind}:${handle.index}`)) continue;  // not drawn: overlapped
      const at = screenOf(handle.xyz, rect);
      const distance = at ? Math.hypot(at.x - clientX, at.y - clientY) : Infinity;
      if (distance <= HANDLE_PICK_PX) near.push({handle, rank: distance - (handle.kind === "vertex" ? TIE_PX : 0)});
    }
    near.sort((a, b) => a.rank - b.rank);
    const found = near.find(({handle}) => !occluded(handle.xyz, handleSize(local(handle.xyz), handle.kind, from)));
    return found ? {kind: found.handle.kind, index: found.handle.index, xyz: found.handle.xyz.slice()} : null;
  }
  /** The border edge whose line (in sight) passes within EDGE_PICK_PX of a screen point: {kind: "edge", index, xyz, line: true} or null. */
  function pickEdgeLine(clientX, clientY) {
    const edges = typeof border.edges === "function" ? border.edges() : border.edges;
    if (!Array.isArray(edges) || !edges.length) return null;
    const near = nearestVisiblePoint(edges, clientX, clientY, {tiePx: 0});
    return near && near.distance <= EDGE_PICK_PX ? {kind: "edge", index: near.index, xyz: near.point.slice(), line: true} : null;
  }
  /** What a press at a screen point grabs while editing: a handle, else an edge's line, else null. */
  function pickBorder(clientX, clientY) {
    return pickHandle(clientX, clientY) ?? pickEdgeLine(clientX, clientY);
  }

  // The selection's facets as a mesh of their own (display coordinates) for the drag's ray, and their
  // triangles for the nearest-facet search beyond the surface; slots[k] is the position in the selection.
  function selectionSurface() {
    if (border.surface) return border.surface;
    const mesh = groups.mesh;
    if (!mesh || model.rejected) return null;
    const source = mesh.geometry.getAttribute("position").array;
    const slots = [];
    model.selection.forEach((facet, slot) => { if (Number.isInteger(facet) && facet >= 0 && facet < model.facets) slots.push(slot); });
    if (!slots.length) return null;
    const positions = new Float32Array(9 * slots.length);
    slots.forEach((slot, k) => positions.set(source.subarray(9 * model.selection[slot], 9 * model.selection[slot] + 9), 9 * k));
    const geometry = new THREE.BufferGeometry();
    geometry.setAttribute("position", new THREE.BufferAttribute(positions, 3));
    geometry.computeBoundingSphere();
    geometry.computeBoundingBox();
    const surface = new THREE.Mesh(geometry, markerMaterial({side: THREE.DoubleSide}));  // never drawn: the drag's ray only
    surface.updateMatrixWorld(true);
    border.surface = {mesh: surface, slots, triangles: null};
    return border.surface;
  }
  function forgetSurface() {
    if (border.surface) dispose(border.surface.mesh);
    border.surface = null;
  }
  /** The selection's facet nearest a display point: {k (in the surface mesh), triangle, distance (mm)} or null. */
  function nearestFacet(surface, point) {
    if (!surface.triangles) {
      const p = surface.mesh.geometry.getAttribute("position").array;
      surface.triangles = surface.slots.map((slot, k) => {
        const o = 9 * k;
        const triangle = new THREE.Triangle(new THREE.Vector3(p[o], p[o + 1], p[o + 2]), new THREE.Vector3(p[o + 3], p[o + 4], p[o + 5]), new THREE.Vector3(p[o + 6], p[o + 7], p[o + 8]));
        return triangle.getArea() > 1e-12 ? triangle : null;  // a degenerate facet has no plane
      });
    }
    const closest = new THREE.Vector3();
    let best = null;
    surface.triangles.forEach((triangle, k) => {
      if (!triangle) return;
      const distance = triangle.closestPointToPoint(point, closest).distanceTo(point);
      if (!best || distance < best.distance) best = {k, triangle, distance};
    });
    return best;
  }

  /**
   * The drag's point under a screen point: the ray's first hit on the selection's facets ({xyz, facet,
   * selectionIndex}), or beyond them its hit on the plane of the selection's facet nearest `last` (the
   * handle's position, STL mm; facet null).  A plane seen edge-on, or no selection: the plane through `last`
   * facing the camera.
   */
  function dragPoint(clientX, clientY, last) {
    camera.updateMatrixWorld();
    dragRay.setFromCamera(ndc(clientX, clientY), camera);
    const surface = selectionSurface();
    if (surface) {
      const hit = dragRay.intersectObject(surface.mesh, false)[0];
      if (hit) {
        const slot = surface.slots[hit.faceIndex];
        return {xyz: toStl(hit.point), facet: model.selection[slot], selectionIndex: slot};
      }
    }
    const anchor = local(last);
    const target = new THREE.Vector3();
    const nearest = surface ? nearestFacet(surface, anchor) : null;
    if (nearest) {
      const plane = nearest.triangle.getPlane(new THREE.Plane());
      if (dragRay.ray.intersectPlane(plane, target) && target.distanceTo(anchor) <= DRAG_REACH_RADII * model.radius) {
        return {xyz: toStl(target), facet: null, selectionIndex: null};
      }
    }
    const facing = new THREE.Plane().setFromNormalAndCoplanarPoint(camera.getWorldDirection(new THREE.Vector3()), anchor);
    return dragRay.ray.intersectPlane(facing, target) ? {xyz: toStl(target), facet: null, selectionIndex: null} : null;
  }

  function emitDrag(phase, drag = border.drag) {
    border.onDrag?.({kind: drag.kind, index: drag.index, phase, xyz: drag.last.slice(), facet: drag.facet, selectionIndex: drag.selectionIndex});
  }
  function startDrag(event, handle) {
    // The handle keeps its offset from the pointer: it does not jump to the pointer on the first move.
    const at = screenOf(handle.xyz);
    let facet = null; let selectionIndex = null;
    const surface = selectionSurface();
    const nearest = surface ? nearestFacet(surface, local(handle.xyz)) : null;
    if (nearest && nearest.distance <= sightTolerance()) {
      selectionIndex = surface.slots[nearest.k];
      facet = model.selection[selectionIndex];
    }
    border.drag = {kind: handle.kind, index: handle.index, pointerId: event.pointerId, offset: at ? [at.x - event.clientX, at.y - event.clientY] : [0, 0],
      last: handle.xyz.slice(), facet, selectionIndex, controls: controls.enabled, press: [event.clientX, event.clientY], moved: false};
    controls.enabled = false;
    dragging(true);
    setHot(`${handle.kind}:${handle.index}`);
    renderer.domElement.style.cursor = "grabbing";
    emitDrag("start");
  }
  function endDrag() {
    const drag = border.drag;
    if (!drag) return;
    border.drag = null;
    controls.enabled = drag.controls;
    dragging(false);
    try {
      if (renderer.domElement.hasPointerCapture?.(drag.pointerId)) renderer.domElement.releasePointerCapture(drag.pointerId);
    } catch (error) { /* the pointer is gone */ }
    renderer.domElement.style.cursor = "";
    emitDrag("end", drag);
  }

  /** callback({kind, index, phase: "start"|"move"|"end", xyz, facet, selectionIndex}) while a handle is dragged; null removes it. */
  function onBorderDrag(callback) {
    border.onDrag = typeof callback === "function" ? callback : null;
  }
  /** Editing on: the handles are shown and a left press on one drags it (no orbit); off: hidden, click and orbit as before. */
  function setBorderEditing(on) {
    border.editing = Boolean(on);
    touchAction(border.editing ? "none" : "pan-y");
    if (!border.editing) {
      endDrag();
      setHot(null);
      renderer.domElement.style.cursor = "";
    }
    if (groups.handles) groups.handles.visible = border.editing;
    placeHandles();
    requestRender();
  }

  // While editing, a left press on a handle drags it.  These listeners sit on the host in the capture
  // phase, so they run before the orbit controls' and the click's listeners on the canvas, which then
  // never see the press, the moves or the release of a handle drag.
  const canvas = renderer.domElement;
  // A vertical swipe scrolls the page on a touch screen; a drag across turns the view (OrbitControls set "none").  A
  // touch's moves are held back from OrbitControls (it listens on the document; the pointer is captured to the canvas)
  // until it has gone TOUCH_SLOP_PX across and more across than along, then the turn catches up from where the touch
  // began (as onpart.js); a second finger (a pinch) lets every move through.  While the border is edited the view takes
  // every touch again (a handle is dragged any way): setBorderEditing.
  const touchAction = value => { canvas.style.touchAction = value; host.style.touchAction = value; };
  touchAction("pan-y");
  const touch = {id: null, x: 0, y: 0, across: false};
  canvas.addEventListener("pointerdown", event => {
    if (event.pointerType !== "touch") return;
    if (touch.id === null) Object.assign(touch, {id: event.pointerId, x: event.clientX, y: event.clientY, across: false});
    else touch.across = true;
  });
  canvas.addEventListener("pointermove", event => {
    if (event.pointerType !== "touch" || event.pointerId !== touch.id || touch.across || border.editing) return;
    const across = Math.abs(event.clientX - touch.x); const along = Math.abs(event.clientY - touch.y);
    if (across >= TOUCH_SLOP_PX && across > along) touch.across = true;
    else event.stopPropagation();
  });
  const touchEnd = event => { if (event.pointerId === touch.id) touch.id = null; };
  canvas.addEventListener("pointerup", touchEnd);
  canvas.addEventListener("pointercancel", touchEnd);
  host.addEventListener("pointerdown", event => {
    if (event.target !== canvas || !border.editing || border.drag || event.button !== 0) return;
    const handle = pickBorder(event.clientX, event.clientY);
    if (!handle) return;
    event.stopImmediatePropagation();
    event.preventDefault();
    try { canvas.setPointerCapture(event.pointerId); } catch (error) { /* not an active pointer */ }
    startDrag(event, handle);
  }, {capture: true});
  host.addEventListener("pointermove", event => {
    const drag = border.drag;
    if (drag) {
      if (event.pointerId !== drag.pointerId) return;
      event.stopImmediatePropagation();
      if (Math.hypot(event.clientX - drag.press[0], event.clientY - drag.press[1]) >= CLICK_PX) drag.moved = true;
      const point = dragPoint(event.clientX + drag.offset[0], event.clientY + drag.offset[1], drag.last);
      if (!point) return;
      Object.assign(drag, {last: point.xyz, facet: point.facet, selectionIndex: point.selectionIndex});
      emitDrag("move");
      return;
    }
    if (!border.editing || event.target !== canvas || event.buttons !== 0) return;
    const handle = pickBorder(event.clientX, event.clientY);
    setHot(handle ? `${handle.kind}:${handle.index}` : null);
    canvas.style.cursor = handle ? "grab" : "";
  }, {capture: true});
  const release = event => {
    const drag = border.drag;
    if (!drag || event.pointerId !== drag.pointerId) return;
    event.stopImmediatePropagation();
    endDrag();
    // A press on an edge that did not move is a click (the Base edge tool picks that edge).
    if (event.type === "pointerup" && drag.kind === "edge" && !drag.moved && onClick) {
      onClick({clientX: event.clientX, clientY: event.clientY, shiftKey: event.shiftKey, altKey: event.altKey});
    }
    const handle = event.type === "pointerup" ? pickBorder(event.clientX, event.clientY) : null;
    setHot(handle ? `${handle.kind}:${handle.index}` : null);
    if (handle) canvas.style.cursor = "grab";
  };
  host.addEventListener("pointerup", release, {capture: true});
  host.addEventListener("pointercancel", release, {capture: true});
  canvas.addEventListener("lostpointercapture", event => { if (border.drag && event.pointerId === border.drag.pointerId) endDrag(); });

  // A press that moves less than CLICK_PX is a click; a longer drag orbits.
  let press = null;
  renderer.domElement.addEventListener("pointerdown", event => {
    press = event.button === 0 ? {x: event.clientX, y: event.clientY} : null;
  });
  renderer.domElement.addEventListener("pointerup", event => {
    if (!press || event.button !== 0) return;
    const moved = Math.hypot(event.clientX - press.x, event.clientY - press.y);
    press = null;
    if (moved < CLICK_PX && onClick) onClick({clientX: event.clientX, clientY: event.clientY, shiftKey: event.shiftKey, altKey: event.altKey});
  });

  // A lost context (a GPU reset; a phone's tab long in the background): three.js makes its state again when it comes back
  // (its own listener runs first), and the part, the markers and their materials upload again as they are drawn.  The
  // studio (a render target, lost with the context) is made again (or not, studioFor) for the part's material; the lost
  // one is dropped, never disposed (a dispose now has three.js delete the lost context's GL objects in the new one:
  // Chrome's "WebGL: INVALID_OPERATION: delete: object does not belong to this context", as the sensor on the part had,
  // the review of 2026-11-05); the garbage collector takes its JS side.  Then the view is drawn again.
  canvas.addEventListener("webglcontextrestored", () => {
    look.environment = studioFor(renderer);
    if (groups.mesh) groups.mesh.userData.look.envMap = look.environment?.texture || null;
    requestRender();
  });

  /**
   * The checks' reads of the look (probe only; main.js answers "fpc:view-look" with them under ?probe): the drawing as it
   * is, in the drawing buffer's device pixels, each read a render and a gl.readPixels in this task.  The part drawn alone
   * lit, without the studio's reflections (envMapIntensity 0) and without the tone mapping, in its facets' own colours
   * unlit (which pixel shows which meaning colour) and with its normals (the camera's frame); for each of paint's colours
   * seen (base, hidden, selected, rejected) its pixels drawn whole (the same colour round them): px, their median sRGB
   * lit (rgb), the part's alone of those toward the key (toward: the normal within TOWARD_KEY's cosine of LIGHTS.key.at)
   * and turned from it (away: under TURNED_FROM), the share the studio lightens by PROBE_LEVEL or more and by how much on
   * average and at most (sheen: its faint frosted reflection), and the share the tone mapping changes by PROBE_LEVEL or
   * more (toned); each marker group drawn alone over the part (drawn black), its pixels and the colour most of them show
   * (rgb: its own, unlit); the background's median, whether the part mirrors the studio (studio), and the renderer's
   * textures, geometries and programs (memory: a model's load leaves no render target or texture behind).
   */
  function pixels() {
    if (!probe || !groups.mesh) return null;
    const gl = renderer.getContext();
    const {x: width, y: height} = renderer.getDrawingBufferSize(new THREE.Vector2());
    const read = () => {
      render();
      const data = new Uint8Array(4 * width * height);
      gl.readPixels(0, 0, width, height, gl.RGBA, gl.UNSIGNED_BYTE, data);
      return data;
    };
    const part = groups.mesh; const material = part.material;
    const lit = read();
    const markers = Object.entries(groups).filter(([key, group]) => group && key !== "mesh" && group.visible);
    markers.forEach(([, group]) => { group.visible = false; });
    const bare = read();
    const intensity = material.envMapIntensity;
    material.envMapIntensity = 0;
    const matte = read();
    material.envMapIntensity = intensity;
    const tone = renderer.toneMapping;
    renderer.toneMapping = THREE.NoToneMapping;
    const untoned = read();
    renderer.toneMapping = tone;
    const offset = {side: THREE.DoubleSide, polygonOffset: true, polygonOffsetFactor: 1, polygonOffsetUnits: 1};
    const passes = {materials: []};
    for (const [name, pass] of [["keys", markerMaterial({vertexColors: true, ...offset})], ["normals", new THREE.MeshNormalMaterial(offset)],
      ["black", markerMaterial({color: 0x000000, ...offset})]]) {
      part.material = pass;
      passes[name] = read();
      passes.materials.push(pass);
    }
    const drawn = {};
    for (const [name, group] of markers) {
      // Its pixels: those it changes over the black part; its colour: the one most of them show (where it is drawn whole).
      group.visible = true;
      const alone = read();
      group.visible = false;
      const counts = new Map();
      let px = 0;
      for (let k = 0; k < alone.length; k += 4) {
        if (alone[k] === passes.black[k] && alone[k + 1] === passes.black[k + 1] && alone[k + 2] === passes.black[k + 2]) continue;
        const rgb = (alone[k] << 16) | (alone[k + 1] << 8) | alone[k + 2];
        counts.set(rgb, (counts.get(rgb) || 0) + 1);
        px += 1;
      }
      let most = null;
      for (const [rgb, count] of counts) if (!most || count > most[1]) most = [rgb, count];
      drawn[name] = {px, rgb: most ? [most[0] >> 16, (most[0] >> 8) & 255, most[0] & 255] : null};
    }
    passes.materials.forEach(pass => pass.dispose());
    part.material = material;
    markers.forEach(([, group]) => { group.visible = true; });
    render();
    // Which of paint's colours a pixel shows (its sRGB within 2 levels: the GPU's rounding), and the background's.
    const sRGB = rgb => { const hex = new THREE.Color().setRGB(...rgb).getHex(); return [hex >> 16, (hex >> 8) & 255, hex & 255]; };
    const colours = ["base", "hidden", "selected", "rejected"].map(name => [name, sRGB(COLORS[name])]);
    const keys = passes.keys; const normals = passes.normals;
    const colourAt = k => {
      for (const [name, [r, g, b]] of colours) if (Math.abs(keys[k] - r) <= 2 && Math.abs(keys[k + 1] - g) <= 2 && Math.abs(keys[k + 2] - b) <= 2) return name;
      return null;
    };
    const clear = scene.background.getHex();
    const toward = new THREE.Vector3(...LIGHTS.key.at).normalize();
    const lists = {};
    const background = [];
    for (let y = 1; y < height - 1; y += 1) {
      for (let x = 1; x < width - 1; x += 1) {
        const k = 4 * (y * width + x);
        const name = colourAt(k);
        if (!name) {
          if (((keys[k] << 16) | (keys[k + 1] << 8) | keys[k + 2]) === clear) background.push(k);
          continue;
        }
        if ([k - 4, k + 4, k - 4 * width, k + 4 * width].some(near => colourAt(near) !== name)) continue;
        const facing = (normals[k] / 127.5 - 1) * toward.x + (normals[k + 1] / 127.5 - 1) * toward.y + (normals[k + 2] / 127.5 - 1) * toward.z;
        const list = lists[name] ||= {all: [], toward: [], away: []};
        list.all.push(k);
        if (facing >= TOWARD_KEY) list.toward.push(k);
        if (facing < TURNED_FROM) list.away.push(k);
      }
    }
    const median = (data, at) => (at.length ? [0, 1, 2].map(channel => {
      const histogram = new Uint32Array(256);
      at.forEach(k => { histogram[data[k + channel]] += 1; });
      let seen = 0;
      for (let level = 0; level < 256; level += 1) { seen += histogram[level]; if (2 * seen >= at.length) return level; }
      return 255;
    }) : null);
    const classes = {};
    for (const [name, list] of Object.entries(lists)) {
      let lighter = 0; let more = 0; let most = 0; let toned = 0;
      for (const k of list.all) {
        const sheen = Math.max(bare[k] - matte[k], bare[k + 1] - matte[k + 1], bare[k + 2] - matte[k + 2]);
        lighter += sheen >= PROBE_LEVEL;
        more += Math.max(0, sheen);
        most = Math.max(most, sheen);
        toned += Math.max(Math.abs(bare[k] - untoned[k]), Math.abs(bare[k + 1] - untoned[k + 1]), Math.abs(bare[k + 2] - untoned[k + 2])) >= PROBE_LEVEL;
      }
      const share = count => Math.round((count / list.all.length) * 1e3) / 1e3;
      classes[name] = {px: list.all.length, rgb: median(lit, list.all), toward: median(bare, list.toward), toward_px: list.toward.length,
        away: median(bare, list.away), away_px: list.away.length,
        sheen: {share: share(lighter), mean: Math.round((more / list.all.length) * 10) / 10, max: most}, toned: share(toned)};
    }
    return {buffer: [width, height], studio: Boolean(look.environment), classes, markers: drawn, background: median(lit, background),
      memory: {textures: renderer.info.memory.textures, geometries: renderer.info.memory.geometries, programs: renderer.info.programs?.length ?? null}};
  }

  const gl = renderer.getContext();
  const debug = gl.getExtension("WEBGL_debug_renderer_info");
  const info = {renderer: String(debug ? gl.getParameter(debug.UNMASKED_RENDERER_WEBGL) : gl.getParameter(gl.RENDERER)), three: THREE.REVISION};
  dragMaterial = SOFTWARE_RENDERER.test(info.renderer) ? diffuseMaterial() : null;
  resize();
  return {
    setMesh, clear, setSelection, setHint, setOutline, setSide, setOverlay, setMarkScale, setOverlayStale, view, lookAt, setClearance, pick, project, nearestRun, nearestPoint, resize,
    nearestVisiblePoint, isVisible, setHoverRun, setBorder, setBorderHandles, pickHandle, pickBorder, onBorderDrag, setBorderEditing, pixels,
    info: () => ({...info, overlayTaxels: groups.overlay?.userData.taxels || 0, overlayMarkers: groups.overlay?.userData.markers || 0,
      hoverRun: Boolean(groups.hover), sideSegments: groups.side?.userData.segments || 0, sideOutsideSegments: groups.side?.userData.outsideSegments || 0, borderSegments: groups.border?.userData.segments || 0, borderOutsideSegments: groups.border?.userData.outsideSegments || 0,
      borderHandles: border.handles.length, borderHandlesShown: border.shown ? border.shown.size : null, borderEditing: border.editing, borderDragging: border.drag ? `${border.drag.kind}:${border.drag.index}` : null}),
  };
}
