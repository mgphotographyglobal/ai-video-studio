# SevenOS Gallery — Getting Started tutorial (YouTube, 1920×1080) — production plan

Status: **asset inspection complete, awaiting owner answers before build/render.** Nothing rendered or published.

## 1. Assets received (9 Dec)

| Asset | File (git-ignored copy) | Facts measured |
|---|---|---|
| Master narration (ElevenLabs, multilingual v2) | `Input/onboarding/vo.mp3` | 251.6 s (4:11.6), mono 44.1 kHz 128 kb/s, −20.2 LUFS, peak −1.7 dBFS, LRA 3.1; 622 words ≈ 2.5 words/s; only 6 pauses ≥ 0.6 s; last word ends 251.26 s |
| Reference video | `Input/onboarding/reference.mp4` | 90.0 s, 1280×720, 25 fps, −14.1 LUFS; 68 shots, 44.7 cuts/min, median shot 0.66 s, max 16.2 s |
| Screenshots IMG_2518–2523 | `Input/onboarding/src/` | 2048×2732 iPad portrait (Safari chrome ≈ top 265 px to crop) |
| Official logo | — | **not received as a separate file** (see §5) |

Transcript (faster-whisper medium, word timestamps): `Output/onboarding/vo-words.json`, `vo-raw.srt`. ASR writes
"7os"/"7OS" — the delivery SRT will spell **SevenOS Gallery**, **gallery.sevenos.app**, **drive.file**. Narration text is
used verbatim; nothing is rewritten or dropped.

## 2. Reference analysis (`Output/analysis/reference/report.md`) — grammar only, no branding copied

It is a creative-tool brand film (third-party branding, not reused). What we take:
- Product UI shown as **large rounded screen cards with soft shadows on clean light grounds**, intercut with full-bleed shots.
- **Contrast of speeds**: bursts of 0.1–0.4 s cuts (one kinetic-type stutter at 14.6–15.7 s, a montage at 80–86 s) against
  long product holds (16.2 s at 47.8–64.0) where the UI acts and the camera pushes.
- **Bold black grotesk type on white**, one line at a time; notification cards that pop in; a prompt pill that types.
- Minimal white end card with one small pill; mix at −14 LUFS.

Applied to a 4-minute tutorial: brand-film pace only in the 15 s intro and the end card; each tutorial step holds one
screen 6–15 s with push-ins to the element the narration names (one hero move per shot), click ripples, and 3–4
transition types (zoom-through-button into the next screen, blur swap on one stage, whip between chapters, card carry).

## 3. Screens available vs. narration (narration times in seconds)

✅ = supplied today · 🟡 = supplied 3 Dec (earlier session) — usable only if you confirm the UI is still current · ❌ = missing

| Narration step | Time | Screen | Status |
|---|---|---|---|
| Open gallery.sevenos.app, enter email/password, Sign in | 14.9–21.1 | IMG_2518 login | ✅ |
| Land on dashboard | 21.1–24.1 | IMG_2519 dashboard | ✅ |
| Menu → Google Drive | 24.1–27.2 | IMG_2519 sidebar | ✅ |
| "Click **Connect Google Drive**" | 27.2–30.3 | Drive page *before* connecting (button) | ❌ only the connected state exists |
| Choose the Google account | 30.3–33.5 | Google account chooser | ❌ (Google's own screen) |
| drive.file permission explained | 33.9–50.0 | IMG_2520 has the real text: *Gallery asks Google for the narrowest permission available ("drive.file")…* | ✅ (callout on real text) |
| Review permission, click **Allow** | 47.6–50.6 | Google consent screen | ❌ (Google's own screen) |
| "Google Drive is connected"; photos in your own Drive | 51.1–63.5 | IMG_2520 Connected badge + subtitle | ✅ |
| Projects → New project | 63.5–66.9 | IMG_2521 | ✅ |
| Project name, client name/email/event date, Create Project | 66.9–75.2 | IMG_2522 (empty form) · 🟡 c6fcb7ef (filled form) | ✅ / 🟡 |
| Project workspace: Photos, Albums, Selections tabs | 75.5–85.0 | IMG_2523 header + tabs | ✅ |
| Photos tab, upload quality, Choose Photographs / drag-drop | 85.0–95.0 | IMG_2523 | ✅ |
| Keep the tab open; every file shows upload finished | 95.0–102.8 | upload in progress / complete | ❌ |
| Albums tab → New Album | 103.3–106.3 | 🟡 7cf260f6 (Albums tab with "+ New Album") | 🟡 |
| Album name, orientation, sheets, opening/full/closing limits, min–max, preview, Add album | 106.3–142.5 | New Album form + album preview | ❌ **36 s of narration with no screen** |
| Click **Publish** at the top | 142.5–151.4 | 🟡 7cf260f6 (Draft badge + Publish button) | 🟡 |
| Sharing tab → Create a Secure Link, Client Access, 4–8 digit PIN | 151.4–163.4 | 🟡 ba9c82b6 (secure-link form, PIN) | 🟡 |
| Click **Copy link** | 163.6–166.3 | created link row with Copy | ❌ |
| Send via WhatsApp; PIN separately; no auto-message | 166.7–176.9 | — | ❌ (proposal: plain text card, no fake chat) |
| Client enters PIN → Open gallery | 176.9–183.0 | 🟡 6dd4a8a6 PIN screen | 🟡 |
| No SevenOS account needed; open the album | 183.5–192.3 | 🟡 86b3695a client gallery landing | 🟡 |
| Select photos per spread; limits enforced; autosave | 192.3–200.6 | 🟡 fc26e5b0 / 3c534212 / 3c9f6e54 (Stage 1) | 🟡 |
| Arrange sequence; halves fixed | 201.0–210.4 | 🟡 0e27b300 (Stage 2) | 🟡 |
| Review, tick boxes, Confirm and Submit | 211.0–220.2 | 🟡 e98159fb / 93828286 (Stage 3) · 0be7caa8 (submitted) | 🟡 |
| Notification on your dashboard | 220.2–222.1 | IMG_2519 ("3 submitted selections to review") | ✅ (real text; no separate notification UI) |
| Selections tab, export file names as TXT, reopen selection | 222.7–237.8 | Selections tab | ❌ |
| Help & Support; thank you | 237.8–251.3 | IMG_2519 sidebar "Help & Support" + logo end card | ✅ (logo pending) |

## 4. Proposed timeline (1920×1080, 30 fps, ≈ 255.5 s = VO 251.6 s + 3.9 s end-card hold = 7665 frames)

| # | In–Out (s) | Chapter | Picture (source) | Motion | On-screen text |
|---|---|---|---|---|---|
| 00 | 0.0–14.9 | Intro / roadmap | Hook frame = the real dashboard card on a light ground with title; logo card lands on "SevenOS Gallery" (0.4); a 6-step roadmap lights each step as it is named (setup 5.9 · Drive 8.0 · project 9.1 · upload 9.1 · album 10.5 · share 11.5) | fast cuts (reference-style), then hold | GET STARTED WITH SEVENOS GALLERY · step chips |
| 01 | 14.9–21.1 | Sign in | IMG_2518 in a browser card; URL pill types `gallery.sevenos.app` | cursor to Email (18.0) → Password → Sign in (19.8) click ripple | 1 · SIGN IN |
| 02 | 21.1–24.1 | Dashboard | IMG_2519 | match-cut on click rebound, settle | — |
| 03 | 24.1–51.0 | Connect Google Drive | IMG_2519 sidebar → (missing connect/Google screens) → IMG_2520 callout on the drive.file text | push-in 1→1.6 on the permission paragraph; highlight band word-synced | 2 · CONNECT GOOGLE DRIVE · "drive.file: only files Gallery creates" |
| 04 | 51.0–63.5 | Connected | IMG_2520 Connected badge (email blurred) | pop on "connected" (55.1) | GOOGLE DRIVE IS CONNECTED |
| 05 | 63.5–75.5 | Create a project | IMG_2521 → New project → IMG_2522 | zoom-through the New project button; field highlights per spoken field | 3 · CREATE A PROJECT |
| 06 | 75.5–85.0 | Project workspace | IMG_2523 header + tabs | tabs underline as named (Photos 78.6, Albums 79.6, Selections 81.6) | PROJECT WORKSPACE |
| 07 | 85.0–102.8 | Upload photos | IMG_2523 Photos tab | push to Upload quality (88.1), Choose Photographs (91.4), drop zone (93.0); "keep tab open" note | 4 · UPLOAD PHOTOS · KEEP THIS TAB OPEN |
| 08 | 103.3–142.5 | Create an album | Albums tab (🟡) → **missing New Album screens** | per-setting highlights on the real form once supplied | 5 · CREATE AN ALBUM · rule card: opening + closing halves = 1 sheet · limits lock once the client starts |
| 09 | 142.5–151.4 | Publish | Publish button (🟡) | zoom to button, click | 6 · PUBLISH |
| 10 | 151.4–176.9 | Share a secure link | Sharing tab (🟡) → Copy link (❌) → send-text card | field highlights; PIN digits mask | 7 · SHARE WITH YOUR CLIENT · SEND THE PIN SEPARATELY |
| 11 | 176.9–220.2 | Your client's side | PIN → gallery → Stage 1 → Stage 2 → Stage 3 → submitted (🟡) | carry-across into a tablet frame ("client view"); one screen per spoken stage | WHAT YOUR CLIENT SEES · SELECT · ARRANGE · REVIEW & SUBMIT |
| 12 | 220.2–237.8 | Review selections | IMG_2519 notification text → Selections tab (❌) | push to "3 submitted selections to review" | 8 · REVIEW & EXPORT |
| 13 | 237.8–255.5 | Outro | Help & Support highlight → logo end card, `gallery.sevenos.app` | logo carried in; hold ≥ 3 s | YOU'RE READY · gallery.sevenos.app |

Subtitles: designed burned-in captions (Inter 700, 2 lines max, ≤ 42 chars/line, lower band 80–120 px from bottom, never
over the UI being explained) **plus** a clean `.srt` for YouTube, both from the word timings (≤ 20 cps, 0.8–6 s cues).

## 5. Gaps and decisions needed from the owner

1. **Missing product screens** (❌ above): Drive page before connecting; Google account chooser + consent ("Allow");
   upload in progress/finished; **New Album form + album preview + Add album (the biggest gap, 106–142 s)**; created
   secure link with Copy link; Selections tab with TXT export and reopen. Best: a ≤ 5-min screen recording of the whole
   flow on a demo account, or screenshots of each. Without them those narration spans get a clearly labelled text card
   — never a rebuilt UI.
2. **3 Dec screenshots (🟡)**: confirm they still match the current app (Publish, Sharing, client stages).
3. **Logo**: no separate logo file arrived. The app sidebar shows a purple aperture icon + "SevenOS / GALLERY" wordmark;
   `Assets/logos/sevenos-gallery-logo.jpg` is the blue "7" mark. Which is official for this video? Please send the file.
4. **Palette**: the app UI is now cream + purple; the SevenOS video palette is navy/cyan. Proposal: light neutral ground
   (like the login page) + navy ink, the product's own purple for highlights so overlays match the UI.
5. **Privacy**: screenshots show real emails (jjj.jenifa@…, riaajosephvj@…), client names (Nira, Riaa, Ahmed Wedding)
   and client photos. Default: blur emails and names; confirm the photos may appear, or supply a demo account.
6. **Music**: no licensed track supplied. Options: your licensed track · HeyGen free music catalog (needs your free
   sign-in) · original owned synth bed (as in earlier reels) · narration only.

## 6. Skills and tools (read in full; used as listed when building)

| Need | Skill / tool |
|---|---|
| Pipeline, gates, delivery | production-workflow-orchestrator (19 steps, `docs/PIPELINE.md`, `docs/STANDARDS.md`) |
| Reference | reference-video-analyzer → `Scripts/analyze_reference.py` (run) |
| Concept, storyboard | creative-director, storyboard-designer, `/hyperframes` story/spec/explainer refs |
| Product demo craft | saas-product-demo-creator (device/browser card, push-ins, cursor, blur client data) |
| Build | `/hyperframes` + motion-graphics-designer; registry blocks `cursor-zoom-follow`, `oversized-cursor`, `browser-device-stage`, `zoom-through-transition` |
| Brand | brand-identity-manager (logo rules: no redraw/recolour) |
| Captions | subtitle-caption-specialist → `Scripts/transcribe.py` (run), SRT + burned captions, `qa.py --subs` |
| Sound | sound-designer, audio-mastering-engineer → mix under VO, `export.py` −14 LUFS / TP ≤ −1.5 |
| Render, export, QA | video-rendering-engineer, social-media-export-specialist (`--preset landscape`), video-qa-inspector (`qa.py`, contact sheet) |

Not available: no long-form YouTube packaging skill (youtube-shorts-creator is Shorts-only) → `export.py --preset
landscape` + `qa.py`; no thumbnail skill → 1280×720 JPG built as a HyperFrames still from real UI + logo, checked at
phone size. No screen recording of the logged-in app is possible from here (no demo credentials; real credentials are never typed).
