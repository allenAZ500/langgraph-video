import asyncio
from pathlib import Path
import subprocess
import edge_tts

VOICE = "en-US-ChristopherNeural"
RATE = "-15%"
OUT_DIR = Path("audio_beats_lg")
OUT_DIR.mkdir(exist_ok=True)

BEATS = [
    (
        "00_origin",
        "LangChain launched in October 2022 for clean, linear pipes—but real AI "
        "workflows quickly needed loops, retries, and memory. LangChain's early "
        "AgentExecutor—a built-in black-box loop for calling tools—proved too rigid "
        "and hard to debug. So in January 2024, the LangChain team released "
        "LangGraph, modeling workflows as stateful, cyclic graphs—meaning graphs "
        "where arrows can loop back to an earlier step instead of only moving "
        "forward—inspired by Google's Pregel.",
    ),
    (
        "01_hook",
        "Here is the problem it solves. A linear LangChain pipe works great—until "
        "the model returns malformed JSON and crashes with a validation error. "
        "Straight pipes cannot go backward. Enter LangGraph.",
    ),
    (
        "02_state",
        "Every LangGraph workflow starts with a shared State object—usually a "
        "TypedDict. It tracks your topic, the model's latest draft, any error "
        "message, and a retry counter so the loop always terminates.",
    ),
    (
        "03_nodes",
        "Next, you define Nodes. Nodes are just plain Python functions that read "
        "from the state and return updates. Here we have two: generate to call "
        "the model, and validate to check the output with Pydantic.",
    ),
    (
        "04_edges",
        "Normal edges wire nodes forward in a straight line—START goes to "
        "generate, and generate goes to validate.",
    ),
    (
        "05_conditional",
        "The magic is the conditional edge leaving validate. A tiny routing "
        "function inspects the state: if the output is valid, route to END. "
        "If it failed and retries are left, loop back to generate.",
    ),
    (
        "06_run_fail",
        "Let's trace a real run. Attempt one hits generate, produces bad JSON, "
        "and validate catches a ValidationError. It writes the error into State "
        "and increments the retry counter.",
    ),
    (
        "07_run_retry",
        "Because retries are below our limit, the conditional edge bends execution "
        "back to generate. This time the prompt includes the error feedback, so "
        "the model fixes its own mistake.",
    ),
    (
        "08_run_pass",
        "Validate runs again, Pydantic passes, and the router sends execution "
        "straight to END with a clean, typed result.",
    ),
    (
        "09_code",
        "In Python, you wire it all up with StateGraph—adding nodes, setting the "
        "entry edge, attaching your conditional edge, and calling compile.",
    ),
    (
        "10_outro",
        "LangChain LCEL is still great for simple one-way pipes. Whenever you need "
        "state, branching, or self-correcting loops, LangGraph gives you the "
        "control flow you need. Thanks for watching.",
    ),
]


def get_duration(mp3_path: Path) -> float:
    result = subprocess.run(
        [
            "ffprobe",
            "-v",
            "error",
            "-show_entries",
            "format=duration",
            "-of",
            "default=noprint_wrappers=1:nokey=1",
            str(mp3_path),
        ],
        capture_output=True,
        text=True,
        check=True,
    )
    return float(result.stdout.strip())


async def save_with_retry(
    text: str, voice: str, rate: str, out_file: Path, retries: int = 3
) -> None:
    for attempt in range(1, retries + 1):
        try:
            communicate = edge_tts.Communicate(text, voice, rate=rate)
            await communicate.save(str(out_file))
            return
        except edge_tts.exceptions.ConnectionClosedBeforeAudio:
            if attempt == retries:
                raise
            print(f"  retrying {out_file.name} (attempt {attempt + 1}/{retries})...")
            await asyncio.sleep(1.5 * attempt)


async def main() -> None:
    print(f"Generating {len(BEATS)} clips with {VOICE} ({RATE}) into ./{OUT_DIR}/\n")
    for name, text in BEATS:
        out_file = OUT_DIR / f"{name}.mp3"
        await save_with_retry(text, VOICE, RATE, out_file)
        dur = get_duration(out_file)
        print(f"{name}.mp3 -> {dur:.2f}s")
        await asyncio.sleep(0.5)

    concat_file = OUT_DIR / "concat.txt"
    with concat_file.open("w") as f:
        for name, _ in BEATS:
            f.write(f"file '{name}.mp3'\n")

    merged = OUT_DIR / "full_voiceover.mp3"
    subprocess.run(
        [
            "ffmpeg",
            "-y",
            "-f",
            "concat",
            "-safe",
            "0",
            "-i",
            str(concat_file),
            "-c",
            "copy",
            str(merged),
        ],
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
        check=True,
    )
    print(f"\nMerged track: {merged} ({get_duration(merged):.2f}s total)")


if __name__ == "__main__":
    asyncio.run(main())

