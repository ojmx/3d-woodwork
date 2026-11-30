# 3D woodwork project viewer

`viewer.html` is a single, self-contained file (Three.js is built in, so it works offline). It shows a woodworking project in 3D, with a cut list, fixings and a step-by-step build guide.

- **Open it:** double-click `viewer.html`, or copy it to your phone and open it in the browser. It starts with the built-in test project.
- **Load a project:** tap **Open** and choose a `.json` project file. The viewer remembers the last project you opened on that device.
- **Write a project:** see [PROJECT-FORMAT.md](PROJECT-FORMAT.md) and the example in `projects/box-with-legs.json`.
- If the viewer is hosted on a website, `viewer.html?project=projects/my-build.json` opens that project directly.

## Desktop app (Windows, Chrome or Edge)
The `docs/` folder is the same viewer packaged as an installable app. It has its own window and icon, works offline, lists the projects in `projects/`, and can open `.json` project files from Windows. Host `docs/` on any HTTPS site (for example GitHub Pages: Settings → Pages → branch `main`, folder `/docs`). Then open the site in Edge or Chrome and choose **Install**.

## For developers
`viewer.html` and `docs/` are generated from `src/viewer.template.html`, the projects and `src/pwa/` (run `node scripts/make-icons.cjs` after changing the icon SVGs):

```bash
npm install
npm run build
```
