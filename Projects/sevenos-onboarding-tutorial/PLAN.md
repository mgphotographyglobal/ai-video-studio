# SevenOS Gallery — Getting Started tutorial (YouTube, 1920×1080) — production plan

Status (rev 2, 9 Dec): **waiting for the remaining current screens and the official logo. No build or render
until every narration span is mapped to a real, current screen (owner decision 10).** Nothing published.

## 0. Owner decisions (9 Dec, binding)

1. Never fabricate product screens; the owner supplies real screenshots/recordings for missing workflows.
2. Recheck 3 Dec screenshots against the current interface before use (done, §3: outdated).
3. Official logo supplied separately by the owner; never pick or recreate one.
4. Look = the Gallery UI's own cream + purple identity, navy text, purple highlights.
5. Blur every real email address and client name; no identifiable client information.
6. Narration is the primary audio; music, if any, very subtle.
7. Burned-in subtitles **and** a separate SRT.
8. ElevenLabs voiceover used exactly as supplied (no regeneration, edits or omissions).
9. Sequence: Project Workspace → Upload Photos → Create an Album.
10. Final render only after the missing screens are supplied and mapped.

## 1. Assets

| Asset | File (git-ignored copy) | Facts measured |
|---|---|---|
| Master narration (ElevenLabs) | `Input/onboarding/vo.mp3` | 251.6 s, mono 44.1 kHz, −20.2 LUFS, peak −1.7 dBFS; 622 words ≈ 2.5 w/s; last word ends 251.26 s |
| Reference video | `Input/onboarding/reference.mp4` | 90.0 s, 1280×720 25 fps; 68 shots, 44.7 cuts/min, median shot 0.66 s, max 16.2 s; −14.1 LUFS |
| Current screenshots (9 Dec) | `Input/onboarding/src/IMG_2518–2526.png` | 2048×2732 iPad portrait |
| 3 Dec screenshots | `Input/onboarding/dec03/` | **outdated — not used** (§3) |
| Official logo | — | pending from owner |

Transcript: `Output/onboarding/vo-words.json` / `vo-raw.srt` (faster-whisper medium, word timestamps). The delivery SRT
corrects ASR spellings only ("7os" → SevenOS Gallery, gallery.sevenos.app, drive.file); the spoken words are untouched.

## 2. Reference grammar (no branding copied)

Large rounded screen cards with soft shadows on a clean light ground; one bold line of type at a time; fast bursts
(0.1–0.4 s) only at the open and the close, long product holds (up to 16 s) where the UI acts and the camera pushes.
For this tutorial: fast pace only in the 15 s intro and the end card; each step holds one real screen 3–15 s with a
push-in to the element the narration names, a subtle cursor and click ripple, 3–4 transition types (zoom through the
clicked button, blur swap on one stage, carry-across into the client tablet, whip between chapters).

## 3. 3 Dec screenshot recheck (9 Dec)

Compared side by side with today's screens (`IMG_2522`, `IMG_2524`):

| 3 Dec file | Differs from the current UI | Verdict |
|---|---|---|
| 7cf260f6 Albums tab | 5 project tabs (no **Digital Flipbook** tab); no mobile-number banner | outdated |
| ba9c82b6 Sharing tab | 5 project tabs (no Digital Flipbook tab) | outdated |
| c6fcb7ef New project (filled) | missing the line *"For a Digital Flipbook-only project, turn off Album selection…"* | outdated |
| 6dd4a8a6, 86b3695a, fc26e5b0, 3c534212, 3c9f6e54, 0e27b300, e98159fb, 93828286, 0be7caa8 (client side) | no current client-side screen exists to compare against | **unverifiable → not used** |

Result: none of the 3 Dec screenshots is used. Every 🟡 item of rev 1 is now a request for a current capture.

## 4. Narration → screen map (times in s, from word timestamps)

| Narration | Time | Current screen | Status |
|---|---|---|---|
| Intro: welcome + roadmap | 0.0–14.9 | IMG_2519 dashboard plate + official logo | ✅ screen · ⏳ logo |
| Open gallery.sevenos.app, email, password, Sign in | 14.9–21.1 | IMG_2518 | ✅ |
| Land on dashboard | 21.1–24.1 | IMG_2519 | ✅ |
| Menu → Google Drive | 24.1–27.2 | IMG_2519 sidebar | ✅ |
| Click **Connect Google Drive** | 27.2–30.3 | Drive page before connecting | ❌ |
| Choose the Google account | 30.3–33.5 | Google account chooser | ❌ |
| drive.file permission explained | 33.9–47.6 | IMG_2520 (real text: *narrowest permission available ("drive.file")…*) | ✅ |
| Review the permission, click **Allow** | 47.6–50.6 | Google consent screen | ❌ |
| "Google Drive is connected"; your own Drive | 51.1–63.5 | IMG_2520 | ✅ |
| Projects → New project | 63.5–66.9 | IMG_2521 | ✅ |
| Name, client, email, event date, Create Project | 66.9–75.2 | IMG_2522 (empty form; filled fields not shown) | ✅ |
| Project workspace: Photos, Albums, Selections | 75.5–85.0 | IMG_2523 | ✅ |
| Photos tab, upload quality, Choose Photographs / drag-drop | 85.0–95.0 | IMG_2523 | ✅ |
| Keep tab open; every file shows upload finished | 95.0–102.8 | upload in progress / finished | ❌ |
| Albums tab → New Album | 103.3–106.3 | **IMG_2524** | ✅ new |
| Name, orientation, sheets, opening/full/closing limits, min–max, one-sheet rule, preview, Add album | 106.3–141.3 | **IMG_2525 / IMG_2526** | ✅ new |
| Limits lock once the client starts | 127.9–133.2 | **IMG_2526 / IMG_2524** real text: *A client selection exists: sheets and limits are locked…* | ✅ new |
| Click **Publish** at the top | 141.3–151.4 | project in Draft with Publish button (IMG_2524 is already Published) | ❌ |
| Sharing tab, Create a Secure Link, Client Access, 4–8 digit PIN | 151.4–163.4 | current Sharing tab | ❌ |
| Create secure link, **Copy link** | 163.4–166.3 | created link row with Copy | ❌ |
| Send via WhatsApp; PIN separately; no auto-message | 166.7–176.9 | — | text card (no fake chat UI) |
| Client enters PIN → Open gallery | 176.9–183.0 | current client PIN screen | ❌ |
| No account needed; open the album | 183.5–192.3 | current client gallery landing | ❌ |
| Select photos per spread; limits; autosave | 192.3–200.6 | current client Stage 1 | ❌ |
| Arrange sequence; halves fixed | 201.0–210.4 | current client Stage 2 | ❌ |
| Review, tick boxes, Confirm and Submit; submitted | 211.0–220.2 | current client Stage 3 + submitted | ❌ |
| Notification on your dashboard | 220.2–222.1 | IMG_2519 "3 submitted selections to review" (if that is the notification) | ✅ / confirm |
| Selections tab, export TXT, reopen selection | 222.7–237.8 | current Selections tab | ❌ |
| Help & Support; thank you | 237.8–251.3 | IMG_2519 sidebar + official logo end card | ✅ screen · ⏳ logo |

Coverage: ≈ 148 s of 251.6 s mapped to current screens (59 %); the open spans are 27–33.5, 47.6–50.6, 95–102.8 and
141.3–237.8 s (the publish → share → client → review stretch).

Label note: the form says **First half spread / Full spread / Last half spread**, the preview says **Opening / Closing
Half Spread**, the narration says opening/closing. The video shows the real labels; highlights follow the spoken order.

## 5. Revised timeline (1920×1080, 30 fps, ≈ 255.5 s = VO 251.6 s + 3.9 s end hold = 7665 frames)

Look: Gallery cream ground (sampled from the UI, ≈ #F8F5F0) with soft-shadowed rounded screen cards, navy text, the
UI's purple (≈ #5B3FB0, sampled at build) for highlights, cursor ring and step chips; UI type face for chapter titles
matched at build. Screens cropped (browser chrome off), scaled uniformly, never stretched; emails and client names
blurred with a Gaussian mask on the plate (also in thumbnail/contact sheet).

| # | In–Out (s) | Chapter | Picture | Hero move / highlight cues | On-screen text |
|---|---|---|---|---|---|
| 00 | 0.0–14.9 | Intro + roadmap | dashboard card on cream; logo card on "SevenOS Gallery" (0.4); roadmap of steps lit as named | fast reference-style cuts, then hold | GET STARTED WITH SEVENOS GALLERY |
| 01 | 14.9–21.1 | Sign in | IMG_2518; URL pill types gallery.sevenos.app | cursor Email 18.0 → Password 18.6 → Sign in click 19.8 | 1 · SIGN IN |
| 02 | 21.1–24.1 | Dashboard | IMG_2519 | match cut on the click, settle | — |
| 03 | 24.1–51.0 | Connect Google Drive | IMG_2519 sidebar → ❌ (27.2–33.5, 47.6–50.6) → IMG_2520 permission text | push-in on the drive.file paragraph, highlight band word-synced | 2 · CONNECT GOOGLE DRIVE |
| 04 | 51.0–63.5 | Connected | IMG_2520 | badge pop on "connected" 55.1 | GOOGLE DRIVE IS CONNECTED |
| 05 | 63.5–75.5 | Create a project | IMG_2521 → IMG_2522 | zoom through New project 66.0; field highlights 67.5 name, 70.0 client name, 71.2 email, 71.8 event date; click Create project 74.8 | 3 · CREATE A PROJECT |
| 06 | 75.5–85.0 | Project workspace | IMG_2523 | tab underline Photos 78.6, Albums 79.6, Selections 81.6 | PROJECT WORKSPACE |
| 07 | 85.0–102.8 | Upload photos | IMG_2523 Photos tab → ❌ (95.0–102.8) | Upload quality 88.1, Choose Photographs 91.4, drop zone 93.0 | 4 · UPLOAD PHOTOS · KEEP THIS TAB OPEN |
| 08a | 103.3–106.3 | Create an album | IMG_2524 | Albums tab 104.6; cursor to + New Album, click 105.9 → zoom through into the form | 5 · CREATE AN ALBUM |
| 08b | 106.3–112.5 | Name + orientation | IMG_2525 top | Album name field 107.5; Orientation selector 109.3 (held while "portrait, landscape or square" is spoken) | — |
| 08c | 112.5–114.3 | Sheets | IMG_2525 | Total number of sheets 112.9 | — |
| 08d | 114.3–120.1 | Photo limits | IMG_2525 limit groups | camera travels First half spread 116.4 → Full spread 117.9 → Last half spread 118.8 | — |
| 08e | 120.1–123.9 | Min / max | IMG_2525 | Minimum columns 120.5, Maximum columns 121.2 | CHECK MIN AND MAX |
| 08f | 123.9–127.9 | One-sheet rule | IMG_2525 info line | push to *The opening half and closing half together count as one sheet.* 124.0 | — |
| 08g | 127.9–133.4 | Limits lock | IMG_2526 album card (thumbnail blurred) | "Selection Locked" chip 128.5; locked-text highlight 130.5 | LOCKED ONCE THE CLIENT STARTS |
| 08h | 133.4–138.3 | Structure preview | IMG_2525 Automatic Structure Preview | push in 134.4; Opening → Full → Closing cards 135.9–137.6 | — |
| 08i | 138.3–141.3 | Add album | IMG_2525/2526 | click Add album 140.1 | — |
| 09 | 141.3–151.4 | Publish | ❌ | — | 6 · PUBLISH |
| 10 | 151.4–176.9 | Share a secure link | ❌ + send-the-PIN text card | — | 7 · SHARE WITH YOUR CLIENT · SEND THE PIN SEPARATELY |
| 11 | 176.9–220.2 | Your client's side | ❌ (client screens in a tablet frame, labelled "Client view") | — | WHAT YOUR CLIENT SEES |
| 12 | 220.2–237.8 | Review selections | IMG_2519 notification text → ❌ Selections tab | push to "3 submitted selections to review" | 8 · REVIEW & EXPORT |
| 13 | 237.8–255.5 | Outro | Help & Support highlight → official logo end card, gallery.sevenos.app | logo carried in, hold ≥ 3 s | YOU'RE READY |

Subtitles: burned-in (2 lines max, ≤ 42 chars/line, ≤ 20 cps, lower band 80–120 px from the bottom; screens are framed
above that band so captions never cover the UI being explained) plus `sevenos-gallery-getting-started.srt`.
Audio: narration unaltered at 0 s; optional very subtle bed ≥ 20 dB under the voice, ducked; click SFX only on visible
clicks; master −14 LUFS, TP ≤ −1.5 dBTP.

## 6. Still needed from the owner (current interface only)

1. Google Drive page **before** connecting (Connect Google Drive button).
2. Google account chooser and the consent screen with **Allow** (owner's own capture).
3. Photos tab **during upload** and **after upload finished**.
4. A project in **Draft** showing the **Publish** button.
5. **Sharing tab**: create-link form with Client Access + PIN, then the created link row with **Copy link**.
6. **Client side**: PIN screen (Open gallery), gallery landing, Stage 1 selection, Stage 2 arrange, Stage 3 review &
   confirm, submitted screen.
7. **Selections tab**: client choices, export TXT, reopen selection.
8. Dashboard notification after submission, if it differs from "3 submitted selections to review".
9. Official SevenOS Gallery logo file.

Optional, improves the album chapter: the Orientation selector opened, and the New Album form filled in (preview showing
real totals) — today's preview shows "–" values. Privacy: the client-side screens are mostly client photos; a demo
project with non-client sample photos avoids blurring whole screens (confirm whether the newborn photos may appear).

## 7. Skills and tools

| Need | Skill / tool |
|---|---|
| Pipeline, gates, delivery | production-workflow-orchestrator (`docs/PIPELINE.md`, `docs/STANDARDS.md`) |
| Reference | reference-video-analyzer → `Scripts/analyze_reference.py` (run) |
| Concept, storyboard | creative-director, storyboard-designer, `/hyperframes` story/spec/explainer refs |
| Product demo craft | saas-product-demo-creator (screen cards, push-ins, cursor, blur client data) |
| Build | `/hyperframes` + motion-graphics-designer; registry: `cursor-zoom-follow`, `oversized-cursor`, `browser-device-stage`, `zoom-through-transition` |
| Brand | brand-identity-manager (logo as supplied, never redrawn) |
| Captions | subtitle-caption-specialist → `Scripts/transcribe.py` (run), SRT + burned captions, `qa.py --subs` |
| Sound | sound-designer, audio-mastering-engineer → `export.py` −14 LUFS / TP ≤ −1.5 |
| Render, export, QA | video-rendering-engineer, social-media-export-specialist (`--preset landscape`), video-qa-inspector |

Not available: a long-form YouTube packaging skill (youtube-shorts-creator is Shorts-only) → `export.py --preset
landscape` + `qa.py`; a thumbnail skill → 1280×720 JPG built as a HyperFrames still from real UI + the official logo.
