---
name: artifact-template-ti-youtube-thumbnails
description: "Create an image using the TI YouTube Thumbnails template and its retained reference file. Use when the user selects this template, names TI YouTube Thumbnails, or explicitly invokes $artifact-template-ti-youtube-thumbnails. Create 1280x720 TI YouTube demo thumbnails from a new video still and exact headline/subtitle. Match the dark left gradient, bold condensed white text, top-left DEMO/red bar, thin angular white frame/red lower-left accent, white TI logo upper right, and presenter on right with a 6-8 px white silhouette outline including hands. Preserve the new person's identity. Use the reference as style only; replace the example person, event/year and topic with the user's content. Check small-size legibility."
---

# TI YouTube Thumbnails

Create an image from this template. Keep the reference file unchanged.

## Workflow

1. Read `artifact-template.json` and resolve its paths relative to this skill directory.
2. Invoke $imagegen with the retained PNG as a reference image and the user's requested content as the edit or generation brief.
3. Treat the user's prompt and available sources as the content input. Do not invent factual claims merely to fill the composition.
4. Preserve the reference's visual language unless the user explicitly requests a deviation.
5. Visually inspect the generated image for fidelity and defects, then return the final image.

## Fidelity

Preserve the reference image's composition, visual hierarchy, palette, typography, material treatment, lighting, and recurring brand elements.

User instructions control requested content and explicit deviations. The retained reference controls layout and formatting where the user has not requested a change.

## Variable inputs

Use the new video still/photo, exact main headline, and exact subtitle/topic supplied in the current request. Resolve them from current context before asking. If wording is missing, ask briefly; a text-free draft is acceptable when requested. Never invent a speaker name, product claim, event, date, or year.

The reference's presenter, "OSS Europe 2026", and "Zephyr Wireless Connectivity Solutions" are examples, not reusable content. Retain the TI brand treatment and "DEMO" label by default. User-requested changes override these defaults.

## Layout specification

Coordinates below are approximate percentages from the top-left of a 1280 x 720 canvas. Scale proportionally; prioritize the supplied person's face, exact wording, and reference fidelity over rigid coordinates.

- Canvas: 16:9 landscape, final export 1280 x 720. Keep a full-bleed photo with recognizable demo equipment and reduce excess ceiling.
- Background: charcoal/black gradient strongest at the left, fading toward the right. Preserve the presenter's natural exposure and skin texture.
- Presenter: dominant on the right; face near x=75%, y=34%. Keep the source face, expression, hair, clothing, proportions, pose and hands faithful. An extended arm may occupy the lower center beneath the text.
- Outline: continuous, crisp solid white external silhouette about 6 px wide at 1280 px canvas width (5-8 px acceptable). Trace hair, ears, shoulders, torso, arms and visible fingers cleanly. No internal white lines, white fill, exaggerated glow, or rectangular border around the person.
- Main headline: left-aligned bold condensed white sans serif, starting near x=8.5%, y=20.5%, occupying at most approximately 55% of canvas width. For the example, cap height is roughly 10% of canvas height. Allow one or two lines for different titles.
- Subtitle: same white bold family, about 60% of headline size. In the reference it begins near x=8.5%, y=37%, in two lines. Shift down when the headline wraps; avoid squeezing long text into tiny type. Preserve exact supplied words and deliberate line breaks.
- TI lockup: faithfully retain the white Texas Instruments symbol and wordmark at upper right, approximately x=76-97%, y=3-12%. Keep it clear of hair and text; use a supplied official logo asset if available.
- DEMO label: white condensed bold text near x=10-18%, y=3-7%; red horizontal bar beneath at x=9.2-19.4%, y=9.6-13.6%.
- Frame: thin white angular line descends from the top near x=25% to y=11.6%, turns left to x=3.9%, then continues down the left edge.
- Lower-left accent: solid bright red vertical bar approximately x=2.9-5.1%, y=77.5-100%. Match the reference red.
- Keep text away from the person's face and hands. Leave the lower-right corner free of essential text.

## Image generation brief

Load and inspect both images. Explicitly label the new photo as the edit target and assets/reference.png as the style/branding reference. Ask imagegen to use the new photo's person and scene while matching this template's layout. Supply headline and subtitle verbatim. Repeat identity, pose, branding, and exact-text constraints on revisions. Never substitute the example person for the new person or reuse old wording.

## Verification and delivery

Check the complete title spelling, line breaks, logo fidelity, person's likeness, natural hands, and continuous outline. Confirm readability when viewed at a small thumbnail size, with no clipping or overlap. Add no invented hardware, extra people, arrows, timestamps, or player controls. Confirm 16:9 dimensions, export a PNG and a practical JPEG when supported, and retain the reference unchanged. Deliver the generated thumbnail without publishing it.
