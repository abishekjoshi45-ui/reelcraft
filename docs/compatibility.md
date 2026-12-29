# Installation and compatibility

Python 3.10 or later is required. Install the base requirements in a virtual environment and put `ffmpeg` and `ffprobe` on PATH. On macOS, FFmpeg can be installed with Homebrew (`brew install ffmpeg`). On Ubuntu, use your system package manager (`sudo apt-get install ffmpeg fontconfig fonts-dejavu-core fonts-noto-core`). For other platforms, use trusted package sources and check the installed encoders.

For Devanagari, run `python -c "from PIL import features; print(features.check('raqm'))"`; it should return True. Install Noto Sans Devanagari Bold or another compatible local font. Set `DEV_FONT` or `LATIN_FONT` to the actual local TTF file when discovery does not work. Fonts are not included or automatically downloaded.

The installer copies the self-contained skill to `.claude/skills` (Claude Code) or `.agents/skills` (Codex) under the selected project directory, or the matching user directory with `--scope user`. Restart the agent session after installing. The installed scripts use Python and the local tools; dependencies are not auto-installed. Claude Code/Codex support for skill discovery is based on their documented skill directory conventions; live end-to-end invocation is untested here. Check your agent version's documentation if the skill is not discovered.

Optional `requirements-asr.txt` installs faster-whisper. The transcription helper requires a compatible model directory supplied by the user. Keep that model and private footage outside the repository. Check the source speech manually; no recognition service is required for a timed cue list.

Use `--fit` for full-picture portrait padding, `--steady` to disable pushes, `--dry` for no added effects. Audio and frame timings are checked against the source. The default renderer is portrait only, and variable-frame-rate input is converted to a constant rate at up to 60 fps. Test real production footage and audio sync before release.
