import os
import sys
import json
import time
import random
import asyncio
import subprocess
from pathlib import Path
import edge_tts

# Ensure root directory is in sys.path
BASE_DIR = Path(__file__).resolve().parent.parent
if str(BASE_DIR) not in sys.path:
    sys.path.insert(0, str(BASE_DIR))

from config import AUDIO_DIR, VOICE_MAP

def get_voice_for_speaker(speaker: str, character_bible: dict = None, aspect_ratio: str = "16:9") -> tuple:
    """
    Resolves soothing, gentle, child-friendly voice and natural unhurried modulation.
    Eliminates shrill high-pitch shifts (+6Hz) and harsh adult baritone voices,
    with cozy bedtime cadence for 16:9 stories and natural warmth for 9:16 Shorts.
    """
    speaker_clean = speaker.strip().lower()
    is_short = (aspect_ratio == "9:16")

    narrator_rate = "-2%" if is_short else "-9%"
    child_rate = "-2%" if is_short else "-7%"
    animal_rate = "-3%" if is_short else "-8%"

    # Default soothing storybook narrator
    if speaker_clean in ("narrator", "storyteller", "narrative"):
        return VOICE_MAP.get("narrator", "en-US-AvaNeural"), narrator_rate, "+0Hz"

    # Check character bible mapping
    if character_bible and "characters" in character_bible:
        for char in character_bible["characters"]:
            if char.get("name", "").lower() == speaker_clean:
                vtype = char.get("voice_type", "child_male")
                if vtype in ("child_female", "animal_cute"):
                    return VOICE_MAP.get("child_female", "en-US-AnaNeural"), animal_rate, "-2Hz"
                elif vtype == "child_male":
                    return VOICE_MAP.get("child_male", "en-GB-MaisieNeural"), child_rate, "-1Hz"
                else:
                    return VOICE_MAP.get("narrator", "en-US-AvaNeural"), narrator_rate, "+0Hz"

    # Soft character fallback (all child/gentle voices, never shrill)
    if any(k in speaker_clean for k in ("pip", "dragon", "barnaby", "bear", "boy", "cub", "benny", "oliver", "owl", "sammy")):
        return VOICE_MAP.get("child_male", "en-GB-MaisieNeural"), child_rate, "-1Hz"
    else:
        return VOICE_MAP.get("child_female", "en-US-AnaNeural"), animal_rate, "-2Hz"

async def _synthesize_edge_once(text: str, voice: str, rate: str, pitch: str) -> tuple:
    """Executes one Edge-TTS WebSocket synthesis call and validates non-empty audio."""
    communicate = edge_tts.Communicate(text, voice, rate=rate, pitch=pitch, boundary="WordBoundary")
    word_timestamps = []
    audio_data = bytearray()

    async for chunk in communicate.stream():
        if chunk["type"] == "audio":
            audio_data.extend(chunk["data"])
        elif chunk["type"] == "WordBoundary":
            start_sec = chunk["offset"] / 10_000_000.0
            dur_sec = chunk["duration"] / 10_000_000.0
            word_timestamps.append({
                "word": chunk["text"],
                "start": round(start_sec, 3),
                "end": round(start_sec + dur_sec, 3)
            })

    if len(audio_data) < 256:
        raise RuntimeError(f"Empty audio payload ({len(audio_data)} bytes) from Edge-TTS voice '{voice}'")
    return audio_data, word_timestamps


def _offline_windows_tts(text: str, output_path: Path) -> tuple:
    """
    Emergency local Windows SAPI5 offline synthesis fallback so transient Edge-TTS 503 outages
    never abort a long multi-chapter omnibus midway.
    """
    temp_wav = output_path.with_suffix(".sapi_tmp.wav")
    clean_text = text.replace("'", "''").replace('"', ' ')
    ps_script = (
        "Add-Type -AssemblyName System.Speech; "
        "$s = New-Object System.Speech.Synthesis.SpeechSynthesizer; "
        "$s.Rate = -2; "
        f"$s.SetOutputToWaveFile('{str(temp_wav.resolve())}'); "
        f"$s.Speak('{clean_text}'); "
        "$s.Dispose();"
    )
    subprocess.run(
        ["powershell", "-NoProfile", "-Command", ps_script],
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        check=True,
    )
    subprocess.run(
        [
            "ffmpeg", "-y", "-i", str(temp_wav),
            "-af", "aformat=sample_rates=44100:channel_layouts=stereo",
            "-ar", "44100", "-ac", "2", "-c:a", "libmp3lame", "-b:a", "192k",
            str(output_path),
        ],
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        check=True,
    )
    if temp_wav.exists():
        temp_wav.unlink()

    cmd = ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "default=noprint_wrappers=1:nokey=1", str(output_path)]
    total_dur = float(subprocess.check_output(cmd).decode().strip())
    words = [w for w in text.split() if w]
    step = total_dur / max(1, len(words))
    word_timestamps = [
        {"word": w, "start": round(i * step, 3), "end": round((i + 0.9) * step, 3)}
        for i, w in enumerate(words)
    ]
    return total_dur, word_timestamps


async def generate_scene_voice(scene_id: int, text: str, voice: str, rate: str, pitch: str, output_path: Path) -> dict:
    """
    Generates high quality neural speech with exact word-level timing,
    exponential-backoff retries on transient Edge-TTS 503/network errors,
    alternate voice shard failover, and local SAPI5 offline last-resort resilience.
    """
    output_path.parent.mkdir(parents=True, exist_ok=True)
    retry_delays = [2.0, 4.0, 7.0, 11.0, 16.0, 22.0]
    fallback_voices = [voice, voice, voice, "en-US-AvaNeural", "en-US-JennyNeural", "en-US-AnaNeural"]

    last_err = None
    word_timestamps = []
    audio_data = None

    for attempt in range(len(retry_delays)):
        candidate_voice = fallback_voices[min(attempt, len(fallback_voices) - 1)]
        try:
            audio_data, word_timestamps = await _synthesize_edge_once(text, candidate_voice, rate, pitch)
            break
        except Exception as e:
            last_err = e
            wait_s = retry_delays[attempt] + random.uniform(0.2, 1.0)
            print(f" -> [TTS Retry {attempt + 1}/{len(retry_delays)}] Scene {scene_id} hit Edge-TTS error ({str(e)[:90]}). Retrying in {wait_s:.1f}s...")
            await asyncio.sleep(wait_s)

    if audio_data is not None:
        with open(output_path, "wb") as f:
            f.write(audio_data)
        try:
            cmd = ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "default=noprint_wrappers=1:nokey=1", str(output_path)]
            total_duration = float(subprocess.check_output(cmd).decode().strip())
        except Exception:
            total_duration = word_timestamps[-1]["end"] + 0.3 if word_timestamps else 3.0
    else:
        print(f" -> [TTS Offline Fallback] Edge-TTS failed after retries ({last_err}); using local Windows SAPI5 for Scene {scene_id}.")
        total_duration, word_timestamps = _offline_windows_tts(text, output_path)

    return {
        "scene_id": scene_id,
        "audio_path": str(output_path),
        "duration": round(total_duration, 3),
        "word_timestamps": word_timestamps
    }

def generate_all_scene_voices(
    scenes: list,
    character_bible: dict = None,
    output_audio_dir: Path = None,
    aspect_ratio: str = "16:9",
) -> list:
    """
    Generates consistent, soothing voice tracks and word timestamps for all scenes.
    """
    if output_audio_dir is None:
        output_audio_dir = AUDIO_DIR
    output_audio_dir.mkdir(parents=True, exist_ok=True)
    results = []

    async def _run_all():
        for idx, scene in enumerate(scenes):
            scene_id = scene.get("frame_id", scene.get("scene_id", idx + 1))
            dialogue = (scene.get("dialogue") or scene.get("text") or scene.get("narration") or scene.get("line") or "Sweet dreams, little hero.").strip()
            speaker = scene.get("speaker", "narrator")
            
            voice, rate, pitch = get_voice_for_speaker(speaker, character_bible, aspect_ratio=aspect_ratio)
            audio_file = output_audio_dir / f"frame_{scene_id:02d}_voice.mp3"
            
            print(f" -> Frame {scene_id:02d} [{speaker} -> {voice.split('-')[-1]}]: \"{dialogue[:40]}...\"")
            res = await generate_scene_voice(scene_id, dialogue, voice, rate, pitch, audio_file)
            res["frame_id"] = scene_id

            # Also create scene_X alias for backward compatibility
            alias_file = output_audio_dir / f"scene_{scene_id}_voice.mp3"
            if alias_file != audio_file and not alias_file.exists():
                import shutil
                shutil.copy(audio_file, alias_file)

            results.append(res)
            # Polite WebSocket pacing across large multi-chapter omnibuses to prevent Microsoft 503 throttling
            if idx + 1 < len(scenes):
                await asyncio.sleep(0.25)

    asyncio.run(_run_all())
    
    # Save metadata
    metadata_file = output_audio_dir / "voice_metadata.json"
    with open(metadata_file, "w", encoding="utf-8") as f:
        json.dump(results, f, indent=2, ensure_ascii=False)

    return results

if __name__ == "__main__":
    print("Testing Voice Consistency Engine...")
    bible = {
        "characters": [
            {"name": "Barnaby", "voice_type": "child_male"},
            {"name": "Squeaky", "voice_type": "animal_cute"},
            {"name": "Oliver", "voice_type": "old_wise"}
        ]
    }
    test_scenes = [
        {"scene_id": 1, "speaker": "narrator", "dialogue": "Once upon a time in the woods."},
        {"scene_id": 2, "speaker": "Barnaby", "dialogue": "I found a big jar of sweet honey!"},
        {"scene_id": 3, "speaker": "Squeaky", "dialogue": "Can you share some honey with me, Barnaby?"},
        {"scene_id": 4, "speaker": "Oliver", "dialogue": "Sharing with friends makes everyone happy."}
    ]
    voices = generate_all_scene_voices(test_scenes, character_bible=bible)
    print(f"SUCCESS: Generated {len(voices)} voice tracks with persistent character voices.")
