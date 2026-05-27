# NoteTab — Browser Extension

A quick notepad that lives in your browser toolbar. Click the icon, type, done. Notes are saved locally — no account, no cloud, no signup.

Works on **Chrome** and **Firefox** from a single codebase.

---

## Codebase Overview

```
notetab-extension/
  manifest.json   — Extension config (Manifest V3, works on Chrome + Firefox)
  popup.html      — Popup UI (opens when you click the toolbar icon)
  popup.css       — Styles (same dark/light token system as the web app)
  popup.js        — All logic (async chrome.storage.local, tab strip, auto-save)
  icon16.png      — Toolbar icon
  icon48.png      — Extension management page icon
  icon128.png     — Chrome Web Store / Firefox AMO listing icon
  make_icons.py   — Dev tool: regenerates PNG icons (run once, not shipped)
```

### How it differs from the web app

| Web app | Extension |
|---|---|
| `localStorage` (sync) | `chrome.storage.local` (async) |
| Sidebar for notes | Horizontal tab strip at the top |
| Ad banner at bottom | No ads (not permitted in popups) |
| Full browser width | Fixed 380×520 px popup |

### Storage

Uses `chrome.storage.local` (10 MB limit, device-only). A one-line shim handles both Chrome and Firefox:
```js
const api = (typeof browser !== 'undefined' ? browser : chrome).storage.local;
```
Data is stored under the same keys as the web app (`nt_notes`, `nt_active`, `nt_theme`) but in a separate storage namespace — notes do not sync between the extension and the web app.

---

## Running locally (load unpacked)

No build step needed. Load the folder directly into your browser.

### Chrome / Edge / Brave / Opera

1. Open `chrome://extensions` (or `edge://extensions`, `brave://extensions`)
2. Toggle **Developer mode** on (top-right switch)
3. Click **Load unpacked**
4. Select the `notetab-extension/` folder
5. The NoteTab icon appears in your toolbar — pin it for easy access

> Every time you edit a file, click the **↺ refresh** icon on the extension card to reload it.

### Firefox

1. Open `about:debugging`
2. Click **This Firefox** in the left sidebar
3. Click **Load Temporary Add-on…**
4. Navigate to `notetab-extension/` and select `manifest.json`
5. The extension loads — it stays until you close Firefox or remove it manually

> For a persistent install in Firefox, you need a signed extension (see Publishing below) or use Firefox Developer Edition / Nightly with signature enforcement disabled.

---

## Regenerating icons

If you change the icon design, re-run the generator:

```bash
cd notetab-extension
python make_icons.py
```

This overwrites `icon16.png`, `icon48.png`, `icon128.png` and also regenerates `../notetab/favicon.ico`. Python's standard library only — no pip install needed.

---

## Publishing

### Chrome Web Store

1. Zip the extension folder (only the files to ship — exclude `make_icons.py`):
   ```
   icon16.png  icon48.png  icon128.png
   manifest.json  popup.html  popup.css  popup.js
   ```
2. Go to [chrome.google.com/webstore/devconsole](https://chrome.google.com/webstore/devconsole)
3. Pay the one-time **$5** developer registration fee
4. Click **New item** → upload the ZIP
5. Fill in the store listing (name, description, screenshots)
6. Submit for review — Chrome reviews usually take 1–3 business days

### Firefox Add-ons (AMO)

1. Zip the same files (exclude `make_icons.py`)
2. Go to [addons.mozilla.org/developers](https://addons.mozilla.org/developers/)
3. Click **Submit a New Add-on** → upload the ZIP
4. Choose **On this site** (public listing) or **By myself** (self-distribution)
5. Submission is **free** — review takes a few days for new add-ons

### Safari (future)

Safari uses the same WebExtensions API. When you're ready:
```bash
# Run on a Mac with Xcode installed
xcrun safari-web-extension-converter /path/to/notetab-extension/
```
This generates an Xcode project from your existing files with no code changes needed. Requires an Apple Developer account ($99/year) to distribute via the Mac App Store.

---

## Development tips

- **Hot reload in Chrome:** After editing any file, go to `chrome://extensions` and click the refresh icon on the NoteTab card
- **Inspect the popup:** Right-click the extension icon → **Inspect popup** — opens DevTools for the popup window
- **View storage:** In DevTools → Application → Storage → Extension storage → Local storage
- **Firefox DevTools:** On the `about:debugging` page, click **Inspect** next to the extension

---

## Browser support

| Browser | Minimum version | Notes |
|---|---|---|
| Chrome | 88+ | Full MV3 support |
| Edge | 88+ | Chromium-based, identical to Chrome |
| Brave | Any recent | Chromium-based |
| Opera | Any recent | Chromium-based |
| Firefox | 109+ | MV3 support added in v109 |
| Safari | 14+ | Needs Xcode packaging step (see above) |
