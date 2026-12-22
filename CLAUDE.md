# CLAUDE.md – Bava Batra bagrut study app

Hebrew (RTL) study app for the Israeli Talmud matriculation exam, tractate Bava Batra ch. 1–2.
It is published in two places from the same source:
1. **GitHub Pages PWA** (this repo, branch `main`, site root): https://eladml30-arch.github.io/Talmud-in-Bava-Batra-matriculation/
2. **claude.ai artifact**: https://claude.ai/artifact/Wb85iiS9T6f7Sbq5JZpRaR (the owner's; declares the `sample` capability for "Claude, check my answer").

The owner writes in Hebrew; answer in Hebrew.

## Layout
- `src/sugyot.py`: `SUGYOT` (17 base sugyot: id, title, daf range into the Sefaria text, summary, per-line annotations `ann` keyed `"2b:5"`) and `TERMS` (glossary).
- `src/flows.py`: `FLOWS[sugya_id]`, the step-by-step 3D journey. Each step is `F(role, who, aramaic_quote, hebrew_explanation, ref)`. `B(heads, *columns)` is a fork into parallel branches. Roles: m q a p d h s k e v c.
- `src/more.py`: chapter-1 completions, merged by `build.py`.
  - `EXT`: extra ranges, annotations and flow steps for s6, s7 and s8.
  - `NEW`: 6 new sugyot (s9b s10b s11b s11c s12b s12c). In the app there are 23 sugyot in total.
  - `NEW_FLOWS` and `NEW_TERMS`.
  - `Q_AI`: AI-written practice questions under the session key `"ai"`. The UI labels them as AI and excludes them from the exam counts and the exam screen.
- `src/q1.py`, `src/q2.py`: real exam questions with the official Ministry model answers. `Q(sessions, num, sugya, title, *blocks)`, where blocks are `C` (quote), `S` (source text) and `T(label, task, official_answer, key_points)`. The session keys (t18 t19 t24 t25 o24w o24 o25) are defined in `build.py`.
- `src/app.html`: the whole UI (vanilla JS plus three.js r128 for the journey). It is written in the claude.ai artifact form: no doctype or head, and it loads three.js from cdnjs.
- `src/data/bb.json`: Sefaria Bava Batra text (William Davidson, CC BY-NC). `src/data/links.txt`: URLs of the exam PDFs.
- Generated, never edit by hand: `data.json`, `index.html`, and the `CACHE` line in `sw.js`.
- Static PWA files: `manifest.webmanifest`, `sw.js`, `icons/`, `three.min.js` (r128, local copy for offline use), `.nojekyll`.

## Build
`python3 src/build.py`. It validates every annotation and flow `ref` against the sugya's text range, and that every task has an answer. It also checks that every segment of chapter 1, from 2a:0 through the "הדרן" line in 17a, belongs to some sugya. It then writes `data.json`, builds the PWA `index.html` from `src/app.html` (doctype and head, manifest, local three.js, install button, SW registration), and bumps `CACHE` in `sw.js` from a content hash. Fix every reported error before shipping.

## Test
Serve the repo root (`python3 -m http.server 8777`) and use Playwright with Chromium (`--use-gl=swiftshader --enable-unsafe-swiftshader` for WebGL). Check:
- the home page;
- a sugya at `#s-s1` and `#s-s1-flow` (the 3D journey: click `#jx` to advance);
- a question at `#q-1`;
- offline: set `context.setOffline(true)` after the first load, then reload.

Check at 390px and at 1280px, with no page errors.

## Publish (only when the owner asks)
- GitHub: commit and push to `main`. Pages serves `main` at `/`.
- claude.ai artifact: publish `src/app.html` as the page, with `files: {"data.json": "data.json"}`, to the URL above. That artifact is shared by link, and viewers see updates immediately.

## Content notes
- Exam answers come verbatim from the official model answers (דגם תשובות). Questions that appeared in several sessions are merged.
- Annotations, flows and key points are AI-written, and the UI says so. When editing them, read the actual Gemara line first (`src/data/bb.json`, index = (daf-1)*2 + (a?0:1)).
