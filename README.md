# LangGraph Retry Loop Video

![LangGraph Thumbnail](LandGraph.png)

Programmatic Manim animation and `edge-tts` voiceover explaining LangGraph's origins, `AgentExecutor`, cyclic graphs, state/nodes/edges, and retry loops.

## Prerequisites
- [`uv`](https://docs.astral.sh/uv/) (Python package & environment manager)
- `ffmpeg` and Manim system dependencies

## Project Structure
- `langgraph_scene.py` — Manim animation (`LangGraphRetryScene`)
- `make_vo_lg.py` — Generates `edge-tts` voiceover clips into `audio_beats_lg/`
- `Build.sh` — Runs the voiceover generation, Manim render, and final assembly
- `pyproject.toml` / `uv.lock` — Pinned Python dependencies
- `Title.txt`, `Description`, `Tags` — YouTube publishing metadata

## Reproduce the Video
1. **Sync dependencies:**
   ```bash
   uv sync

