// Bundles the parts of Three.js the viewer needs into one global "THREE" object,
// so the finished viewer.html works offline with no internet connection.
export * from 'three';
export { OrbitControls } from 'three/examples/jsm/controls/OrbitControls.js';
export { CSS2DRenderer, CSS2DObject } from 'three/examples/jsm/renderers/CSS2DRenderer.js';
