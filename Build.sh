#!/usr/bin/env bash
set -euo pipefail

# Usage: ./Build.sh [draft|med|hd|yt]  (default: yt = 1440p YouTube-ready)
MODE="${1:-yt}"
case "$MODE" in
    yt|hd)
        QUALITY_FLAG="-qh"
        RES_DIR="1080p60"
        ;;
    med)
        QUALITY_FLAG="-qm"
        RES_DIR="720p30"
        ;;
    *)
        QUALITY_FLAG="-ql"
        RES_DIR="480p15"
        ;;
esac

VO_SCRIPT="make_vo_lg.py"
SCENE_FILE="langgraph_scene.py"
SCENE_CLASS="LangGraphRetryScene"
OUT_VIDEO="langgraph_retry_final.mp4"
MANIM_OUT="media/videos/${SCENE_FILE%.py}/${RES_DIR}/${SCENE_CLASS}.mp4"

cd "$(dirname "$0")"

if [[ -z "${VIRTUAL_ENV:-}" && -f ".venv/bin/activate" ]]; then
    echo ">>> Activating .venv..."
    # shellcheck source=/dev/null
    source ".venv/bin/activate"
fi

echo "=== 1/4: Generating voiceover beats (${VO_SCRIPT}) ==="
python "$VO_SCRIPT"

echo "=== 2/4: Rendering Manim scene (${SCENE_CLASS}, ${RES_DIR}) ==="
PYTHONWARNINGS="ignore::SyntaxWarning:pydub" \
    manim "$QUALITY_FLAG" --disable_caching "$SCENE_FILE" "$SCENE_CLASS"

echo "=== 3/4: Sizing for YouTube -> ./${OUT_VIDEO} ==="
if [[ "$MODE" == "yt" ]]; then
    ffmpeg -y -i "$MANIM_OUT" \
        -vf "scale=2560:1440:flags=lanczos" \
        -c:v libx264 -preset medium -crf 18 -pix_fmt yuv420p \
        -c:a aac -b:a 192k \
        -movflags +faststart \
        "$OUT_VIDEO"
else
    cp -f "$MANIM_OUT" "$OUT_VIDEO"
fi

echo "=== 4/4: Verifying output ==="
ffprobe -v error \
    -show_entries format=duration,size \
    -show_entries stream=codec_type,codec_name,width,height \
    -of default=noprint_wrappers=1 \
    "$OUT_VIDEO"

echo ""
echo "Done! Saved to: $(pwd)/${OUT_VIDEO}"
echo "Play with: ffplay -autoexit ${OUT_VIDEO}"
