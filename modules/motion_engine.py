import os
import sys
import subprocess
from pathlib import Path

# Ensure root directory is in sys.path
BASE_DIR = Path(__file__).resolve().parent.parent
if str(BASE_DIR) not in sys.path:
    sys.path.insert(0, str(BASE_DIR))

from config import (
    SCENES_DIR,
    VIDEO_FPS,
    SHORTS_WIDTH,
    SHORTS_HEIGHT,
    LONG_WIDTH,
    LONG_HEIGHT
)

def calculate_scene_duration(
    voice_dur: float,
    min_duration_sec: float = 0.0,
    aspect_ratio: str = "16:9",
) -> float:
    """
    Ensures synchronized, natural pacing across video, subtitles, and dialogue tracks:
    - 9:16 Shorts use a crisp 0.45s gap so every Short stays tightly engaging & < 60s.
    - 16:9 Bedtime Stories use a gentle 1.25s soothing lullaby breath (capped at +1.8s).
    """
    if aspect_ratio == "9:16":
        post_pause = 0.45
        max_pad = 0.65
    else:
        post_pause = 1.25
        max_pad = 1.80

    if min_duration_sec > 0:
        return round(min(max(voice_dur + post_pause, min_duration_sec), voice_dur + max_pad), 3)
    return round(voice_dur + post_pause, 3)

def build_smooth_motion_filter(
    motion_type: str,
    duration_sec: float,
    aspect_ratio: str = "9:16",
    fps: int = 30
) -> str:
    """
    Constructs cinematic, 100% jitter-free FFmpeg camera motion filters.
    Operates on a high-resolution 2.5K canvas to eliminate subpixel rounding jitter,
    guaranteeing visible, butter-smooth camera movement with zero shaking.
    """
    total_frames = max(int(round(duration_sec * fps)), 30)
    
    if aspect_ratio == "9:16":
        out_w, out_h = SHORTS_WIDTH, SHORTS_HEIGHT      # 720x1280
        scale_w, scale_h = 1440, 2560                   # 2.5K vertical canvas for zero jitter
    else:
        out_w, out_h = LONG_WIDTH, LONG_HEIGHT          # 1280x720
        scale_w, scale_h = 2560, 1440                   # 2.5K horizontal canvas for zero jitter

    # Perceptible, gentle cinematic drift step per frame (total zoom range: 1.0 to 1.25)
    zoom_step = round(0.25 / max(total_frames, 1), 6)

    clean_motion = (motion_type or "zoom_in_slow").lower()

    if clean_motion in ["zoom_in_slow", "zoom_in", "push_in"]:
        # Silky smooth slow push-in towards character center
        filter_str = (
            f"scale={scale_w}:{scale_h}:force_original_aspect_ratio=increase,"
            f"crop={scale_w}:{scale_h},"
            f"zoompan=z='min(zoom+{zoom_step},1.25)':d={total_frames}:x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':s={out_w}x{out_h}:fps={fps}"
        )
    elif clean_motion in ["zoom_out_slow", "zoom_out", "pull_out", "reveal"]:
        # Silky smooth gentle reveal pull-back
        filter_str = (
            f"scale={scale_w}:{scale_h}:force_original_aspect_ratio=increase,"
            f"crop={scale_w}:{scale_h},"
            f"zoompan=z='if(lte(on,1),1.25,max(1.001,zoom-{zoom_step}))':d={total_frames}:x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':s={out_w}x{out_h}:fps={fps}"
        )
    elif clean_motion in ["pan_right", "drift_right"]:
        # Smooth horizontal drift to the right
        filter_str = (
            f"scale={scale_w}:{scale_h}:force_original_aspect_ratio=increase,"
            f"crop={scale_w}:{scale_h},"
            f"zoompan=z='1.15':d={total_frames}:x='min(on*(iw-iw/zoom)/{total_frames},iw-iw/zoom)':y='ih/2-(ih/zoom/2)':s={out_w}x{out_h}:fps={fps}"
        )
    elif clean_motion in ["pan_left", "drift_left"]:
        # Smooth horizontal drift to the left
        filter_str = (
            f"scale={scale_w}:{scale_h}:force_original_aspect_ratio=increase,"
            f"crop={scale_w}:{scale_h},"
            f"zoompan=z='1.15':d={total_frames}:x='max(iw-iw/zoom-on*(iw-iw/zoom)/{total_frames},0)':y='ih/2-(ih/zoom/2)':s={out_w}x{out_h}:fps={fps}"
        )
    elif clean_motion in ["steady", "static", "still", "focus"]:
        # Motionless cinematic frame with gentle static framing
        filter_str = (
            f"scale={scale_w}:{scale_h}:force_original_aspect_ratio=increase,"
            f"crop={scale_w}:{scale_h},"
            f"zoompan=z='1.05':d={total_frames}:x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':s={out_w}x{out_h}:fps={fps}"
        )
    else:
        # Default gentle zoom in
        filter_str = (
            f"scale={scale_w}:{scale_h}:force_original_aspect_ratio=increase,"
            f"crop={scale_w}:{scale_h},"
            f"zoompan=z='min(zoom+{zoom_step},1.25)':d={total_frames}:x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':s={out_w}x{out_h}:fps={fps}"
        )

    return filter_str

# Alias for backward compatibility
build_zoompan_filter = build_smooth_motion_filter

def animate_frame_image(
    image_path: Path,
    output_path: Path,
    duration_sec: float,
    motion_type: str = "zoom_in_slow",
    aspect_ratio: str = "9:16"
) -> Path:
    """
    Converts a static illustration into a dynamic 30fps clip using GPU-accelerated NVENC.
    Feeds image directly to zoompan to produce continuous smooth camera zoom/pan.
    """
    if output_path.exists() and output_path.stat().st_size > 1024:
        print(f" -> Clip {output_path.name} already exists, skipping animation.")
        return output_path

    filter_expr = build_smooth_motion_filter(motion_type, duration_sec, aspect_ratio=aspect_ratio, fps=VIDEO_FPS)

    cmd = [
        "ffmpeg", "-y",
        "-i", str(image_path),
        "-vf", filter_expr,
        "-t", f"{duration_sec:.3f}",
        "-c:v", "h264_nvenc",
        "-preset", "p6",      # Pristine video quality preset
        "-cq", "18",          # High fidelity, low compression artifacts
        "-pix_fmt", "yuv420p",
        str(output_path)
    ]

    proc = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    if proc.returncode != 0:
        # Fallback to software libx264 if NVENC is busy
        cmd[cmd.index("h264_nvenc")] = "libx264"
        cmd[cmd.index("-preset") + 1] = "medium"
        cmd[cmd.index("-cq")] = "-crf"
        proc = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
        if proc.returncode != 0:
            raise RuntimeError(f"FFmpeg motion generation failed: {proc.stderr}")

    return output_path

# Alias for backward compatibility
animate_scene_image = animate_frame_image

def animate_all_frames(
    frames: list,
    voice_metadata: list,
    aspect_ratio: str = "9:16",
    scenes_dir: Path = None,
    min_duration_sec: float = 0.0
) -> list:
    """
    Animates all frame images matching each frame's spoken audio duration with natural lullaby pacing.
    """
    if scenes_dir is None:
        scenes_dir = SCENES_DIR
    animated_clips = []
    print(f"\n[Motion Engine] Animating {len(frames)} frames ({aspect_ratio}, visible smooth motion, NVENC 30fps)...")

    # Map durations from voice metadata
    dur_map = {}
    for v in voice_metadata:
        fid = v.get("frame_id", v.get("scene_id", 1))
        dur_map[fid] = max(v["duration"], 1.5)

    for idx, frame in enumerate(frames):
        fid = frame.get("frame_id", frame.get("scene_id", idx + 1))
        motion = frame.get("camera_motion", "zoom_in_slow")
        voice_dur = dur_map.get(fid, 3.0)
        dur = calculate_scene_duration(voice_dur, min_duration_sec, aspect_ratio=aspect_ratio)

        # Look for frame_01.jpg or scene_1.jpg
        img_path = scenes_dir / f"frame_{fid:02d}.jpg"
        if not img_path.exists():
            img_path = scenes_dir / f"scene_{fid}.jpg"

        clip_path = scenes_dir / f"frame_{fid:02d}_clip.mp4"

        print(f" -> Animating Frame {fid:02d} ({motion}, {dur:.2f}s, {aspect_ratio})...")
        animate_frame_image(img_path, clip_path, duration_sec=dur, motion_type=motion, aspect_ratio=aspect_ratio)
        animated_clips.append(clip_path)

    return animated_clips

# Alias for backward compatibility
animate_all_scenes = animate_all_frames
