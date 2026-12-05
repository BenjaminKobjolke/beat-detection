# beat-detection

Listens to a music file and writes down where every beat falls, where every bar starts, how fast the song is, and how loud each bar is, as JSON. Video tools use that list to cut on the music; the first user is the Concat "cut to the beat" skill.

Two trained beat and downbeat trackers sit behind one interface:

- **madmom** (preferred): RNN downbeat activations decoded by a DBN that chooses between the allowed bar lengths (`--meter`).
- **beat_this** (fallback, ISMIR 2024): PyTorch on the CPU. It ignores `--meter`.

## Requirements

- Windows, [uv](https://docs.astral.sh/uv/), Python 3.11 (uv installs it from `.python-version`).
- ffmpeg, on PATH or set in `config.json`.
- For madmom: Visual Studio Build Tools with the "Desktop development with C++" workload. madmom compiles C extensions; the PyPI release 0.16.1 breaks on Python 3.10+, so this project installs it from git (pinned commit). Cython and numpy come in as build requirements.

## Install

```bat
install.bat
```

`install.bat` runs `uv sync --all-extras` (both engines) and the tests. To install one engine only:

```bat
uv sync --extra madmom
uv sync --extra beat-this
```

beat_this downloads its model checkpoint (about 80 MB) to the torch cache on first use.

Optional config: copy `config.example.json` to `config.json` (or point `BEAT_DETECT_CONFIG` at another file).

| Key | Default | Meaning |
|---|---|---|
| `ffmpeg_path` | `ffmpeg` | ffmpeg executable used to decode the audio |
| `log_level` | `INFO` | `DEBUG`, `INFO`, `WARNING` or `ERROR` |

## Usage

```bat
start.bat <audio> [--out result.json] [--engine auto|madmom|beat_this] [--meter 3,4]
uv run beat-detect <audio> ...
```

- JSON goes to `--out`, or to stdout. Logs go to stderr, so stdout stays pure JSON.
- `--engine auto` (default) uses madmom when it imports and falls back to beat_this. The log and the JSON `engine` field name the engine that ran.
- `--meter` lists the bar lengths the madmom DBN may choose from (default `3,4`).

Exit codes:

| Code | Meaning |
|---|---|
| 0 | success |
| 2 | bad arguments, missing input file, bad config, or output not writable |
| 3 | ffmpeg failed to decode the file |
| 4 | no beats or no downbeats found |
| 5 | no engine installed |

## JSON contract v1

The interface to the Concat skill. Change it only by raising `version`.

```json
{
  "version": 1,
  "file": "D:\\music\\track.mp3",
  "engine": "madmom",
  "duration": 174.72,
  "bpm": 89.03,
  "meter": 4,
  "beats": [
    {"time": 0.07, "position": 1},
    {"time": 0.744, "position": 2}
  ],
  "downbeats": [0.07, 2.766],
  "bars": [
    {"start": 0.07, "end": 2.766, "energy": 0.41}
  ]
}
```

- All times are seconds from the start of the file, rounded to 3 decimals.
- `engine` is `"madmom"` or `"beat_this"`.
- `bpm` is 60 divided by the median gap between beats.
- `meter` is the most common number of beats per bar.
- `beats` is sorted by time. `position` is the beat's place in its bar, starting at 1 for the downbeat. Beats before the first downbeat (pickups) end the bar before it.
- `downbeats` holds the times of the `position == 1` beats.
- There is one `bars` row per downbeat; the last bar runs to the end of the file. `energy` is the bar's RMS, normalized so the loudest bar is 1.0.

## Tests

```bat
tools\run_tests.bat               :: unit tests
tools\run_integration_tests.bat   :: click track through every installed engine
```

The integration test generates a 30 s, 120 BPM click track with an accent every 4th beat. An engine that is not installed is skipped. beat_this finds the beats but not the bars in a bare click track (it does on real music), so its downbeat check is an expected failure.

## Layout

- `src/beat_detection/cli.py`: arguments, output, exit codes.
- `analyzer.py`: input check, engine, decode, track, bar energy.
- `engine_selection.py`, `trackers/`: the engines behind `BeatTracker`.
- `decoder.py`: ffmpeg to a temporary 44.1 kHz mono wav.
- `result.py`: `BeatResult` and the JSON contract.
- `bar_energy.py`, `config.py`, `app_logger.py`, `constants.py`, `errors.py`.
