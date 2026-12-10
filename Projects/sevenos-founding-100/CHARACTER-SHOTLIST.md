# SevenOS Founding 100 Studios — character image shot list

For external image generation. I animate these stills in the edit with parallax, masking, push-ins and light moves,
timed to the 66.9 s Tamil voice-over. Times below come from the actual VO transcription (Whisper), not the storyboard.

## 0. Identity — generate this first and reuse it as the reference for every shot

**Character reference sheet** (one image, plain light-grey background): the same man shown front, three-quarter
left, three-quarter right and profile, plus a full-body front view.

Base prompt to keep identical in every generation (change only the scene and pose):

> Realistic cinematic photo of a South Indian Tamil professional photographer, 32 years old, warm medium-brown skin,
> short neatly styled black hair with a side part, well-groomed short full beard, friendly confident face, slim-athletic build,
> wearing a fitted charcoal-navy henley shirt with sleeves pushed to the forearms, dark chinos, black smartwatch on the left wrist,
> Sony full-frame mirrorless camera with a 24–70 mm lens on a black leather strap. Natural skin texture, real hands with five fingers,
> 85 mm lens look, shallow depth of field, soft cinematic key light, subtle teal-and-warm grade.

Keep the **same outfit, watch, camera and studio** in every image. Use the reference sheet as the image/face reference
(e.g. "character reference" / "omni reference") in your generator.

## 1. Technical requirements (every image)

- **9:16 portrait, at least 2160 × 3840 px** (4K tall). I push in up to ~30 %, so 1080 × 1920 is not enough.
- **Leave clear space** (plain wall, soft background) in the top third, **y 300–1250 px at 1080 scale**, for headlines. Keep the face in the middle third.
- **For parallax**, send each shot twice if your tool allows: (A) the full image, and (B) the same frame with the man removed (empty background plate). If B isn't possible, send A only and I'll do a 2.5D move without a separate plate.
- No text, logos, watermarks or UI on any screen: **laptop and phone screens must be blank, plain green (#00FF00) or plain white**. I place the real SevenOS Gallery footage into them. A generated fake interface would misrepresent the product.
- Check hands, fingers, camera shape and face match before sending. Reject any image where the face drifts.
- PNG or high-quality JPG; name files exactly as below.

## 2. Studio environment (same location throughout)

A modern Tamil Nadu photography studio at evening: warm wood desk, large calibrated monitor and laptop, softbox and
light stand in the background, framed wedding prints on the wall, wedding album proofs on the desk, a plant, warm practical
lamps plus cool window light. Early shots: dim, warm, cluttered. Later shots: tidier and brighter, with a cooler navy/cyan accent light.

## 3. Shots, in voice-over order

| File | VO time | What is said (meaning) | Shot / camera | Pose and action | Expression | Light / mood |
|---|---|---|---|---|---|---|
| `c01-hero-camera.png` | 0.0–3.0 | "Photographers and studio owners, attention" | Medium close-up, slightly low angle, eye level to lens | Standing in studio, holding camera at chest height with both hands, looking straight into lens | Confident, slight smile | Warm key + rim light, studio softly lit behind |
| `c02-editing-desk.png` | 3.0–6.6 | "After a wedding shoot, from collecting photo selection…" | Medium shot from behind/side over the shoulder, desk and big monitor in frame (monitor **blank/green**) | Sitting at workstation late at night, one hand on mouse, slumped a little | Tired, focused | Dark room, monitor glow on face |
| `c03-phone-messages.png` | 6.6–8.4 | "album design, corrections…" | Close-up, phone in hand facing him (phone back visible) **or** screen blank/green toward camera | Reading phone messages, other hand on forehead | Frustrated, sighing | Warm lamp, slightly cluttered desk with album proofs |
| `c04-overwhelmed.png` | 8.4–11.6 | "How many difficulties we face again and again?" | Medium shot, desk covered in printed proofs and an open album with red sticky notes | Leaning back, both hands rubbing temples/eyes | Exhausted, overwhelmed | Dim, cooler and flatter light |
| `c05-laptop-discovery.png` | 11.6–14.2 | "To make this work easy, we created…" | Medium close-up from the side; laptop lid edge in foreground, screen facing him | Leaning toward laptop, hand stopped mid-scroll | Curious, eyebrows raised | Laptop throws a **cyan** glow on his face |
| `c06-over-shoulder-screen.png` | 14.2–21.4 | "SevenOS Gallery: photo sharing, sheet-by-sheet selection, digital flipbook…" | Over-the-shoulder, **laptop screen large in frame, perfectly blank/green, flat and front-facing** | Hand near trackpad, watching | (back of head) | Clean desk, cyan screen glow |
| `c07-relief.png` | ~20.0–21.4 | (end of feature list) | Medium close-up, eye level | Sitting back from laptop, exhaling, small nod | Relieved, gentle smile | Warmer, brighter than c04 |
| `c08-opportunity.png` | 21.4–28.8 | "Now, a special opportunity for the first 100 photography studios who join SevenOS from the start" | Medium shot, slow push-in planned | Standing up from desk, looking at phone (screen away from camera) | Intrigued, smile starting | Navy room tone with a warm **gold** light starting from the side |
| `c09-gold-reveal.png` | 28.8–30.9 | "SevenOS Founding 100 Studios Program" | Close-up, slightly low angle, face lit from in front | Looking up and slightly off-camera, as if at something big appearing | Impressed, proud | Strong **gold** key light, navy background |
| `c10-examining-offer.png` | 30.9–39.1 | "First subscription: not ₹599 a month, only ₹100… 3 months ₹500… 6 months ₹1000" | Medium shot, phone held in front at chest height, screen **toward camera, blank/green** | Holding phone, other hand pointing at screen | Interested, calculating | Clean studio, navy + gold accents |
| `c11-yearly-wow.png` | 41.4–46.5 | "A one-year subscription worth ₹5400 for only ₹1500" | Medium close-up | Looking back up from phone toward camera, eyebrows up | Pleasantly surprised, big smile | Brighter, gold rim light |
| `c12-founding-pride.png` | 46.5–55.9 | "Permanent Founding Studio recognition, future renewal benefits, free Business OS starter pack" | Medium-wide, studio wall of framed prints behind | Standing, arms relaxed or crossed, slight lean on desk | Proud, confident | Premium: navy shadows, gold highlights |
| `c13-working-confident.png` | 55.9–58.0 | "This isn't just a discount…" | Medium shot | Reviewing a finished printed wedding album at a tidy desk, turning a page | Satisfied, calm | Bright, organised studio, natural light |
| `c14-shooting.png` | 58.0–60.4 | "…it's a chance to grow together with us" | Medium shot from side | Shooting with camera to eye at a softbox set (no client visible, or a blurred couple from behind only) | Focused, in his element | Studio flash/softbox light, energetic |
| `c15-invite.png` | 60.4–64.2 | "Be one of the first 100 studios. Join today" | Medium close-up, eye level, straight to lens | Open palm gesture toward camera (inviting), camera hanging on strap | Warm, inviting smile | Navy background, gold + cyan rim |
| `c16-final-portrait.png` | 64.2–66.9 | "www.sevenos.app" | Medium shot, centred, **lots of empty space in the top 45 %** for logo and URL | Standing, camera in hand, relaxed | Confident, optimistic | Clean dark navy backdrop, subtle gold rim |

Optional extras (nice to have): `x01-hands-camera-closeup.png` (hands adjusting lens), `x02-album-pages-closeup.png`
(hands turning album pages), `x03-empty-studio-wide.png` (the studio with no person, for transitions).

## 4. Other inputs still needed from you

1. **Digital Flipbook** and **client photo-sharing gallery** screen recordings from the real app (9:16 or desktop, any length).
   Previous reels only show selection, arrangement, review, PIN, download controls and Drive storage. I won't invent screens for the missing features.
2. **SevenOS Business OS official logo**, if it exists. Otherwise I show "SevenOS Business OS — Coming soon" as text with the parent SevenOS logo.
3. The **Founding 100 storyboard image**: it wasn't attached to this message.
4. Official **SevenOS parent logo** as a high-resolution file (I currently have the logo animation and the Gallery lockup).

## 5. Where each shot lands (summary)

Problem 0–11.6 s (c01–c04) → Discovery 11.6–21.4 s (c05–c07 + real product footage) → Opportunity 21.4–30.9 s
(c08–c09, gold "FOUNDING 100 STUDIOS" reveal) → Offer 30.9–46.5 s (c10–c11 + full-screen pricing cards) →
Recognition 46.5–55.9 s (c12 + Founding Studio emblem, Business OS "Coming soon") → Connection 55.9–60.4 s (c13–c14) →
Action 60.4–66.9 s (c15–c16, www.sevenos.app held ≥ 3 s).
