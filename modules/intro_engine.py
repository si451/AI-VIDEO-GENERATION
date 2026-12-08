import os
import sys
import json
import asyncio
import subprocess
from pathlib import Path

# Ensure root directory is in sys.path
BASE_DIR = Path(__file__).resolve().parent.parent
if str(BASE_DIR) not in sys.path:
    sys.path.insert(0, str(BASE_DIR))

from config import VIDEO_FPS, VOICE_MAP, ASSETS_DIR
from modules.tts_engine import generate_scene_voice
from modules.visual_engine import generate_frame_image
from modules.motion_engine import animate_frame_image

INTRO_PROMPT_TEMPLATE = (
    "cute tiny purple baby dragon and fluffy bear cub smiling warmly under glowing lanterns and a giant crescent moon in a cozy starry forest, golden fireflies"
)

def clean_story_title(raw_title: str) -> str:
    """Extracts a short, charming 3-5 word title suitable for spoken introduction."""
    clean = raw_title.strip()
    for delim in ["—", "–", ": ", " - ", "|"]:
        if delim in clean and len(clean.split(delim)[0].strip()) >= 5:
            clean = clean.split(delim)[0].strip()
            break
    # Strip emojis
    clean = "".join(c for c in clean if ord(c) < 10000).strip()
    words = clean.split()
    if len(words) > 6:
        clean = " ".join(words[:5])
    return clean.strip() or "Tonight's Bedtime Journey"

def build_intro_script(story_title: str) -> tuple[str, str]:
    """
    Creates a concise, warm, broadcast-style showrunner introduction (~7s).
    Returns (clean_title, spoken_script).
    """
    clean_title = clean_story_title(story_title)
    script = (
        f"Welcome to WhimsyWand Tales! Tonight's magical bedtime story is: {clean_title}. "
        f"Don't forget to tap subscribe, snuggle up cozy, and let's begin!"
    )
    return clean_title, script

def create_intro_ass(
    clean_title: str,
    voice_meta: dict,
    total_duration: float,
    output_path: Path,
    aspect_ratio: str = "16:9"
) -> Path:
    """Generates a golden styled .ass subtitle file with exact word-accurate timing and NO black boxes."""
    font_size = 22 if aspect_ratio == "16:9" else 20
    margin_v = 40 if aspect_ratio == "16:9" else 180
    res_x = 1280 if aspect_ratio == "16:9" else 720
    res_y = 720 if aspect_ratio == "16:9" else 1280

    header = f"""[Script Info]
Title: Intro Host Subtitles
ScriptType: v4.00+
WrapStyle: 0
ScaledBorderAndShadow: yes
YCbCr Matrix: TV.601
PlayResX: {res_x}
PlayResY: {res_y}

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: HostGolden,Arial Rounded MT Bold,{font_size},&H0000FFFF,&H00FFFFFF,&H00331000,&H00000000,-1,0,0,0,100,100,1,0,1,2.5,1.0,2,30,30,{margin_v},1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""

    def _fmt(sec: float) -> str:
        h = int(sec // 3600)
        m = int((sec % 3600) // 60)
        s = int(sec % 60)
        cs = int(round((sec - int(sec)) * 100))
        if cs >= 100:
            cs = 99
        return f"{h}:{m:02d}:{s:02d}.{cs:02d}"

    events = []
    word_timestamps = voice_meta.get("word_timestamps", [])

    if word_timestamps:
        # Group words into 3-4 word readable phrases
        chunk_size = 4
        for i in range(0, len(word_timestamps), chunk_size):
            chunk = word_timestamps[i:i + chunk_size]
            start_t = chunk[0]["start"]
            if i + chunk_size < len(word_timestamps):
                end_t = word_timestamps[i + chunk_size]["start"]
            else:
                end_t = min(total_duration, chunk[-1]["end"] + 0.6)
            text = " ".join(w["word"] for w in chunk)
            events.append(f"Dialogue: 0,{_fmt(start_t)},{_fmt(end_t)},HostGolden,,0,0,0,,{text}")
    else:
        # Fallback 3 clean segments
        d = total_duration
        events.append(f"Dialogue: 0,{_fmt(0.0)},{_fmt(d*0.35)},HostGolden,,0,0,0,,Welcome to WhimsyWand Tales! 🌙✨")
        events.append(f"Dialogue: 0,{_fmt(d*0.35)},{_fmt(d*0.70)},HostGolden,,0,0,0,,Tonight's story is: {clean_title}")
        events.append(f"Dialogue: 0,{_fmt(d*0.70)},{_fmt(d)},HostGolden,,0,0,0,,Don't forget to tap Subscribe! Sweet dreams... 💤")

    with open(output_path, "w", encoding="utf-8") as f:
        f.write(header + "\n".join(events) + "\n")

    return output_path

async def create_intro_clip(
    story_title: str,
    output_dir: Path,
    aspect_ratio: str = "16:9",
    host_voice: str = "en-US-AnaNeural"
) -> dict:
    """
    Produces a broadcast-grade Showrunner Host Introduction clip (~7s):
    1. Short, warm child host greeting with subscribe call-to-action.
    2. Renders high-res 3D Disney/Pixar welcoming title art.
    3. Smoothly animates camera with zero-jitter gentle drift.
    4. Burns golden ASS subtitles with no black box.
    5. Outputs pristine 44.1kHz stereo audio matching omnibus specifications.
    """
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    
    clean_title, intro_script = build_intro_script(story_title)
    
    # 1. Synthesize Host Narration
    audio_path = output_dir / "intro_voice.mp3"
    voice_meta = await generate_scene_voice(
        scene_id=0,
        text=intro_script,
        voice=host_voice,
        rate="-8%",
        pitch="+0Hz",
        output_path=audio_path
    )
    duration = voice_meta["duration"] + 0.8  # Crisp 0.8s breath before chapter 1
    
    # 2. Render Welcoming 3D Pixar Title Artwork
    img_path = output_dir / "intro_art.jpg"
    if not img_path.exists():
        generate_frame_image(
            frame_id=0,
            prompt=INTRO_PROMPT_TEMPLATE,
            aspect_ratio=aspect_ratio,
            seed=777,
            output_dir=output_dir
        )
        temp_rendered = output_dir / "frame_00.jpg"
        if temp_rendered.exists() and temp_rendered != img_path:
            temp_rendered.replace(img_path)

    # 3. Animate Camera Motion (silky slow push-in, 30fps)
    raw_clip_path = output_dir / "intro_raw_motion.mp4"
    animate_frame_image(
        image_path=img_path if img_path.exists() else output_dir / "frame_00.jpg",
        output_path=raw_clip_path,
        duration_sec=duration,
        motion_type="zoom_in_slow",
        aspect_ratio=aspect_ratio
    )

    # 4. Generate Golden Styled ASS Subtitles
    ass_path = output_dir / "intro_subs.ass"
    create_intro_ass(
        clean_title=clean_title,
        voice_meta=voice_meta,
        total_duration=duration,
        output_path=ass_path,
        aspect_ratio=aspect_ratio
    )

    # 5. Mux Video + Audio + Subtitles with explicit 44.1kHz Stereo Audio
    final_intro_clip = output_dir / "intro_master.mp4"
    bgm_path = ASSETS_DIR / "bgm" / "bedtime_music_box_lullaby.mp3"

    filter_complex = (
        f"[1:a]aformat=sample_rates=44100:channel_layouts=stereo,"
        f"highpass=f=85,equalizer=f=240:width_type=h:width=180:g=1.8,"
        f"equalizer=f=3200:width_type=h:width=1400:g=-3.0,lowpass=f=6800,volume=1.0[voice];"
        f"[2:a]aformat=sample_rates=44100:channel_layouts=stereo,lowpass=f=1550,volume=0.14,"
        f"afade=t=in:ss=0:d=0.8,afade=t=out:st={duration-0.8}:d=0.8[bgm];"
        f"[voice][bgm]amix=inputs=2:duration=first:dropout_transition=2:normalize=0,"
        f"aformat=sample_rates=44100:channel_layouts=stereo,alimiter=limit=0.89[outa];"
        f"[0:v]ass=intro_subs.ass[outv]"
    )

    cmd_mux = [
        "ffmpeg", "-y",
        "-i", "intro_raw_motion.mp4",
        "-i", "intro_voice.mp3",
        "-stream_loop", "-1",
        "-i", str(bgm_path),
        "-filter_complex", filter_complex,
        "-map", "[outv]",
        "-map", "[outa]",
        "-c:v", "h264_nvenc",
        "-preset", "p6",
        "-cq", "18",
        "-c:a", "aac",
        "-ar", "44100",
        "-ac", "2",
        "-b:a", "192k",
        "-pix_fmt", "yuv420p",
        "-t", f"{duration:.3f}",
        "intro_master.mp4"
    ]
    subprocess.run(cmd_mux, cwd=str(output_dir), stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=True)

    return {
        "intro_clip_path": final_intro_clip,
        "duration": duration,
        "intro_script": intro_script,
        "clean_title": clean_title
    }

if __name__ == "__main__":
    print("Testing Intro Engine...")
    out_eval = BASE_DIR / "output" / "evaluations" / "test_intro"
    res = asyncio.run(create_intro_clip("Cozy Sleepy Hollow Bedtime Wind-Down — gentle 30-minute lullaby", out_eval, aspect_ratio="16:9"))
    print("Intro clip generated:", res["intro_clip_path"], f"({res['duration']:.2f}s)")
