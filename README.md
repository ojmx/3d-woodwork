# 3D woodwork project viewer

`viewer.html` is a single, self-contained file (Three.js is built in, so it works offline). It shows a woodworking project in 3D, with a cut list, fixings and a step-by-step build guide.

- **Open it:** double-click `viewer.html`, or copy it to your phone and open it in the browser. It starts with the built-in test project.
- **Load a project:** tap **Open** and choose a `.json` project file. The viewer remembers the last project you opened on that device.
- **Write a project:** see [PROJECT-FORMAT.md](PROJECT-FORMAT.md) and the example in `projects/box-with-legs.json`.
- If the viewer is hosted on a website, `viewer.html?project=projects/my-build.json` opens that project directly.

## For developers
`viewer.html` is generated from `src/viewer.template.html` and the sample project:

```bash
npm install
npm run build
```
