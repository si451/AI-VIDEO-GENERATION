import os
import sys
import json
import time
import re
from pathlib import Path
from datetime import datetime

# Ensure root directory is in sys.path
BASE_DIR = Path(__file__).resolve().parent
if str(BASE_DIR) not in sys.path:
    sys.path.insert(0, str(BASE_DIR))

# Ensure robust UTF-8 printing on Windows PowerShell
if sys.platform == "win32":
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
        sys.stderr.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass

from config import OUTPUT_DIR
from modules.tts_engine import generate_all_scene_voices
from modules.visual_engine import generate_all_frame_images, free_gpu
from modules.motion_engine import animate_all_frames
from modules.subtitle_engine import generate_styled_ass
from modules.audio_mixer import mix_story_audio
from modules.assembler import assemble_final_video, stitch_chapter_files
from modules.thumbnail_engine import generate_video_thumbnail
from modules.seo_engine import generate_seo_package
from modules.progress_tracker import tracker

RUNS_DIR = OUTPUT_DIR / "runs"

def run_milo_pipeline():
    # 1. Load manifest
    manifest_path = BASE_DIR / "milo_story_manifest.json"
    with open(manifest_path, "r", encoding="utf-8") as f:
        manifest = json.load(f)

    title = manifest["title"]
    chapters = manifest["chapters"]
    bible = manifest.get("character_bible", {})
    
    total_scenes = sum(len(c["scenes"]) for c in chapters)
    num_chapters = len(chapters)

    # 2. Setup run directory (reuse existing Milo run if present to resume seamlessly)
    RUNS_DIR.mkdir(parents=True, exist_ok=True)
    milo_runs = sorted(
        [d for d in RUNS_DIR.iterdir() if d.is_dir() and "Milo_the_Sleepy_Mouse" in d.name],
        key=lambda x: x.stat().st_mtime,
        reverse=True
    )
    if milo_runs:
        run_dir = milo_runs[0]
        print(f" -> Resuming existing Milo run: {run_dir.name}")
    else:
        existing_runs = [d for d in RUNS_DIR.iterdir() if d.is_dir() and d.name.startswith("run_")]
        run_num = len(existing_runs) + 1
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        run_name = f"run_{run_num:03d}_{timestamp}_Milo_the_Sleepy_Mouse"
        run_dir = RUNS_DIR / run_name

    scenes_dir = run_dir / "scenes"
    audio_dir = run_dir / "audio"
    chapters_dir = run_dir / "chapters"
    scenes_dir.mkdir(parents=True, exist_ok=True)
    audio_dir.mkdir(parents=True, exist_ok=True)
    chapters_dir.mkdir(parents=True, exist_ok=True)

    print("\n" + "="*75)
    print("   AI BEDTIME STUDIO: MILO THE SLEEPY MOUSE (25-MIN REPRODUCTION)")
    print(f"   Target: {num_chapters} Chapters | {total_scenes} Total Scenes | ~7.5s Pacing")
    print(f"   Run Directory: {run_dir.resolve()}")
    print("="*75)

    tracker.start_job(
        job_id=run_dir.name[:12],
        title="Milo the Sleepy Mouse (25 Min)",
        total_frames=total_scenes,
        aspect_ratio="16:9"
    )

    chapter_video_paths = []
    chapter_titles = []
    all_story_packages = []
    global_frame_idx = 0

    for ch_idx, ch in enumerate(chapters):
        ch_num = ch["chapter_num"]
        ch_title = ch["title"]
        chapter_titles.append(ch_title)
        raw_scenes = ch["scenes"]

        print(f"\n[{ch_num}/{num_chapters}] === CHAPTER {ch_num}: {ch_title} ({len(raw_scenes)} Scenes) ===")
        
        ch_frames = []
        for s_idx, sc in enumerate(raw_scenes):
            global_frame_idx += 1
            ch_frames.append({
                "frame_id": global_frame_idx,
                "speaker": "Narrator",
                "dialogue": sc["dialogue"],
                "visual_prompt": sc["prompt"],
                "camera_motion": sc.get("motion", "zoom_in_slow")
            })

        ch_story = {
            "title": ch_title,
            "theme": ch.get("theme", ""),
            "character_bible": bible,
            "frames": ch_frames
        }
        all_story_packages.append(ch_story)

        ch_video_path = chapters_dir / f"chapter_{ch_num:02d}_{re.sub(r'[^a-zA-Z0-9]+', '_', ch_title).strip('_')[:20]}.mp4"
        if ch_video_path.exists() and ch_video_path.stat().st_size > 102400:
            print(f" ✅ Chapter {ch_num} video already rendered on disk, skipping.")
            chapter_video_paths.append(ch_video_path)
            continue

        # STEP 1: Voice Synthesis
        tracker.update_stage(
            "voice",
            f"🎙️ Voices for Chapter {ch_num}/{num_chapters}",
            f"Synthesizing soothing narration ({ch_title})...",
            20 + int((ch_idx / num_chapters) * 15)
        )
        print(f" -> Generating Soothing Narration for {len(ch_frames)} scenes...")
        ch_voice_metadata = generate_all_scene_voices(
            ch_frames,
            character_bible=bible,
            output_audio_dir=audio_dir,
            aspect_ratio="16:9"
        )

        # STEP 2: 3D Disney/Pixar Image Synthesis
        tracker.update_stage(
            "visuals",
            f"🎨 Rendering 3D Visuals: Chapter {ch_num}/{num_chapters}",
            f"Generating {len(ch_frames)} unique Pixar scenes...",
            35 + int((ch_idx / num_chapters) * 25)
        )
        print(f" -> Rendering {len(ch_frames)} Unique 3D Disney/Pixar Illustrations...")
        ch_image_paths = generate_all_frame_images(
            ch_frames,
            aspect_ratio="16:9",
            output_dir=scenes_dir
        )
        free_gpu()

        # STEP 3: Smooth Pan/Zoom Motion Clips
        tracker.update_stage(
            "motion",
            f"🎬 Animating Chapter {ch_num}/{num_chapters}",
            f"Generating gentle camera motions...",
            60 + int((ch_idx / num_chapters) * 15)
        )
        print(f" -> Animating {len(ch_frames)} Scenes with Ken Burns Camera Motion...")
        ch_motion_clips = animate_all_frames(
            ch_frames,
            ch_voice_metadata,
            aspect_ratio="16:9",
            scenes_dir=scenes_dir
        )

        # STEP 4: Subtitles & Dialogue Track
        print(f" -> Generating ASS Karaoke Subtitles...")
        ch_ass_path = scenes_dir / f"chapter_{ch_num:02d}_subtitles.ass"
        generate_styled_ass(
            ch_frames,
            ch_voice_metadata,
            output_file=ch_ass_path,
            aspect_ratio="16:9"
        )

        # STEP 5: 44.1kHz Stereo Lullaby Audio Mix
        print(f" -> Mixing 44.1kHz Stereo Lullaby Background Track...")
        ch_audio_path = audio_dir / f"chapter_{ch_num:02d}_mixed.wav"
        mix_story_audio(
            scenes=ch_frames,
            voice_metadata=ch_voice_metadata,
            output_master_audio=ch_audio_path,
            audio_dir=audio_dir,
            aspect_ratio="16:9"
        )

        # STEP 6: Assemble Chapter Video
        print(f" -> Assembling Chapter MP4: {ch_video_path.name}...")
        assemble_final_video(
            story_data=ch_story,
            animated_clips=ch_motion_clips,
            master_audio_path=ch_audio_path,
            subtitles_ass_path=ch_ass_path,
            output_video_path=ch_video_path,
            scenes_dir=scenes_dir,
            aspect_ratio="16:9"
        )
        chapter_video_paths.append(ch_video_path)
        print(f" ✅ Chapter {ch_num} Complete: {ch_video_path.name}")

    # STEP 7: Master Stitch into 24-25 Minute Final Video
    print("\n" + "="*75)
    print("   STITCHING CHAPTERS INTO MASTER OMNIBUS FINAL_VIDEO.MP4")
    print("="*75)
    tracker.update_stage("mastering", "🎛️ Mastering Master Video", "Concatenating 5 chapters into seamless master video...", 90)

    stitched_result = stitch_chapter_files(
        chapter_video_paths=chapter_video_paths,
        output_run_dir=run_dir,
        chapter_titles=chapter_titles,
        title="Milo the Sleepy Mouse - Calming Bedtime Story for Kids",
        all_story_packages=all_story_packages
    )

    final_video = stitched_result.get("final_video_path", stitched_result.get("final_video"))
    total_duration = stitched_result.get("total_duration_sec", stitched_result.get("total_duration", 0.0))
    print(f" ✅ Master Video Assembled: {final_video}")
    print(f" ⏱️ Final Duration: {total_duration/60:.1f} minutes ({total_duration:.1f} seconds)")

    # STEP 8: High-CTR Thumbnail Generation
    tracker.update_stage("thumbnail", "🖼️ Generating High-CTR Thumbnail", "Synthesizing warm, golden cozy Milo thumbnail...", 95)
    thumb_path = generate_video_thumbnail(
        run_dir=run_dir,
        title="SLEEPY MOUSE",
        aspect_ratio="16:9",
        prompt="Milo the cute baby mouse cuddled warmly in bed with giant pink ears and cozy yellow quilt under soft lamp light, 3D Disney Pixar style"
    )
    free_gpu()

    # STEP 9: SEO Metadata Generation
    tracker.update_stage("seo", "🚀 Generating YouTube SEO Package", "Writing 3 A/B test titles, description, tags...", 98)
    seo_data = generate_seo_package(
        title="Milo the Sleepy Mouse - Calming Bedtime Story for Kids with Relaxing Music",
        aspect_ratio="16:9",
        duration_sec=total_duration,
        moral_lesson="No matter how far you explore, the love and comfort of home and family is the greatest bed of all.",
        character_bible=bible,
        chapters=chapter_titles,
        all_story_packages=all_story_packages
    )
    with open(run_dir / "youtube_seo_package.json", "w", encoding="utf-8") as f:
        json.dump(seo_data, f, indent=2, ensure_ascii=False)

    tracker.complete_job(
        reply=f"Milo the Sleepy Mouse ({total_duration/60:.1f} mins) completed successfully!",
        video_url=f"/output/runs/{run_dir.name}/final_video.mp4",
        run_dir=str(run_dir)
    )

    print("\n" + "="*75)
    print("   🎉 25-MINUTE PRODUCTION COMPLETE!")
    print(f"   Final Video: {final_video}")
    print(f"   Thumbnail: {thumb_path}")
    print(f"   Duration: {total_duration/60:.1f} minutes")
    print("="*75)
    return {
        "final_video": str(final_video),
        "thumbnail": str(thumb_path),
        "duration_min": total_duration / 60.0,
        "run_dir": str(run_dir)
    }

if __name__ == "__main__":
    run_milo_pipeline()
