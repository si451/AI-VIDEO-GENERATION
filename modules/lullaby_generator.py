import os
import subprocess
from pathlib import Path
import numpy as np
import scipy.io.wavfile as wavfile

# Warm C-Major / F-Major Bedtime Register (low-mid frequencies, zero harsh highs)
NOTES = {
    "C3": 130.81, "D3": 146.83, "E3": 164.81, "F3": 174.61, "G3": 196.00, "A3": 220.00, "B3": 246.94,
    "C4": 261.63, "D4": 293.66, "E4": 329.63, "F4": 349.23, "G4": 392.00, "A4": 440.00, "B4": 493.88,
    "C5": 523.25, "D5": 587.33, "E5": 659.25,
}


def synthesize_felt_piano_note(freq: float, duration_sec: float, sample_rate: int = 44100, amplitude: float = 0.25) -> np.ndarray:
    """
    Synthesizes a soft, warm felt-piano note using strictly natural integer harmonics.
    Eliminates all metallic/inharmonic bell partials (no 2.76x/5.40x ringing) and
    uses a cushioned 35ms hammer attack with smooth exponential warmth.
    """
    num_samples = max(1, int(round(duration_sec * sample_rate)))
    t = np.linspace(0, duration_sec, num_samples, endpoint=False)

    # Smooth cushioned hammer attack + gentle release
    attack_len = min(int(0.035 * sample_rate), max(1, num_samples // 4))
    attack_env = 0.5 * (1.0 - np.cos(np.pi * np.linspace(0.0, 1.0, attack_len)))
    decay_env = np.exp(-2.1 * t)

    # Gentle release tail over last 120ms to prevent loop clicks
    release_len = min(int(0.12 * sample_rate), max(1, num_samples // 4))
    envelope = decay_env.copy()
    envelope[:attack_len] *= attack_env
    envelope[-release_len:] *= np.linspace(1.0, 0.0, release_len)

    # Strictly natural harmonic overtones with progressively faster upper decay
    fundamental = np.sin(2.0 * np.pi * freq * t)
    second_harm = 0.20 * np.sin(2.0 * np.pi * (2.0 * freq) * t) * np.exp(-3.8 * t)
    third_harm = 0.04 * np.sin(2.0 * np.pi * (3.0 * freq) * t) * np.exp(-7.5 * t)

    wave = (fundamental + second_harm + third_harm) * envelope
    return (wave * amplitude).astype(np.float64)


# Backward-compatible alias if any external script imports old symbol
synthesize_music_box_note = synthesize_felt_piano_note


def _synthesize_warm_pad(freqs: list, duration_sec: float, sample_rate: int = 44100, amplitude: float = 0.085):
    """Creates a lush stereo warm string/pad chord without sharp transients."""
    num_samples = max(1, int(round(duration_sec * sample_rate)))
    t = np.linspace(0, duration_sec, num_samples, endpoint=False)

    fade_samples = min(int(0.45 * sample_rate), max(1, num_samples // 3))
    env = np.ones(num_samples, dtype=np.float64)
    env[:fade_samples] = 0.5 * (1.0 - np.cos(np.pi * np.linspace(0.0, 1.0, fade_samples)))
    env[-fade_samples:] = 0.5 * (1.0 + np.cos(np.pi * np.linspace(0.0, 1.0, fade_samples)))

    left = np.zeros(num_samples, dtype=np.float64)
    right = np.zeros(num_samples, dtype=np.float64)

    for idx, f in enumerate(freqs):
        # Gentle stereo micro-chorus (+/- 0.35 Hz) so pad breathes across both headphones evenly
        detune = 0.35 if idx % 2 == 0 else -0.35
        l_osc = np.sin(2.0 * np.pi * (f - detune * 0.5) * t) + 0.14 * np.sin(2.0 * np.pi * (2.0 * f) * t)
        r_osc = np.sin(2.0 * np.pi * (f + detune * 0.5) * t) + 0.14 * np.sin(2.0 * np.pi * (2.0 * f) * t)
        left += l_osc
        right += r_osc

    norm = max(len(freqs), 1)
    return (left / norm) * env * amplitude, (right / norm) * env * amplitude


def create_soothing_bedtime_lullaby(output_path: Path, duration_sec: float = 48.0) -> Path:
    """
    Composes a 44.1kHz True-Stereo warm felt-piano + gentle string pad lullaby.
    Specifically tuned for children's sleep comfort:
    - Zero harsh bells or creepy inharmonic ringing partials
    - Perfectly balanced L/R stereo field for headphones
    - Low-passed warmth (< 1.6 kHz) so voiceover stays crystal-clear on top
    """
    sample_rate = 44100
    beat_sec = 0.75  # 80 BPM dreamy slow cradle tempo
    bar_sec = beat_sec * 4  # 3.0s per bar

    # 8-bar (24.0s) soothing major-7 / add9 lullaby cycle -> seamless loop
    # Tuple format: (pad_chord_notes, arpeggio_and_melody_events_with_offset_beats)
    cycle_bars = [
        (["C3", "G3", "E4"], [(0.0, "C4", 1.8, 0.16), (0.0, "E4", 2.0, 0.22), (1.0, "G4", 1.8, 0.18), (2.0, "C5", 2.2, 0.21), (3.0, "G4", 1.5, 0.15)]),
        (["B3", "G3", "D4"], [(0.0, "G3", 1.8, 0.15), (0.0, "D4", 2.0, 0.20), (1.0, "G4", 1.8, 0.18), (2.0, "B4", 2.2, 0.20), (3.0, "A4", 1.5, 0.16)]),
        (["A3", "E4", "C4"], [(0.0, "A3", 2.0, 0.16), (0.0, "E4", 2.2, 0.21), (1.0, "C4", 1.8, 0.16), (2.0, "G4", 2.2, 0.19), (3.0, "E4", 1.5, 0.16)]),
        (["F3", "C4", "A4"], [(0.0, "F3", 2.0, 0.16), (0.0, "A4", 2.4, 0.21), (1.5, "G4", 1.8, 0.18), (2.5, "E4", 2.0, 0.17)]),
        (["D3", "A3", "F4"], [(0.0, "D3", 2.0, 0.15), (0.0, "F4", 2.2, 0.20), (1.0, "A4", 1.8, 0.18), (2.0, "C5", 2.0, 0.19), (3.0, "A4", 1.5, 0.16)]),
        (["G3", "D4", "C4"], [(0.0, "G3", 2.0, 0.15), (0.0, "D4", 2.0, 0.19), (1.0, "E4", 1.8, 0.17), (2.0, "G4", 2.2, 0.20), (3.0, "D4", 1.5, 0.15)]),
        (["F3", "C4", "E4"], [(0.0, "F3", 2.0, 0.15), (0.0, "A4", 2.0, 0.19), (1.0, "G4", 1.8, 0.18), (2.0, "E4", 2.0, 0.18), (3.0, "D4", 1.5, 0.15)]),
        (["C3", "G3", "E4"], [(0.0, "C3", 2.5, 0.16), (0.0, "E4", 2.6, 0.21), (1.0, "G4", 2.2, 0.18), (2.0, "C4", 2.8, 0.18)]),
    ]

    cycle_sec = len(cycle_bars) * bar_sec  # 24.0s exact seamless cycle
    total_cycles = max(1, int(np.ceil(duration_sec / cycle_sec)))
    render_sec = total_cycles * cycle_sec
    total_samples = int(round(render_sec * sample_rate))

    left_buf = np.zeros(total_samples, dtype=np.float64)
    right_buf = np.zeros(total_samples, dtype=np.float64)

    for cyc in range(total_cycles):
        cyc_offset_sec = cyc * cycle_sec
        for bar_idx, (pad_notes, events) in enumerate(cycle_bars):
            bar_start_sec = cyc_offset_sec + bar_idx * bar_sec
            pad_start_idx = int(round(bar_start_sec * sample_rate))

            # Add warm stereo pad across the bar
            pad_freqs = [NOTES[n] for n in pad_notes if n in NOTES]
            pad_l, pad_r = _synthesize_warm_pad(pad_freqs, bar_sec + 0.15, sample_rate=sample_rate, amplitude=0.11)
            pad_end_idx = min(pad_start_idx + len(pad_l), total_samples)
            seg_len = pad_end_idx - pad_start_idx
            if seg_len > 0:
                left_buf[pad_start_idx:pad_end_idx] += pad_l[:seg_len]
                right_buf[pad_start_idx:pad_end_idx] += pad_r[:seg_len]

            # Add gentle felt-piano melody/arpeggio notes with mild symmetric stereo width
            for note_idx, (beat_off, note_name, dur_beats, amp) in enumerate(events):
                if note_name not in NOTES:
                    continue
                note_sec = dur_beats * beat_sec
                note_wave = synthesize_felt_piano_note(NOTES[note_name], note_sec, sample_rate=sample_rate, amplitude=amp)
                start_idx = int(round((bar_start_sec + beat_off * beat_sec) * sample_rate))
                end_idx = min(start_idx + len(note_wave), total_samples)
                nlen = end_idx - start_idx
                if nlen > 0:
                    # Subtle pan alternating cleanly around center (60/40) so both ears hear every note
                    pan = 0.56 if (note_idx % 2 == 0) else 0.44
                    left_buf[start_idx:end_idx] += note_wave[:nlen] * pan * 1.4
                    right_buf[start_idx:end_idx] += note_wave[:nlen] * (1.0 - pan) * 1.4

    # Trim to requested duration_sec with gentle loop-safe fades
    target_samples = min(total_samples, max(sample_rate, int(round(duration_sec * sample_rate))))
    left_buf = left_buf[:target_samples]
    right_buf = right_buf[:target_samples]

    # Gentle stereo diffuser (soft warm delay reflection across channels for cradle hall depth)
    delay_samples = int(0.018 * sample_rate)
    if target_samples > delay_samples:
        l_wet = np.zeros_like(left_buf)
        r_wet = np.zeros_like(right_buf)
        l_wet[delay_samples:] = right_buf[:-delay_samples] * 0.16
        r_wet[delay_samples:] = left_buf[:-delay_samples] * 0.16
        left_buf = left_buf + l_wet
        right_buf = right_buf + r_wet

    # Smooth fade in (1.0s) & fade out (1.5s)
    fade_in_n = min(int(1.0 * sample_rate), target_samples // 6)
    fade_out_n = min(int(1.5 * sample_rate), target_samples // 6)
    if fade_in_n > 0:
        fin = np.linspace(0.0, 1.0, fade_in_n)
        left_buf[:fade_in_n] *= fin
        right_buf[:fade_in_n] *= fin
    if fade_out_n > 0:
        fout = np.linspace(1.0, 0.0, fade_out_n)
        left_buf[-fade_out_n:] *= fout
        right_buf[-fade_out_n:] *= fout

    # Safe headroom normalization (peak = 0.42 -> warm non-fatiguing headroom)
    peak = max(float(np.max(np.abs(left_buf))), float(np.max(np.abs(right_buf))), 1e-6)
    scale = 0.42 / peak
    stereo = np.stack([left_buf * scale, right_buf * scale], axis=-1)
    audio_int16 = np.clip(stereo * 32767.0, -32768, 32767).astype(np.int16)

    output_path.parent.mkdir(parents=True, exist_ok=True)
    temp_wav = output_path.with_suffix(".tmp_lullaby.wav")
    wavfile.write(str(temp_wav), sample_rate, audio_int16)

    # Apply analog-style warm lowpass + stereo normalization into 44.1kHz Stereo MP3
    cmd = [
        "ffmpeg", "-y",
        "-i", str(temp_wav),
        "-af", "lowpass=f=1550,equalizer=f=320:width_type=h:width=220:g=2.5,aformat=sample_rates=44100:channel_layouts=stereo",
        "-ar", "44100",
        "-ac", "2",
        "-c:a", "libmp3lame",
        "-b:a", "192k",
        str(output_path),
    ]
    subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, check=True)
    if temp_wav.exists():
        temp_wav.unlink()

    return output_path


if __name__ == "__main__":
    out_file = Path(__file__).resolve().parent.parent / "assets" / "bgm" / "bedtime_music_box_lullaby.mp3"
    create_soothing_bedtime_lullaby(out_file, duration_sec=48.0)
    print(f"Generated warm 44.1kHz stereo felt-piano lullaby at: {out_file}")
