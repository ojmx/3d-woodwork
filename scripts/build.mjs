// Builds viewer.html: takes src/viewer.template.html, inlines Three.js and the
// sample project so the result is a single self-contained file.
import { build } from 'esbuild';
import { readFileSync, writeFileSync } from 'node:fs';
import { fileURLToPath } from 'node:url';
import path from 'node:path';

const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const r = (p) => path.join(root, p);

const bundle = await build({
  entryPoints: [r('src/three-entry.js')],
  bundle: true, minify: true, format: 'iife', globalName: 'THREE',
  write: false, legalComments: 'inline', target: 'es2020',
});
const threeJs = bundle.outputFiles[0].text.replace(/<\/script/gi, '<\\/script');

const sample = JSON.stringify(JSON.parse(readFileSync(r('projects/box-with-legs.json'), 'utf8')))
  .replace(/</g, '\\u003c');

let html = readFileSync(r('src/viewer.template.html'), 'utf8');
const swap = (marker, value) => {
  if (!html.includes(marker)) throw new Error('Missing marker ' + marker);
  html = html.split(marker).join(value);
};
swap('/*@THREE_BUNDLE@*/', threeJs);
swap('/*@SAMPLE_PROJECT@*/', sample);
writeFileSync(r('viewer.html'), html);
console.log('Built viewer.html (' + Math.round(html.length / 1024) + ' KB)');
