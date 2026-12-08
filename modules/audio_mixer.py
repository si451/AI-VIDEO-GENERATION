import os
import sys
import subprocess
from pathlib import Path

# Ensure root directory is in sys.path
BASE_DIR = Path(__file__).resolve().parent.parent
if str(BASE_DIR) not in sys.path:
    sys.path.insert(0, str(BASE_DIR))

from config import AUDIO_DIR, ASSETS_DIR, FINAL_DIR
from modules.motion_engine import calculate_scene_duration

# Soothing bedtime voice mastering filter: removes rumble, rolls off harsh sibilance/tinny highs,
# gently warms lower-mids, levels volume softly, and guarantees centered 44.1kHz stereo.
SOOTHING_VOICE_FILTER = (
    "aformat=sample_rates=44100:channel_layouts=stereo,"
    "highpass=f=85,"
    "equalizer=f=240:width_type=h:width=180:g=1.8,"
    "equalizer=f=3200:width_type=h:width=1400:g=-3.0,"
    "lowpass=f=6800,"
    "acompressor=threshold=-20dB:ratio=2.4:attack=15:release=180:makeup=2dB"
)

def create_default_bgm(output_path: Path, duration_sec: float) -> Path:
    """
    Generates an authentic acoustic music-box and piano lullaby with real bell harmonics,
    gentle arpeggios, and warm decaying envelopes. Completely replaces raw electronic sine beeps!
    """
    output_path.parent.mkdir(parents=True, exist_ok=True)
    try:
        from modules.lullaby_generator import create_soothing_bedtime_lullaby
        create_soothing_bedtime_lullaby(output_path, duration_sec=duration_sec)
        return output_path
    except Exception as e:
        # Fallback to soft filtered multi-chord if numpy/scipy fails
        cmd = [
            "ffmpeg", "-y",
            "-f", "lavfi", "-i", f"sine=frequency=261.63:duration={duration_sec}",  # C4
            "-f", "lavfi", "-i", f"sine=frequency=329.63:duration={duration_sec}",  # E4
            "-f", "lavfi", "-i", f"sine=frequency=392.00:duration={duration_sec}",  # G4
            "-filter_complex",
            f"[0:a][1:a][2:a]amix=inputs=3:dropout_transition=0,volume=0.08,lowpass=f=600,afade=t=in:ss=0:d=3,afade=t=out:st={max(duration_sec-4, 0)}:d=4[aout]",
            "-map", "[aout]",
            "-c:a", "libmp3lame",
            str(output_path)
        ]
        subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, check=True)
        return output_path

def build_scene_dialogue_track(
    scenes: list,
    voice_metadata: list,
    output_path: Path,
    audio_dir: Path = None,
    min_duration_sec: float = 0.0,
    aspect_ratio: str = "16:9",
) -> Path:
    """
    Concatenates individual scene voice tracks into a continuous 44.1kHz stereo dialogue track
    with padding between scenes matching video clips and subtitles exactly.
    """
    if audio_dir is None:
        audio_dir = AUDIO_DIR
    output_path.parent.mkdir(parents=True, exist_ok=True)
    meta_map = {m.get("frame_id", m.get("scene_id", i+1)): m for i, m in enumerate(voice_metadata)}

    inputs = []
    filter_parts = []
    count = 0

    for idx, scene in enumerate(scenes):
        scene_id = scene.get("frame_id", scene.get("scene_id", idx + 1))
        voice_file = audio_dir / f"frame_{scene_id:02d}_voice.mp3"
        if not voice_file.exists():
            voice_file = audio_dir / f"scene_{scene_id}_voice.mp3"
        if not voice_file.exists():
            voice_file = audio_dir / f"scene_{scene_id}.mp3"
        if voice_file.exists():
            inputs.extend(["-i", str(voice_file.resolve())])
            v_meta = meta_map.get(scene_id, {})
            voice_dur = v_meta.get("duration", 3.0)
            target_dur = calculate_scene_duration(voice_dur, min_duration_sec, aspect_ratio=aspect_ratio)
            if target_dur > voice_dur:
                filter_parts.append(
                    f"[{count}:a]aformat=sample_rates=44100:channel_layouts=stereo,"
                    f"apad=whole_dur={target_dur:.3f}[a{count}];"
                )
            else:
                filter_parts.append(
                    f"[{count}:a]aformat=sample_rates=44100:channel_layouts=stereo[a{count}];"
                )
            count += 1

    if count == 0:
        raise RuntimeError("No scene voice files found to concatenate!")

    concat_tags = "".join(f"[a{i}]" for i in range(count))
    filter_expr = "".join(filter_parts) + f"{concat_tags}concat=n={count}:v=0:a=1[aout]"
    cmd = [
        "ffmpeg", "-y"
    ] + inputs + [
        "-filter_complex", filter_expr,
        "-map", "[aout]",
        "-ar", "44100",
        "-ac", "2",
        "-c:a", "libmp3lame",
        "-b:a", "192k",
        str(output_path)
    ]
    subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, check=True)
    return output_path

def mix_story_audio(
    scenes: list,
    voice_metadata: list,
    output_master_audio: Path,
    bgm_path: Path = None,
    audio_dir: Path = None,
    min_duration_sec: float = 0.0,
    aspect_ratio: str = "16:9",
) -> Path:
    """
    Assembles centered 44.1kHz stereo voice tracks with soothing warmth EQ,
    blends balanced warm stereo lullaby BGM with smooth dynamic audio ducking,
    and produces the final 44.1kHz stereo master audio track.
    """
    if audio_dir is None:
        audio_dir = AUDIO_DIR
    output_master_audio.parent.mkdir(parents=True, exist_ok=True)

    # 1. Build continuous stereo voice track inside the isolated run audio directory
    voice_track = audio_dir / "combined_voices.mp3"
    build_scene_dialogue_track(
        scenes,
        voice_metadata,
        voice_track,
        audio_dir=audio_dir,
        min_duration_sec=min_duration_sec,
        aspect_ratio=aspect_ratio,
    )

    # Probe exact duration of combined voice track
    probe_cmd = ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "default=noprint_wrappers=1:nokey=1", str(voice_track)]
    total_duration = float(subprocess.check_output(probe_cmd).decode().strip())

    # 2. Select or generate BGM matching the exact duration
    if bgm_path is None or not Path(bgm_path).exists():
        custom_bgm_files = list((ASSETS_DIR / "bgm").glob("*.mp3")) + list((ASSETS_DIR / "bgm").glob("*.wav"))
        if custom_bgm_files:
            bgm_track = custom_bgm_files[0]
        else:
            bgm_track = audio_dir / "bgm.mp3"
            create_default_bgm(bgm_track, total_duration + 3.0)
    else:
        bgm_track = Path(bgm_path)

    print(f"\n[Audio Mixer] Mixing Soothing 44.1kHz Stereo Voice + Warm Lullaby BGM ({total_duration:.1f}s)...")

    # 3. Dynamic Sidechain Compression (Smooth Ducking) in strict 44.1kHz True Stereo
    cmd = [
        "ffmpeg", "-y",
        "-stream_loop", "-1",
        "-i", str(bgm_track),
        "-i", str(voice_track),
        "-filter_complex",
        f"[0:a]aformat=sample_rates=44100:channel_layouts=stereo,lowpass=f=1550,volume=0.20[bgm];"
        f"[1:a]{SOOTHING_VOICE_FILTER}[voice_proc];"
        f"[voice_proc]asplit=2[sc][voice];"
        f"[bgm][sc]sidechaincompress=threshold=0.06:ratio=4:attack=80:release=450[ducked_bgm];"
        f"[voice][ducked_bgm]amix=inputs=2:duration=first:dropout_transition=0:normalize=0,"
        f"aformat=sample_rates=44100:channel_layouts=stereo,alimiter=limit=0.89[aout]",
        "-map", "[aout]",
        "-t", f"{total_duration:.3f}",
        "-ar", "44100",
        "-ac", "2",
        "-c:a", "libmp3lame",
        "-q:a", "2",
        str(output_master_audio)
    ]

    proc = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    if proc.returncode != 0:
        fallback_cmd = [
            "ffmpeg", "-y",
            "-stream_loop", "-1",
            "-i", str(bgm_track),
            "-i", str(voice_track),
            "-filter_complex",
            f"[0:a]aformat=sample_rates=44100:channel_layouts=stereo,lowpass=f=1550,volume=0.14[bgm];"
            f"[1:a]{SOOTHING_VOICE_FILTER}[voice];"
            f"[voice][bgm]amix=inputs=2:duration=first:dropout_transition=0:normalize=0,"
            f"aformat=sample_rates=44100:channel_layouts=stereo,alimiter=limit=0.89[aout]",
            "-map", "[aout]",
            "-t", f"{total_duration:.3f}",
            "-ar", "44100",
            "-ac", "2",
            "-c:a", "libmp3lame",
            "-q:a", "2",
            str(output_master_audio)
        ]
        subprocess.run(fallback_cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, check=True)

    print(f"[Audio Mixer] Master audio track created: {output_master_audio.name}")
    return output_master_audio

if __name__ == "__main__":
    print("Testing Audio Mixer Engine...")
    test_scenes = [{"scene_id": 1}, {"scene_id": 2}, {"scene_id": 3}]
    meta_file = AUDIO_DIR / "voice_metadata.json"
    if meta_file.exists():
        import json
        with open(meta_file, "r") as f:
            test_meta = json.load(f)
        out_master = FINAL_DIR / "test_master_audio.mp3"
        mix_story_audio(test_scenes, test_meta, out_master)
        print(f"SUCCESS! Master audio saved to: {out_master}")
    else:
        print("Run tts_engine.py first to create voice metadata.")
