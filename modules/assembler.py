import time
import os
import sys
import json
import shutil
import subprocess
from pathlib import Path

# Ensure root directory is in sys.path
BASE_DIR = Path(__file__).resolve().parent.parent
if str(BASE_DIR) not in sys.path:
    sys.path.insert(0, str(BASE_DIR))

from modules.seo_engine import generate_seo_package

def format_chapter_time(seconds: float) -> str:
    """Formats seconds to YouTube chapter timestamp: M:SS or H:MM:SS"""
    mins = int(seconds // 60)
    secs = int(seconds % 60)
    return f"{mins}:{secs:02d}"


def _ensure_stereo_44100(video_path: Path, staging_dir: Path) -> Path:
    """
    Validates that a segment MP4 has 44100Hz 2-channel Stereo AAC audio.
    If mono or mismatched sample rate is detected, remuxes audio to 44.1kHz stereo
    without re-encoding video so concat never corrupts Left/Right headphone channels.
    """
    probe_cmd = [
        "ffprobe", "-v", "error", "-select_streams", "a:0",
        "-show_entries", "stream=channels,sample_rate",
        "-of", "csv=p=0", str(video_path)
    ]
    try:
        out = subprocess.check_output(probe_cmd, stderr=subprocess.PIPE).decode().strip()
        parts = [p.strip() for p in out.split(",")]
        if len(parts) >= 2 and parts[0] == "44100" and parts[1] == "2":
            return video_path
        # ffprobe csv order follows stream field order or file order: check both orderings
        if "44100" in parts and "2" in parts and len(parts) == 2:
            return video_path
    except Exception:
        pass

    staging_dir.mkdir(parents=True, exist_ok=True)
    fixed_path = staging_dir / f"{video_path.stem}_stereo44k.mp4"
    fix_cmd = [
        "ffmpeg", "-y",
        "-i", str(video_path),
        "-c:v", "copy",
        "-af", "aformat=sample_rates=44100:channel_layouts=stereo",
        "-c:a", "aac",
        "-ar", "44100",
        "-ac", "2",
        "-b:a", "192k",
        str(fixed_path)
    ]
    proc = subprocess.run(fix_cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    return fixed_path if proc.returncode == 0 and fixed_path.exists() else video_path

def assemble_final_video(
    story_data: dict,
    animated_clips: list,
    master_audio_path: Path,
    subtitles_ass_path: Path,
    output_video_path: Path,
    scenes_dir: Path = None,
    aspect_ratio: str = "9:16"
) -> dict:
    """
    Stitches video clips, mastered audio, and burned styled subtitles
    into the final YouTube-ready MP4 using hardware-accelerated NVENC.
    Supports both 9:16 vertical shorts and 16:9 widescreen.
    """
    if scenes_dir is None:
        scenes_dir = output_video_path.parent / "scenes"
    output_video_path.parent.mkdir(parents=True, exist_ok=True)

    # 1. Create clip concat list
    concat_list_file = scenes_dir / "clips_concat_list.txt"
    lines = []
    current_time = 0.0
    chapters = []

    frame_list = story_data.get("frames", story_data.get("scenes", []))

    for i, clip_info in enumerate(animated_clips):
        if isinstance(clip_info, (str, Path)):
            clip_path = Path(clip_info)
            fid = i + 1
            try:
                cmd_dur = ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "default=noprint_wrappers=1:nokey=1", str(clip_path)]
                proc = subprocess.run(cmd_dur, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
                duration = float(proc.stdout.strip()) if proc.stdout.strip() else 3.0
            except Exception:
                duration = 3.0
        elif isinstance(clip_info, dict):
            clip_path = Path(clip_info["clip_path"])
            duration = clip_info.get("duration", 3.0)
            fid = clip_info.get("frame_id", clip_info.get("scene_id", i + 1))
        else:
            continue
        
        # Build descriptive chapter timestamp
        if i < len(frame_list):
            diag = frame_list[i].get("dialogue", "")
            words = diag.split()[:4]
            desc = " ".join(words) if words else f"Frame {fid}"
        else:
            desc = f"Part {fid}"

        # For short-form / Shorts, do not inject fragmented dialogue snippets as chapters
        if aspect_ratio != "9:16" and current_time >= 90.0:
            if i == 0 or current_time >= (len(chapters) * 20.0):
                chapters.append(f"{format_chapter_time(current_time)} - {desc}...")

        current_time += duration

        safe_path = str(clip_path.resolve()).replace("\\", "/")
        lines.append(f"file '{safe_path}'")

    with open(concat_list_file, "w", encoding="utf-8") as f:
        f.write("\n".join(lines))

    # Intermediate joined video
    raw_joined_video = scenes_dir / "raw_joined_video.mp4"
    join_cmd = [
        "ffmpeg", "-y",
        "-f", "concat",
        "-safe", "0",
        "-i", str(concat_list_file),
        "-c:v", "copy",
        "-c:a", "aac",
        "-ar", "44100",
        "-ac", "2",
        "-b:a", "192k",
        "-movflags", "+faststart",
        str(raw_joined_video)
    ]
    subprocess.run(join_cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, check=True)

    # 2. Master Render: Video + Audio + Burned Subtitles via NVENC
    print(f"\n[Assembler] Rendering Final Master Video ({aspect_ratio}) with RTX 2050 NVENC...")
    safe_sub_path = str(subtitles_ass_path.resolve()).replace("\\", "/").replace(":", "\\:")

    cmd = [
        "ffmpeg", "-y",
        "-i", str(raw_joined_video),
        "-i", str(master_audio_path),
        "-vf", f"ass='{safe_sub_path}'",
        "-af", "aformat=sample_rates=44100:channel_layouts=stereo",
        "-c:v", "h264_nvenc",
        "-preset", "p6",      # Pristine video quality
        "-cq", "18",          # High fidelity, zero compression blocks
        "-c:a", "aac",
        "-ar", "44100",
        "-ac", "2",
        "-b:a", "192k",
        "-shortest",
        "-movflags", "+faststart",
        str(output_video_path)
    ]

    proc = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    if proc.returncode != 0:
        # Fallback to software encoding if NVENC busy
        cmd[cmd.index("h264_nvenc")] = "libx264"
        cmd[cmd.index("-preset") + 1] = "medium"
        cmd[cmd.index("-cq")] = "-crf"
        proc = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
        if proc.returncode != 0:
            raise RuntimeError(f"Master assembly failed: {proc.stderr}")

    # 3. Generate Search-Optimized YouTube Metadata & A/B Titles
    title = story_data.get("title", "Magical Bedtime Story for Children")
    moral = story_data.get("moral_lesson", "Kindness and teamwork make magic happen.")
    
    seo_pack = generate_seo_package(
        title=title,
        aspect_ratio=aspect_ratio,
        duration_sec=current_time,
        moral_lesson=moral,
        character_bible=story_data.get("character_bible"),
        chapters=chapters if aspect_ratio != "9:16" else [],
        frames=frame_list
    )

    metadata = {
        "youtube_title": seo_pack["youtube_title"],
        "ab_titles": seo_pack["ab_titles"],
        "youtube_description": seo_pack["youtube_description"],
        "youtube_tags": seo_pack["youtube_tags"],
        "gemini_thumbnail_prompt": seo_pack["gemini_thumbnail_prompt"],
        "formatted_package": seo_pack["formatted_package"],
        "chapters": chapters,
        "aspect_ratio": aspect_ratio,
        "final_video_path": str(output_video_path),
        "total_duration_sec": round(current_time, 3)
    }

    meta_file = output_video_path.parent / f"{output_video_path.stem}_metadata.json"
    with open(meta_file, "w", encoding="utf-8") as f:
        json.dump(metadata, f, indent=2, ensure_ascii=False)

    print(f"\n[Assembler] SUCCESS! Final Video Rendered: {output_video_path.name}")
    print(f"[Assembler] YouTube Metadata Generated: {meta_file.name}")
    return metadata

def stitch_runs_into_omnibus(run_dirs: list, output_run_dir: Path, title: str = "WhimsyWand Bedtime Stories Compilation") -> dict:
    """
    Concatenates multiple completed episode runs into a single continuous YouTube compilation MP4.
    Automatically calculates continuous chapter markers with timestamps.
    """
    output_run_dir.mkdir(parents=True, exist_ok=True)
    concat_list = output_run_dir / "omnibus_concat.txt"
    lines = []
    chapters = []
    total_time = 0.0
    all_tags = set([
        "bedtime stories for kids", "cartoon for kids", "30 minutes bedtime story",
        "whimsywand tales", "disney pixar animation", "sleep story for toddlers",
        "kids animation", "soothing bedtime stories"
    ])

    for idx, r_path in enumerate(run_dirs):
        r_path = Path(r_path)
        v_path = r_path / "final_video.mp4"
        meta_file = r_path / "final_video_metadata.json"
        if not v_path.exists():
            continue

        run_title = r_path.name
        run_dur = 0.0
        if meta_file.exists():
            try:
                with open(meta_file, "r", encoding="utf-8") as f:
                    m = json.load(f)
                    run_title = m.get("youtube_title", run_title)
                    run_dur = m.get("total_duration_sec", 0.0)
                    for t in m.get("youtube_tags", []):
                        all_tags.add(t)
            except Exception:
                pass

        v_path = _ensure_stereo_44100(v_path, output_run_dir / "_stereo_staging")
        chapters.append(f"{format_chapter_time(total_time)} - Chapter {idx + 1}: {run_title.split('|')[0].strip()}")
        safe_path = str(v_path.resolve()).replace("\\", "/")
        lines.append(f"file '{safe_path}'")
        total_time += run_dur

    if not lines:
        raise ValueError("No valid final_video.mp4 found in the provided run directories.")

    with open(concat_list, "w", encoding="utf-8") as f:
        f.write("\n".join(lines))

    final_video = output_run_dir / "final_video.mp4"
    cmd = [
        "ffmpeg", "-y",
        "-f", "concat",
        "-safe", "0",
        "-i", str(concat_list),
        "-c:v", "copy",
        "-c:a", "aac",
        "-ar", "44100",
        "-ac", "2",
        "-b:a", "192k",
        "-movflags", "+faststart",
        str(final_video)
    ]
    proc = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    shutil.rmtree(output_run_dir / "_stereo_staging", ignore_errors=True)
    if proc.returncode != 0:
        raise RuntimeError(f"Omnibus concatenation failed: {proc.stderr}")

    description = (
        f"{title}\n\n"
        f"🌙 A soothing Bedtime Story compilation for toddlers and kids by WhimsyWand Tales (@WhimsyWandTales)!\n"
        f"Relax and drift off to magical sleep with Pip the Dragon, Fern the Fairy, Barnaby Bear, Luna the Cloud, and Benny Bunny.\n\n"
        f"⏱️ Chapters & Timestamps:\n" + "\n".join(chapters) + "\n\n"
        f"🔔 Subscribe to WhimsyWand Tales for weekly magical bedtime stories!\n\n"
        f"#BedtimeStory #KidsStories #BedtimeCompilation #ToddlerStories #CartoonForKids #WhimsyWandTales"
    )

    metadata = {
        "youtube_title": f"{title} | Bedtime Stories For Kids | Cartoon Animation",
        "youtube_description": description,
        "youtube_tags": list(all_tags),
        "chapters": chapters,
        "aspect_ratio": "16:9",
        "final_video_path": str(final_video),
        "total_duration_sec": round(total_time, 2)
    }

    with open(output_run_dir / "final_video_metadata.json", "w", encoding="utf-8") as f:
        json.dump(metadata, f, indent=2, ensure_ascii=False)

    return metadata


def stitch_chapter_files(
    chapter_video_paths: list,
    output_run_dir: Path,
    chapter_titles: list,
    title: str = "WhimsyWand Bedtime Stories 30-Minute Omnibus",
    all_story_packages: list = None
) -> dict:
    """
    Concatenates multiple chapter MP4 files located in the SAME run directory into final_video.mp4.
    Calculates accurate cumulative chapter markers and timestamps for YouTube.
    Guarantees everything stays inside the single run folder.
    """
    output_run_dir.mkdir(parents=True, exist_ok=True)
    concat_list = output_run_dir / "omnibus_concat.txt"
    lines = []
    chapters = []
    total_time = 0.0

    all_tags = set([
        "bedtime stories for kids", "cartoon for kids", "30 minutes bedtime story",
        "whimsywand tales", "disney pixar animation", "sleep story for toddlers",
        "kids animation", "soothing bedtime stories", "sleep cartoon", "fairy tale compilation"
    ])

    for idx, cp in enumerate(chapter_video_paths):
        cp = Path(cp)
        if not cp.exists():
            continue
        
        cmd_dur = ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "default=noprint_wrappers=1:nokey=1", str(cp)]
        try:
            dur = float(subprocess.check_output(cmd_dur).decode().strip())
        except Exception:
            dur = 60.0

        raw_c_title = chapter_titles[idx] if idx < len(chapter_titles) else f"Chapter {idx + 1}"
        if "welcome" in raw_c_title.lower():
            c_title = "Welcome & Tonight's Adventure"
        else:
            from modules.seo_engine import clean_concept_title
            c_title = clean_concept_title(raw_c_title, max_len=45)

        has_intro = bool(chapter_titles and "welcome" in chapter_titles[0].lower())
        if idx == 0 and has_intro:
            chapters.append(f"{format_chapter_time(total_time)} - {c_title}")
        elif has_intro:
            chapters.append(f"{format_chapter_time(total_time)} - Chapter {idx}: {c_title}")
        else:
            chapters.append(f"{format_chapter_time(total_time)} - Chapter {idx + 1}: {c_title}")
        cp = _ensure_stereo_44100(cp, output_run_dir / "_stereo_staging")
        safe_path = str(cp.resolve()).replace("\\", "/")
        lines.append(f"file '{safe_path}'")
        total_time += dur

    if not lines:
        raise ValueError("No valid chapter MP4 videos found to concatenate.")

    with open(concat_list, "w", encoding="utf-8") as f:
        f.write("\n".join(lines))

    final_video = output_run_dir / "final_video.mp4"
    cmd = [
        "ffmpeg", "-y",
        "-f", "concat",
        "-safe", "0",
        "-i", str(concat_list),
        "-c:v", "copy",
        "-c:a", "aac",
        "-ar", "44100",
        "-ac", "2",
        "-b:a", "192k",
        "-movflags", "+faststart",
        str(final_video)
    ]
    proc = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    shutil.rmtree(output_run_dir / "_stereo_staging", ignore_errors=True)
    if proc.returncode != 0:
        raise RuntimeError(f"Omnibus concatenation failed: {proc.stderr}")

    seo_pack = generate_seo_package(
        title=title,
        aspect_ratio="16:9",
        duration_sec=total_time,
        chapters=chapters,
        all_story_packages=all_story_packages
    )

    metadata = {
        "youtube_title": seo_pack["youtube_title"],
        "ab_titles": seo_pack["ab_titles"],
        "youtube_description": seo_pack["youtube_description"],
        "youtube_tags": seo_pack["youtube_tags"],
        "gemini_thumbnail_prompt": seo_pack["gemini_thumbnail_prompt"],
        "formatted_package": seo_pack["formatted_package"],
        "chapters": chapters,
        "aspect_ratio": "16:9",
        "final_video_path": str(final_video),
        "total_duration_sec": round(total_time, 2),
        "youtube_optimizations": {
            "faststart": True,
            "recommended_cards_time": format_chapter_time(max(0, total_time - 25)),
            "recommended_endscreen_time": format_chapter_time(max(0, total_time - 20))
        }
    }

    with open(output_run_dir / "final_video_metadata.json", "w", encoding="utf-8") as f:
        json.dump(metadata, f, indent=2, ensure_ascii=False)

    return metadata
