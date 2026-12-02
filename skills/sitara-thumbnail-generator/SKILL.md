---
name: sitara-thumbnail-generator
description: Create or revise Sitara and Texas Instruments YouTube demo thumbnails from a video still and exact title, using the bundled TI layout, white presenter outline, and photographic color treatment. Use this portable skill when the user requests this thumbnail series or supplies this package as a reference.
---

# Sitara Thumbnail Generator

Create a 16:9 thumbnail that matches `assets/reference.png`, using the new video's person, equipment and exact wording. All paths are relative to this folder. User instructions override the template's defaults.

## Inputs and references

Use the new source photo/frame, main headline (usually the event), and topic. Resolve those from the current request before asking for missing information. The example people, years, events and topics are not defaults for future videos.

Inspect `assets/reference.png` and read `references/design-spec.md`. For long topics, inward gestures or two-line event headings, choose a relevant example using `references/asset-guide.md`. One canonical reference and one relevant example are generally enough; do not combine every example's content.

## Work with the available image tool

This skill is tool-agnostic. Use the receiving agent's image-generation/editing capability, with both the source frame and style reference attached. For a local editing tool, use its supported reference or layer workflow. A text-only agent can prepare the brief but must not claim to have generated an image.

Start from `references/prompt-template.txt` and replace its variables. Label the new frame as the edit target and the bundled thumbnail as style/branding reference only. Keep the source person's likeness, expression, clothing, proportions and natural hands. When supported, retain original subject pixels with masking/compositing; otherwise request high-fidelity editing and inspect for drift.

Retain actual demo equipment, interface content and technical wording from the source. Do not create claims, hardware, face details or product specifications merely to fill space. Preserve small poster/interface text where feasible; otherwise keep it visually subordinate rather than making invented copy prominently readable. A low-resolution preview limits faithful detail; use a better frame when available and explain any material reconstruction.

## Compose the thumbnail

Keep the main title on the left, presenter on the right, recognizable demo equipment below, and a charcoal gradient behind the text. Match the TI logo, DEMO tab, angular white frame and red accents. Apply a clean 5-8 px white silhouette outline at 1280 px width, including visible hands.

Use exact supplied wording and case. Wrap long topics into readable lines instead of dropping words. Adjust exposure, white balance, contrast and saturation to the references while preserving natural skin and material colors.

An inward-facing gesture can improve composition, but is not mandatory. If mirroring is requested or suitable for the brief, mirror only the presenter; retain a natural pose and do not mirror title, background, logos or factual diagrams. Respect any instruction to preserve handedness or asymmetric details.

## Review and deliver

Check full title spelling, logo fidelity, face/pose, hands, continuous outline, readable contrast and no collisions or clipping. View at small thumbnail size as well as full size. Correct material defects before export.

Export 1280 x 720 PNG and high-quality JPEG, with proportional framing and a practical file size (the reference exports are under 2 MB each). If the image tool returns a slightly different ratio, normalize the export without stretching noticeably or cutting off essential content. Retain source/reference files and save revisions non-destructively. Return the images and useful file links; generation does not authorize uploading or publishing them.
