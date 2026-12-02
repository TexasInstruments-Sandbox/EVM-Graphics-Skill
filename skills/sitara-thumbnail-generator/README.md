# Sitara Thumbnail Generator

A portable reference package for making the TI/Sitara YouTube thumbnails shown in the examples. It includes the saved Codex template, a tool-agnostic skill, a reusable image prompt, and six finished examples.

## Use with an AI agent

1. Extract the ZIP and give the agent this folder, or attach the files listed below if it cannot read folders.
2. Supply a new video still or photograph and the exact title. A full-resolution still is preferable to a small YouTube preview.
3. Ask the agent to read `SKILL.md`, use `assets/reference.png` for style, and follow the design specification.

Copy this request and fill in your details:

> Read `SKILL.md` in this package and create a TI/Sitara YouTube thumbnail using my attached photo. Main headline: “[event or main title]”. Topic: “[exact topic wording]”. Match `assets/reference.png`, including the white presenter outline and red/white/charcoal branding. Preserve the new person and actual demo equipment. Export 1280 x 720 PNG and JPEG.

The agent needs an image-capable tool to produce the thumbnail. A text-only agent can prepare the prompt. This folder contains instructions and reference assets, not a standalone image model or API credentials.

## When the agent accepts only attachments

Attach your new source image, `assets/reference.png`, and optionally one relevant image from `examples/`. Paste the filled-in `references/prompt-template.txt`. For the full workflow, also attach `SKILL.md` and `references/design-spec.md`. Label the new source and the style reference separately so the agent does not reuse the example presenter or topic.

## Included files

| File or folder | Purpose |
| --- | --- |
| `SKILL.md` | Portable entry point for any capable AI agent |
| `references/design-spec.md` | Layout, typography, color, outline and fidelity rules |
| `references/prompt-template.txt` | Reusable prompt with per-video fields |
| `references/asset-guide.md` | Which example to use and where it came from |
| `assets/reference.png` | Canonical finished TI-style thumbnail |
| `assets/ti-original-reference.jpg` | Original TI video thumbnail used for the graphic format |
| `examples/` | Five additional finished thumbnails; six including the canonical reference |
| `agents/openai.yaml` | Optional metadata for skill-aware agents; other agents can ignore it |
| `codex-template/artifact-template-ti-youtube-thumbnails/` | Unmodified copy of the original saved Codex artifact template |
| `package-manifest.json` | File inventory with sizes and SHA-256 hashes |

## Skill-aware agents and the original template

For agents that load `SKILL.md` packages, use this folder as the skill content. If the host requires the folder name to match its skill ID, place a copy in a folder named `sitara-thumbnail-generator`. Follow that host's supported skill-loading process; do not treat this README as an automatic installer.

The original Codex-specific template is retained separately in `codex-template/`, including its manifest, preview, reference and UI metadata. It refers to Codex's `$imagegen` workflow. Other agents should use the portable root skill instead. The original skill installed on the creator's machine has not been changed.

## Keep each new thumbnail accurate

Replace the example event/year, topic and presenter with the new video's content. Keep title words and case exact. Use the user's actual photo and demo setup; the examples are visual references, not technical documentation. Retain face and equipment details faithfully rather than inventing them. Mirror only the presenter when appropriate for an inward gesture; never mirror the title or branding.

This package has no machine-specific paths, secrets, or required connection to the original conversation. Share the whole ZIP so its relative paths and reference images stay together.
