# SevenOS Gallery — Getting Started tutorial (YouTube, 1920×1080) — production plan

Status (rev 12, 9 Dec): **built and rendered.** Owner approved the timeline with the shorter intro (decision 15):
final length **166.6 s (4998 frames)**, VO `build/vo-final.wav` = `vo-publish-only-introcut.wav` (162.66 s); every
§5 time after 11.1 s is 1.58 s earlier than written there. Build, audio and QA record: §8. Nothing published or changed
in the app.
History: rev 10 logo confirmed (`assets/images/logo-gallery.jpg`); rev 9 rec06 Publish; rev 8 client-side cut
(decision 13, now superseded by 14); rev 7 rec04–05 upload; rev 6 rec03 create project; rev 5 rec01–02; rev 4 Option A.

## 0. Owner decisions (9 Dec, binding)

1. Never fabricate product screens; the owner supplies real screenshots/recordings for missing workflows.
2. Recheck 3 Dec screenshots against the current interface before use (done, §3: outdated).
3. Official logo supplied by the owner; never pick or recreate one. **(9 Dec) Owner: use the logo already supplied** = `Assets/logos/sevenos-gallery-logo.jpg` (1280×640, same file as the flipbook reel's `logo-gallery.jpg`), copied to `assets/images/logo-gallery.jpg`.
4. Look = the Gallery UI's own cream + purple identity, navy text, purple highlights.
5. Blur every real email address and client name; no identifiable client information.
6. Narration is the primary audio; music, if any, very subtle.
7. Burned-in subtitles **and** a separate SRT.
8. ElevenLabs voiceover used exactly as supplied (no regeneration, edits or omissions).
9. Sequence: Project Workspace → Upload Photos → Create an Album.
10. Final render only after the missing screens are supplied and mapped.
11. (9 Dec) Option A: owner screen recording of a dedicated demo project with non-client sample photos.
12. (9 Dec) Approved **for the dedicated demo project only, never real customer projects**: show uploading sample
    photos, publishing, creating a secure client link, a test client selection, submitting, reopening, exporting
    selected file names. All existing captured assets are kept.
13. (9 Dec) **No client-side screens. Cut the client-side narration** (owner: "No need client side. Only studio side.
    If voiceover is for client side, cut it as per required"). This amends decision 8 for this span only: the VO is
    still the untouched ElevenLabs file, not regenerated or re-voiced; one segment is removed.
    - Removed: **177.98–218.55 s** (40.58 s), from *"When your client opens the link…"* to *"…clicks Confirm and Submit
      selection."* Cut points are in measured silences (speech ends 177.70, resumes 218.80), joined with a 10 ms
      crossfade; ≈ 0.5 s natural pause kept.
    - Kept: *"SevenOS Gallery does not automatically message your client."* → *"Once submitted, you will see a
      notification on your dashboard."* Verified by re-transcribing the join (faster-whisper): no clipped words.
    - Preview: `Output/onboarding/preview/vo-cut-join-170-184.m4a`; full cut VO `vo-cut-full.wav` (210.98 s).
    - Times below the cut shift by **−40.58 s** (old → new: 218.80 → 178.22, 237.8 → 197.2, 251.3 → 210.7).
    - *Superseded by 14.*
14. (9 Dec) **The video runs until Publish only** (owner: "This video is until publish only, so plan accordingly").
    Sharing, client link, PIN, client side, notification, Selections/export/reopen are out of scope. VO edit (the
    ElevenLabs file itself is untouched; segments removed only, nothing re-voiced):
    - Kept **0.00–150.30 s** (intro → *"…before you can create a working client link."*; speech ends 150.15).
    - Removed **150.30–238.17 s** (87.87 s: *"To share the project open the Sharing tab…"* → *"…reopen the selection
      from this page."*). Cut points in measured silence (−91 dB at 150.20–150.35; −86 dB at 238.10–238.20).
    - Inserted **0.55 s** of digital silence at the join, so the pause before the outro is ≈ 0.8 s (a section break,
      not a jump). 10 ms fades at both edges.
    - Kept **238.17–251.61 s**: *"That's it! You're ready to use SevenOS Gallery to manage your studio projects and
      collect client photo selections. For help, visit the Help & Support section. Thank you for choosing SevenOS
      Gallery."*
    - Result `Output/onboarding/preview/vo-publish-only.wav` = **164.24 s**. Outro times shift by **−87.32 s**.
      Join verified by re-transcription (faster-whisper): no clipped or doubled words.
    - Intro still says *"…building an album and sharing it with your client"* (11.11–12.98). Kept by default (the
      publish narration itself ends on "a working client link"). Alternative ready for the owner to choose:
      `vo-publish-only-introcut.wav` (162.66 s) drops *"and sharing it with your client"* with a 0.4 s pause after
      "album"; it would shift every later time by −1.58 s. Previews: `preview-intro-as-is.m4a`,
      `preview-intro-without-sharing.m4a`, `preview-ending-from-143s.m4a`.

## 1. Assets

| Asset | File (git-ignored copy) | Facts measured |
|---|---|---|
| Master narration (ElevenLabs) | `Input/onboarding/vo.mp3` | 251.6 s, mono 44.1 kHz, −20.2 LUFS, peak −1.7 dBFS; 622 words ≈ 2.5 w/s; last word ends 251.26 s |
| Reference video | `Input/onboarding/reference.mp4` | 90.0 s, 1280×720 25 fps; 68 shots, 44.7 cuts/min, median shot 0.66 s, max 16.2 s; −14.1 LUFS |
| Current screenshots (9 Dec) | `Input/onboarding/src/IMG_2518–2526.png` | 2048×2732 iPad portrait |
| 3 Dec screenshots | `Input/onboarding/dec03/` | **outdated — not used** (§3) |
| Official logo | `assets/images/logo-gallery.jpg` (1280×640 JPG on white) | ✅ owner-confirmed 9 Dec; shown as supplied on a white rounded card (as in the flipbook reel), uniform scale only, never recoloured, cropped into or redrawn |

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

## 3b. Live capture attempt (9 Dec, 16:57 UTC)

Tool inventory in this session:

| Tool | Available | Result |
|---|---|---|
| Playwright + headless Chromium (container) | yes | reaches gallery.sevenos.app; **no signed-in session** → redirected to `/login` |
| Computer Use / built-in browser / Claude in Chrome | no (not in this session's tools) | — |
| Remote Control to the owner's computer | no computer attached (`list_computer_folders` empty) | — |
| Owner's signed-in iPad Safari | not reachable from the cloud | — |

What was done (read-only, no form submitted, no POST requests made):
- `gallery.sevenos.app/login` captured at 1920×1080 @2x → `assets/screens/01-sign-in/live-login-1920x1080@2x.png`.
  Identical to IMG_2518 (verifies the login page is current).
- `sevenos.app/demo` (public "Aanya & Rohan" interactive demo) inspected: it is a **separate marketing re-implementation**
  (white/navy/blue site design, Inter headlines, "50 sheets · Max 4 photos per sheet"), not the cream/purple production
  Gallery UI → **not used** (decision 1: actual application screens only).
- Not done, by rule: no sign-in (no credentials; authentication is never bypassed), no sign-up (creates a production
  account, possibly a subscription), no Google consent, no upload, publish, share or submission.

## 4. Narration → screen map (times in s, from word timestamps)

| Narration | Time | Current screen | Status |
|---|---|---|---|
| Intro: welcome + roadmap | 0.0–14.9 | IMG_2519 dashboard plate + official logo | ✅ |
| Open gallery.sevenos.app, email, password, Sign in | 14.9–21.1 | `01-sign-in/rec01@05.0-signin-filled.png`, `rec01@07.0-signing-in.png` (clip rec01 4.0–12.0 s; email blurred; password-manager sheet 0.8–3.9 s **excluded**) + IMG_2518 | ✅ rec |
| Land on dashboard | 21.1–24.1 | `02-dashboard/IMG_2519-dashboard.png` | ✅ |
| Menu → Google Drive → Click **Connect Google Drive** | 24.1–30.3 | `03-google-drive/rec02@01.0-dashboard-drive-not-connected.png`, `rec02@04.6-drive-page-connect-button.png` (Not connected + Connect Google Drive; clip rec02 0–8.5 s) | ✅ rec |
| Choose the Google account | 30.3–33.5 | `03-google-drive/rec02@10.5-google-choose-account.png` (clip rec02 8.6–13.0 s; **all account emails blurred**) | ✅ rec |
| drive.file permission explained | 33.9–47.6 | `03-google-drive/IMG_2520-drive-connected.png` (real text: *narrowest permission available ("drive.file")…*) | ✅ |
| Review the permission, click **Allow** | 47.6–50.6 | `03-google-drive/rec02@15.5-google-consent.png` (real drive-files scope text; button reads **Continue**, see §6c; email blurred) | ✅ rec |
| "Google Drive is connected"; your own Drive | 51.1–63.5 | `03-google-drive/rec02@26.0-drive-is-connected.png` (real banner "Google Drive is connected."; email blurred) + IMG_2520 | ✅ rec |
| Projects → New project | 63.5–66.9 | `05-create-project/rec03@00.5.png`, `rec03@01.5.png` (clip rec03 0–2 s; **project-list names/clients blurred**) + IMG_2521 | ✅ rec |
| Name, client, email, event date, Create Project | 66.9–75.2 | `05-create-project/rec03@04.5.png` (name typed), `rec03@09.5.png` (client name), `rec03@12.0.png` (date picker), `rec03@15.2.png` (filled form), `rec03@16.2.png` (Create project pressed) — clip rec03 2–16.5 s; email field left empty in the recording | ✅ rec |
| Project workspace: Photos, Albums, Selections | 75.5–85.0 | `06-workspace/IMG_2523-workspace-photos-tab.png` | ✅ |
| Photos tab, upload quality, Choose Photographs / drag-drop | 85.0–95.0 | IMG_2523 | ✅ |
| Keep tab open; every file shows upload finished | 95.0–102.8 | `07-upload/rec04@1.0.png`, `rec04@8.0.png` (0 of 2, Uploading original), `rec05@12.0.png`, `rec05@22.5.png` (2 of 2, both Ready); clips rec04 1–27 s, rec05 15–22 s; **sidebar account email blurred** | ✅ rec |
| Albums tab → New Album | 103.3–106.3 | `08-album/IMG_2524-albums-tab-new-album.png` | ✅ |
| Name, orientation, sheets, opening/full/closing limits, min–max, one-sheet rule, preview, Add album | 106.3–141.3 | `08-album/IMG_2525-new-album-form.png`, `IMG_2526-new-album-form-scrolled.png` | ✅ |
| Limits lock once the client starts | 127.9–133.2 | **IMG_2526 / IMG_2524** real text: *A client selection exists: sheets and limits are locked…* | ✅ new |
| Click **Publish** at the top | 141.3–151.4 | `09-publish/rec06@0.5.png` (Vino, Draft, **Publish** enabled, Albums tab with the Wedding album), `rec06@1.6.png` (pressed), `rec06@6.0.png` (publishing spinner), `rec06@14.5.png` (**Published**); clip rec06 0–17 s; sidebar email blurred | ✅ rec |
| ~~Sharing → client → selections~~ | ~~150.30–238.17~~ | **removed from the VO (decision 14)** | — |
| *Times below are on the publish-only VO (new = old − 87.32)* | | | |
| That's it; manage projects, collect selections | 150.85–157.5 | official logo card on cream (no product claim beyond the spoken words) | ✅ |
| Help & Support; thank you | 157.5–163.9 | rec06 sidebar **Help & Support** highlighted (email blurred) → logo end card | ✅ |

Coverage (rev 11, publish-only VO 164.24 s): **100 %** of retained narration mapped to authentic current screens
(recordings rec01–06 + IMG_2518–2526) or the logo. Nothing missing.

Label note: the form says **First half spread / Full spread / Last half spread**, the preview says **Opening / Closing
Half Spread**, the narration says opening/closing. The video shows the real labels; highlights follow the spoken order.

## 5. Revised timeline (1920×1080, 30 fps, **168.17 s** = publish-only VO 164.24 s + 3.93 s end hold = **5045 frames**; rev 11)

Look: Gallery cream ground (sampled from the UI, ≈ #F8F5F0) with soft-shadowed rounded screen cards, navy text, the
UI's purple (≈ #5B3FB0, sampled at build) for highlights, cursor ring and step chips; UI type face for chapter titles
matched at build. Screens cropped (browser chrome off), scaled uniformly, never stretched; emails and client names
blurred with a Gaussian mask on the plate (also in thumbnail/contact sheet).

| # | In–Out (s) | Chapter | Picture | Hero move / highlight cues | On-screen text |
|---|---|---|---|---|---|
| 00 | 0.0–14.9 | Intro + roadmap | dashboard card on cream; logo card on "SevenOS Gallery" (0.4); roadmap chips lit as named: Studio 6.0 · Google Drive 7.3 · Project 8.5 · Upload 9.5 · Album 10.8 · **Publish** on "sharing it with your client" 11.5 (the video's last step; no Share chip, decision 14) | fast reference-style cuts, then hold | GET STARTED WITH SEVENOS GALLERY |
| 01a | 14.9–17.2 | Sign in | `live-login-1920x1080@2x.png` / IMG_2518 (empty form) | URL pill types gallery.sevenos.app 14.9–16.4 | 1 · SIGN IN |
| 01b | 17.2–21.1 | Sign in | rec01 4.0 still (email blurred) → rec01 4.5–6.6 real time | Email highlight 18.0, Password 18.6; tap Sign in lands 20.06; "Signing in…" to 21.1 (rec01 6.6–12.0 loading cut) | — |
| 02 | 21.1–24.1 | Dashboard | rec01 12.8 / rec02 1.0 (Google Drive card "Not connected") | settle; push to the Google Drive card on "connect your Google drive" 23.56 | — |
| 03a | 24.1–27.1 | Google Drive menu | rec02 1.0–4.6 | sidebar Google Drive highlight 26.0, tap 26.34 → Drive page | 2 · CONNECT GOOGLE DRIVE |
| 03b | 27.1–29.3 | Connect | rec02 4.6–8.5 (Connection: Not connected) | Connect Google Drive highlight 27.94, tap 28.36 | — |
| 03c | 29.3–33.9 | Choose account | rec02 9.0–12.8 Google "Choose an account" (**all emails blurred**) | account row highlight 30.34, tap 33.16 | — |
| 03d | 33.9–47.6 | Approve access | rec02 15.5 Google consent (email blurred) | appears on "approve access" 35.4; scope line *"See, edit, create, and delete only the specific Google Drive files you use with this app"* highlighted 36.7–47.6 (matches drive.file narration) | DRIVE.FILE · ONLY FILES GALLERY CREATES |
| 03e | 47.6–51.0 | Continue | rec02 15.5–16.6 | push to the buttons 48.5; **Continue** highlighted, tap 50.16 (Google's button text; narration says "allow", §6c); loading 17–24 s cut | — |
| 04 | 51.0–63.5 | Connected | rec02 25.0–27.5 (+ IMG_2520 for the push) | "Google Drive is connected." banner pops 55.2; push to *Your photos are stored in your own Google Drive…* 57.1–61.8 | GOOGLE DRIVE IS CONNECTED |
| 05a | 63.5–66.4 | Projects list | rec03 0–1.2 (list rows **blurred**: real project and client names) | New project highlight 65.6, tap on "new project" 65.82–66.1 | 3 · CREATE A PROJECT |
| 05b | 66.4–69.7 | Project name | rec03 2.0–4.8 (keyboard cropped below the form; ≈1.2× speed) | Project name field highlight on "project name" 67.64; typing "Vino" | — |
| 05c | 69.7–72.4 | Client name, email, event date | rec03 5.0–10.0 → 11.0–12.5 (client name typing sped ≈2×; date picker) | client name 69.88, email field ring 70.62 (left empty), event date 71.70 | — |
| 05d | 72.4–75.5 | Create project | rec03 13.5–16.5 (filled form, Album selection ticked) | push to the button; **Create project** tap on "Create" 74.16; recording ends on the pressed state, cut on 75.47 to the workspace (06) | — |
| 06 | 75.5–85.0 | Project workspace | IMG_2523 | tab underline Photos 78.6, Albums 79.6, Selections 81.6 | PROJECT WORKSPACE |
| 07a | 85.0–95.0 | Upload photos | IMG_2523 Photos tab → rec04 1.0 still (Upload Photographs panel, top) | Photos tab 87.66; Upload quality / **Balanced (default)** ring 89.4–90.9; **Choose Photographs** highlight + tap 92.06; drop zone outline 93.6–94.6 (no file picker shown) | 4 · UPLOAD PHOTOS |
| 07b | 95.0–99.6 | Uploading | rec04 1–27 s → rec05 0–17 s, time-compressed ≈9× (progress bars only, no UI change; dissolve at the join) | push to the Uploads card; "Uploading 2 at a time…" visible on "keep the browser tab open" 95.3 | KEEP THIS TAB OPEN |
| 07c | 99.6–102.8 | Finished | rec05 17.0–22.0 real time (1 of 2 → **2 of 2**, both rows **Ready** at 20.8) | Completed 2 of 2 ring 100.1; both **Ready** labels highlighted on "finished" 102.4 | — |
| 08a | 103.3–106.3 | Create an album | IMG_2524 | Albums tab 104.6; cursor to + New Album, click 105.9 → zoom through into the form | 5 · CREATE AN ALBUM |
| 08b | 106.3–112.5 | Name + orientation | IMG_2525 top | Album name field 107.5; Orientation selector 109.3 (held while "portrait, landscape or square" is spoken) | — |
| 08c | 112.5–114.3 | Sheets | IMG_2525 | Total number of sheets 112.9 | — |
| 08d | 114.3–120.1 | Photo limits | IMG_2525 limit groups | camera travels First half spread 116.4 → Full spread 117.9 → Last half spread 118.8 | — |
| 08e | 120.1–123.9 | Min / max | IMG_2525 | Minimum columns 120.5, Maximum columns 121.2 | CHECK MIN AND MAX |
| 08f | 123.9–127.9 | One-sheet rule | IMG_2525 info line | push to *The opening half and closing half together count as one sheet.* 124.0 | — |
| 08g | 127.9–133.4 | Limits lock | IMG_2526 album card (thumbnail blurred) | "Selection Locked" chip 128.5; locked-text highlight 130.5 | LOCKED ONCE THE CLIENT STARTS |
| 08h | 133.4–138.3 | Structure preview | IMG_2525 Automatic Structure Preview | push in 134.4; Opening → Full → Closing cards 135.9–137.6 | — |
| 08i | 138.3–141.3 | Add album | IMG_2525/2526 | click Add album 140.1 | — |
| 09a | 141.3–144.0 | Ready to publish | rec06 0.0–1.4 (Vino · Draft · Publish enabled; Albums tab shows the new Wedding album → continuity from row 08) | settle on the album card; push to the header on "publish" 143.0 | 6 · PUBLISH |
| 09b | 144.0–146.3 | Click Publish | rec06 1.4–13.3, spinner time-compressed ≈ 5× (no UI change) | **Publish** highlight 143.8, tap on "Publish" 144.02; spinner | — |
| 09c | 146.3–150.6 | Published | rec06 13.3–17.3 real time, then hold | **Published** badge pops on "Publishing" 146.3; held through "…a working client link" 149.7 | PUBLISH BEFORE SHARING |
| 13a | 150.6–157.5 | You're ready | soft push out of the Published header to cream; official logo card lands on "That's it!" 150.96 | logo scale-in only (no recolour/redraw); headline on "ready" 151.8 | YOU'RE READY |
| 13b | 157.5–161.9 | Help & Support | rec06 sidebar (email blurred) | **Help & Support** highlight on "Help" 160.0 | HELP & SUPPORT |
| 13c | 161.9–168.17 | End card | official logo card + gallery.sevenos.app | logo held from "Thank you" 161.9 through "SevenOS Gallery" 163.5; VO ends 163.94; hold 4.2 s | gallery.sevenos.app |

Subtitles: burned-in (2 lines max, ≤ 42 chars/line, ≤ 20 cps, lower band 80–120 px from the bottom; screens are framed
above that band so captions never cover the UI being explained) plus `sevenos-gallery-getting-started.srt`.
Audio: narration unaltered at 0 s; optional very subtle bed ≥ 20 dB under the voice, ducked; click SFX only on visible
clicks; master −14 LUFS, TP ≤ −1.5 dBTP.

## 6. Missing screens, and what each needs

Raw screens live in `assets/screens/<chapter>/` (git-ignored: they contain real emails/names; blurred plates are made
at build). Every item below is in the **current** production UI only.

| # | Screen | Narration (s) | Needs | Owner approval needed for |
|---|---|---|---|---|
| 1 | Google Drive page before connecting | ✅ **received** in rec02 (see §6b) | | | |
| 2 | Google account chooser | ✅ **received** in rec02 (see §6b) | | | |
| 3 | Google consent screen with Allow | ✅ **received** in rec02 (see §6b) | | | |
| 4 | ✅ **received** in rec04+rec05 (see §6b) — Upload in progress + finished | 95.0–102.8 | uploading sample photos to a demo project (writes to the demo account's Drive) | upload to the demo project; which non-client photos |
| 5 | ✅ **received** in rec06 (see §6b) — Draft project with Publish button | 141.3–151.4 | a demo project in Draft (click not needed for the screenshot) | — |
| 6–15 | ~~Sharing, secure link, client side, notification, Selections/export/reopen~~ | — | **not needed (decision 14: video ends at Publish)** | — |
| 16 | ✅ Official SevenOS Gallery logo — `assets/images/logo-gallery.jpg` | 0.4, 150.96– | owner file | — |

Optional: Orientation selector opened; New Album form filled so the preview shows real totals.

### Intake procedure for the owner's recordings (rev 4)

1. Copy each recording to `Input/onboarding/rec/` (git-ignored); log file, duration, resolution, date in §6b.
2. Confirm it is the current UI: six project tabs incl. Digital Flipbook, mobile-number banner, same labels as IMG_2518–2526.
3. Confirm it is the demo project (project name, sample photos); any real customer name, email, phone or photo found
   → flagged and masked, or the clip is not used.
4. Cut stills (lossless PNG) and short clips per checklist step into `assets/screens/<chapter>/` with source timecodes.
5. Map each to the narration span in §4, mark ✅, and recompute coverage. Missing or unclear steps are listed back to
   the owner instead of being filled in.
6. Show the complete revised timeline for approval before any build.

### 6b. Recordings received

| File | Duration | Resolution | Recorded | Covers checklist steps | Verified current UI | Demo data only |
|---|---|---|---|---|---|---|
| `rec/01-ScreenRecording_22-57-33.mp4` | 14.08 s | 2732×2048 landscape, HEVC, variable 29–30 fps | 9 Dec 22:57 | sign-in, dashboard | ✅ 6 tabs n/a; mobile banner, same labels as IMG_2518/2519 | ⚠ personal emails in the password-manager sheet (0.8–3.9 s, excluded) and the email field (blurred) |
| `rec/03-ScreenRecording_23-12-50.mp4` | 18.7 s | 2732×2048 landscape, HEVC, VFR | 9 Dec 23:12 | Projects list → New project → name "Vino", client "Mr.vino", event 1 Dec 2026, due 30 Dec 2026 → Create project (ends on press, before the workspace) | ✅ current form incl. *"For a Digital Flipbook-only project, turn off Album selection…"* line; Active 7 / Draft 4 / Published 3 / Archived 0 tabs | ⚠ projects list shows real project and client names (Vel, Mr.Arun / Arun Priya, Azar Wedding, Saravanan Weds / Mr.Saravana, …) → all list rows blurred; "Vino / Mr.vino" **confirmed demo name by the owner (9 Dec)**, shown unblurred |
| `rec/04-ScreenRecording_23-15-58.mp4` | 27.48 s | 2732×2048 landscape, HEVC, VFR ~22 fps | 9 Dec 23:15 | Vino → Upload Photographs: Balanced (default), 2 files MGR03425/03426.JPG uploading (0 of 2, Uploading original, 2.8 MB/s) | ✅ current panel: Destination Folder, three quality cards, "Optimization saved 21 MB…" | ⚠ sidebar shows the account email → blurred; no photo thumbnails or file picker appear |
| `rec/05-ScreenRecording_23-16-32.mp4` | 24.28 s | 2732×2048 landscape, HEVC, VFR ~24 fps | 9 Dec 23:16 | upload continues → 2 of 2, both Ready (20.8 s) → scrolls to the Vino workspace header (Draft, Publish, six tabs) | ✅ six tabs incl. Digital Flipbook | ⚠ sidebar email → blurred |
| `rec/06-ScreenRecording_23-25-08.mp4` | 17.35 s | 2732×2048 landscape, HEVC, VFR ~49 fps | 9 Dec 23:25 | Vino Albums tab (Wedding album, Portrait, 25 sheets, 1–8 per sheet, up to 195) → Publish tap 1.5 s → spinner → **Published** ≈ 13.3 s | ✅ six tabs, mobile banner, same header layout as rec05 | ⚠ sidebar email → blurred; browser tab strip visible → cropped with the chrome |
| `rec/02-ScreenRecording_22-57-58.mp4` | 28.25 s | 2732×2048 landscape, HEVC, variable ~40 fps | 9 Dec 22:57 | checklist 1: Drive not connected → Connect → Google chooser → consent → "Google Drive is connected." | ✅ same sidebar/banners/type as IMG_2519/2520 | ⚠ Google chooser lists ~6 real account emails; consent and Connected rows show an email → all blurred |

### 6c. Notes from the recordings

- **"Allow" vs "Continue"**: the narration says "click allow"; Google's current consent screen button is **Continue**
  (it does not show an "Allow" button). The video shows the real screen and points at Continue; the voice-over is not
  changed, and the burned subtitle keeps the spoken words. **Owner confirmed (9 Dec): Continue is fine; voice-over kept as is.**
- Recordings are **landscape** (2732×2048, 4:3) while IMG_2518–2526 are **portrait**. Both work inside the 16:9 screen
  card, but one orientation reads more consistently; landscape is the better fit for YouTube 16:9 → please record the
  remaining steps in landscape (the portrait album screenshots stay usable).
- rec03 is speed-adjusted only inside typing pauses (no UI changes); the on-screen keyboard is cropped out by framing
  the form, never painted over.
- Upload (rec04/05): only **2 photos** were uploaded, so the video shows a 2-file queue. That's accurate, just short;
  the narration does not state a number. If you'd prefer a fuller queue (6–10 files), re-record; otherwise it is used as is.
- rec05 22.5–24.2 scrolls to the workspace header, which still reads **0 photos / Total Photos 0** right after the
  upload (count not refreshed yet). That frame is **not used** next to "upload is finished" to avoid showing a
  contradiction.
- rec05 header shows **Publish disabled** with *"Album selection needs at least one album. Add an album first."*
  That's real UI, but it contradicts narration 141.3 ("Now your project is ready to publish"), so it is **not used for
  row 09**. Item 5 (Draft project with Publish enabled, after an album is added) is still needed.
- Browser chrome (tabs, address bar) occupies the top ~268 px of the recordings and is cropped; open tab titles are
  never shown.
- Clips are variable-frame-rate HEVC; they will be converted to CFR 30 fps H.264 intermediates at build (no speed change).
- The Google consent screen shows the SevenOS OAuth app icon (blue "7"); it is Google's display of the app, shown as is,
  and is **not** taken as the official logo decision.

### Ways to get them (owner choice — A selected)

- **A — Owner screen recording (fastest, no access granted):** one iPad screen recording (Control Centre → Screen
  Recording) of a demo project, following the checklist below in order; I cut stills and clips from it and map them to
  the narration. Real client data never appears if a demo project and non-client photos are used.
- **B — Remote Control:** open the Claude desktop app on a Mac/PC that is signed in to gallery.sevenos.app and connect
  it to this session; I then drive that browser and capture, pausing for you at Google sign-in/consent and before each
  approved action (publish, link, submit, reopen).
- **C — Demo account for this container:** not recommended — there is no safe way here to hand over a password
  (it must never be pasted in chat or stored as a plain environment variable), and Google consent still needs you.

### Capture checklist (A or B), in narration order

1. Demo studio: Google Drive page showing Connect Google Drive → Google account chooser → consent screen → back to "Connected".
2. Demo project → Photos tab: choose upload quality, Choose Photographs, ~6–10 non-client photos uploading, all finished.
3. Albums tab → New Album filled in (name, orientation list open, sheets, limits) → preview with totals → Add album.
4. Project header in Draft with **Publish** → Publish.
5. Sharing tab: Client Access, 4–8 digit PIN → Create Secure Link → link row with **Copy link**.
6. Open the link in a private window: PIN → Open gallery → landing → Stage 1 select → Stage 2 arrange → Stage 3 review,
   tick boxes → Confirm and Submit → submitted screen.
7. Studio dashboard notification → project Selections tab → export TXT → Reopen.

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

## 8. Build record (rev 12)

Decision 15 (9 Dec): *"Approved, use shorter intro, go ahead and render"* → intro drops "and sharing it with your
client"; VO 162.66 s + end hold = 166.6 s.

- Plates: `tools/prep_plates.py` (crop chrome, Gaussian/box blur on every email, other project names and a private
  cover; retime by segment) → `assets/plates/` (git-ignored, rebuilt from `Input/`). Label positions from Tesseract
  (`tools/ocr.py`); white-on-purple buttons read off grid images.
- Composition: `tools/spec.py` (shots, camera keyframes, highlights, taps, chips, callouts, step rail) compiled by
  `tools/build.py` into `index.html` + `compositions/s00…s10, rail`. `hyperframes check` clean of errors;
  snapshots reviewed (work/, git-ignored).
- Render: `hyperframes render --fps 30 -q delivery --video-frame-format png`.
- Audio: VO + 15 soft synthesized UI clicks on the tap frames (≈ −24 dB under VO peaks); **no music** (none
  licensed was supplied; decision 6 allows none). Master −14.0 LUFS, true peak −2.1 dBTP.
- Subtitles: 50 hand-checked cues (≤ 42 chars/line) → `sevenos-gallery-getting-started.srt` sidecar + burned ASS
  (Inter Bold 42, navy on cream outline, in the 950–1070 px band under the screen card).
- Thumbnail: `tools/thumbnail.html` (real Published/Albums screen of the demo project + official logo), 1280×720.
- Export `Scripts/export.py --preset landscape --target-mb 19` → 18.2 MB. QA `Scripts/qa.py` PASSED: spec, decode, first
  frame, black, loudness −14.0 LUFS / −2.0 dBTP, subtitles, size; WARN freeze = intentional narration holds (longest
  5.7 s, 40.6–46.3 s). Key frames of the final MP4 viewed. Delivered as a private claude.ai artifact (MP4, SRT, thumbnail).
