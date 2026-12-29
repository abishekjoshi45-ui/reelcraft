# ReelCraft - Raw Video Editing Agent Skill for Claude Code and Codex

Turn raw footage into vertical motion-graphics reels using a reusable Agent Skill and local Python/FFmpeg renderer. ReelCraft is adapted from the creator-supplied Resellmandu Reel workflow, not a generic prompt pack.

**v0.1.0 development preview** | Local processing | MIT-licensed project code

[![Synthetic ReelCraft demo with animated English and Nepali typography](examples/edited-preview.png)](examples/edited-demo.mp4)

[Watch the 22-second edited demo](examples/edited-demo.mp4) / [Compare the original synthetic input](examples/raw-demo.mp4). The source is an illustrated test presenter, not a real person. The example demonstrates all 11 supplied animation motifs with authored timing and synthesized audio; it is not a speech-recognition benchmark.

## What ReelCraft does

- Inspect raw video: duration, frame rate, resolution, contact sheet, sampled frames and extracted audio.
- Guide an agent to understand the recording and create a new speech- or gesture-aligned cue timeline. The agent must verify the actual source; the renderer does not understand speech on its own.
- Animate emphasis captions and UI graphics using the original 11 motif recipes: playback, interruption, lock, card, title, underline, offer, choices, check, timer and CTA.
- Preserve natural cuts, speaker framing and source duration by default, with adjustable crop, cue position and subtle camera pushes.
- Shape Nepali, Hindi and English typography with appropriate local fonts; mix 11 original synthesized sound effects without adding music by default.
- Render a 360x640 timing preview or a 1080x1920 H.264 MP4, then verify the export with FFprobe and complete FFmpeg decoding.

## Install

Requirements: Python 3.10+, FFmpeg/FFprobe with H.264 and AAC encoders, Pillow, NumPy and local bold fonts. For Hindi/Nepali, use Pillow with RAQM and install a suitable Devanagari font. See [installation details](docs/compatibility.md).

```sh
git clone https://github.com/abishekjoshi45-ui/reelcraft.git
cd reelcraft
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

Install the complete skill into your working project (replace the path):

```sh
python scripts/install.py --agent claude --project /path/to/project
python scripts/install.py --agent codex --project /path/to/project
```

Use `--scope user` instead of `--project` for a user-level installation. The installer copies the skill without executing it and refuses to overwrite an existing installation. Configure the agent's execution environment to use Python with the installed dependencies.

Start a new Claude Code or Codex session in your project. Give it an accessible local path to the raw video and request:

> Use ReelCraft Editor to edit my full raw video. Inspect the footage and speech, create a fresh timeline, add meaningful animated captions, UI graphics, camera pushes and synced effects. Preserve the original voice and return a verified vertical MP4. Do not add background music.

The agent needs local file and command execution access. It can use its own audio/video inspection capabilities, a verified transcript, or optional local ASR. It must not fabricate a transcript or claim to render a video without actually creating it.

## Run the editor directly

```sh
python skills/reelcraft-editor/scripts/inspect_video.py examples/raw-demo.mp4 work/inspection --samples 12
python skills/reelcraft-editor/scripts/render.py examples/raw-demo.mp4 skills/reelcraft-editor/assets/example-cues.json output/demo-preview.mp4 --preview
python skills/reelcraft-editor/scripts/check_export.py output/demo-preview.mp4 --preview --duration 22
```

Remove `--preview` to render 1080x1920. For your own video, create a new UTF-8 JSON cue list from actual source timing. Each row follows `[start, end, kind, first, second, third, beat, optional_vertical_shift]`. See [cue format and visual recipes](skills/reelcraft-editor/references/visual-recipes.md). Use `--fit` to preserve landscape framing, `--steady` to disable camera pushes, `--dry` to disable added effects and `--fx-db -4` to reduce their volume. Do not reuse example ad copy on unrelated recordings.

### Optional local transcription

```sh
python -m pip install -r requirements-asr.txt
python skills/reelcraft-editor/scripts/transcribe.py work/inspection/speech.wav /path/to/local-whisper-model work/transcript.json --language ne
```

Provide an already-downloaded, compatible faster-whisper model directory. The helper uses local inference and writes word/segment timestamps. Model acquisition, ASR accuracy and live Claude/Codex invocation have not been verified in this environment. Review the transcript before choosing cues.

## Tests and current limits

```sh
python -m unittest discover -s tests -v
```

The local suite covers cue validation, all motif names, 11 deterministic sound effects, non-overwriting installation, source inspection and actual preview rendering. The included 22-second synthetic example was decoded and checked. See [verification notes](benchmarks/README.md).

This is a cue-driven editing skill, not a fully autonomous editor or speech model. It does not automatically face-track, remove silences, transcribe speech without an available model, create arbitrary custom animations, or render alternate aspect ratios. The agent is responsible for selecting and timing graphics. The public sound bank is synthesized from original code; the attachment's embedded third-party sound samples are not redistributed. Native script rendering requires compatible fonts. Production footage must be inspected before delivery.

## Contribute

[Skill instructions](skills/reelcraft-editor/SKILL.md) | [Contribution guide](CONTRIBUTING.md) | [Security policy](SECURITY.md) | [Changelog](CHANGELOG.md) | [License](LICENSE)

Share reproducible issues and original examples. Keep raw private recordings, transcripts, credentials and unlicensed media out of Git. ReelCraft is independent and is not affiliated with Anthropic, OpenAI, or any video service.
