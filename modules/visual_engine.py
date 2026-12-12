import os
import sys
import gc
import re
import time
import threading
import torch
from pathlib import Path
from PIL import Image, ImageFilter, ImageEnhance

# Ensure root directory is in sys.path
BASE_DIR = Path(__file__).resolve().parent.parent
if str(BASE_DIR) not in sys.path:
    sys.path.insert(0, str(BASE_DIR))

from config import (
    SCENES_DIR,
    HF_TOKEN,
    SHORTS_WIDTH,
    SHORTS_HEIGHT,
    LONG_WIDTH,
    LONG_HEIGHT,
)

os.environ["HF_HUB_ENABLE_HF_TRANSFER"] = "0"
os.environ["HF_HUB_DISABLE_SYMLINKS_WARNING"] = "1"

MODEL_ID = "songkey/disney-pixar-cartoon-b"
VAE_ID = "stabilityai/sd-vae-ft-mse"

# Mutex lock to strictly prevent concurrent GPU diffusion runs on RTX 2050 (4GB VRAM)
gpu_render_lock = threading.Lock()

try:
    from modules.progress_tracker import tracker
except Exception:
    tracker = None

STYLE_PREFIX = "3D Disney Pixar film still, warm golden volumetric lighting, cozy depth of field"
STYLE_SUFFIX = "hyper-detailed fur texture, glossy expressive eyes, warm ambient glow, crisp focus"

NEGATIVE_PROMPT = (
    "watermark, signature, logo, text, words, letters, artist name, border, "
    "duplicate character, two heads, split screen, collage, ugly, deformed, "
    "blurry eyes, mutated hands, extra limbs, bad anatomy, extra ears, malformed paws, "
    "creepy, dark horror, grayscale, flat 2d, low contrast, muddy colors, cropped head, lowres, noisy"
)

_global_pipe = None


def _build_clip_safe_prompt(raw_prompt: str, aspect_ratio: str) -> str:
    """
    Constructs a concise, CLIP-77-safe Pixar prompt without truncating quality tags.
    Strips redundant style boilerplate if already in raw_prompt and enforces single portrait cue in 9:16.
    """
    cleaned = re.sub(
        r"\b(3D Disney Pixar( animation style)?|Disney Pixar|volumetric (studio )?lighting|clean render|vibrant colors|8k render|8k)\b",
        "",
        raw_prompt or "",
        flags=re.IGNORECASE,
    )
    cleaned = re.sub(r"[,\s]+", " ", cleaned).strip(" ,.")

    # Cap scene words strictly so STYLE_PREFIX + scene + STYLE_SUFFIX stay well below 75 CLIP tokens
    words = cleaned.split()
    if len(words) > 36:
        cleaned = " ".join(words[:36])

    framing = "portrait framing" if aspect_ratio == "9:16" else "cinematic framing"
    if cleaned:
        return f"{STYLE_PREFIX}, {framing}, {cleaned}, {STYLE_SUFFIX}"
    return f"{STYLE_PREFIX}, {framing}, cute glowing forest critter under starlight, {STYLE_SUFFIX}"


def get_pipeline():
    """
    Loads and caches DisneyPixarCartoon Type-B + sharper VAE-ft-MSE + DPM++ Karras + FreeU
    with ultra-safe RTX 2050 (4GB VRAM) memory slicing.
    """
    global _global_pipe
    if _global_pipe is not None:
        return _global_pipe

    print(f"\n[Visual Engine] Loading '{MODEL_ID}' + '{VAE_ID}' onto {torch.cuda.get_device_name(0)}...")
    start_load = time.time()

    from diffusers import StableDiffusionPipeline, AutoencoderKL, DPMSolverMultistepScheduler
    import safetensors.torch

    # Prevent Windows mmap access violation in safetensors.torch.load_file when RAM/pagefile is tight
    if not getattr(safetensors.torch, "_safe_patched", False):
        def _safe_load_file(filename, device="cpu"):
            result = {}
            with safetensors.torch.safe_open(filename, framework="pt", device=device) as f:
                for k in f.keys():
                    result[k] = f.get_tensor(k).clone()
            return result
        safetensors.torch.load_file = _safe_load_file
        safetensors.torch._safe_patched = True

    gc.collect()
    if torch.cuda.is_available():
        torch.cuda.empty_cache()

    vae = AutoencoderKL.from_pretrained(VAE_ID, torch_dtype=torch.float16, token=HF_TOKEN)
    pipe = StableDiffusionPipeline.from_pretrained(
        MODEL_ID,
        vae=vae,
        torch_dtype=torch.float16,
        safety_checker=None,
        token=HF_TOKEN,
        low_cpu_mem_usage=True,
    )
    pipe.scheduler = DPMSolverMultistepScheduler.from_config(
        pipe.scheduler.config,
        use_karras_sigmas=True,
        algorithm_type="dpmsolver++",
    )
    pipe.enable_attention_slicing()
    pipe.enable_vae_slicing()
    try:
        pipe.enable_freeu(s1=0.9, s2=0.2, b1=1.25, b2=1.35)
    except Exception:
        pass

    pipe.to("cuda")

    print(
        f"[Visual Engine] Model loaded in {time.time() - start_load:.2f}s! "
        f"(VRAM: {torch.cuda.memory_allocated() / 1024**2:.2f} MB)"
    )
    _global_pipe = pipe
    return _global_pipe


def free_gpu():
    """Completely releases model from GPU memory to free all VRAM for downstream modules."""
    global _global_pipe
    if _global_pipe is not None:
        del _global_pipe
        _global_pipe = None
    gc.collect()
    torch.cuda.empty_cache()
    if torch.cuda.is_available():
        try:
            torch.cuda.ipc_collect()
        except Exception:
            pass
    print(f"[Visual Engine] GPU Memory freed! Current VRAM: {torch.cuda.memory_allocated() / 1024**2:.2f} MB")


def generate_frame_image(
    frame_id: int,
    prompt: str,
    aspect_ratio: str = "9:16",
    seed: int = 42,
    output_dir: Path = None,
) -> Path:
    """
    Renders a sharp 3D Disney Pixar illustration inside safe SD1.5 proportions,
    trims edge margin to eliminate corner artifacts, and upscales via LANCZOS + micro-sharpening:
    - 9:16 Vertical Shorts: renders 512x768 -> crops 414x736 -> saves crisp 720x1280
    - 16:9 Widescreen Long: renders 768x464 -> crops 744x418 -> saves crisp 1280x720
    """
    if output_dir is None:
        output_dir = SCENES_DIR
    output_dir.mkdir(parents=True, exist_ok=True)

    output_path = output_dir / f"frame_{frame_id:02d}.jpg"
    if output_path.exists() and output_path.stat().st_size > 1024:
        alt_path = output_dir / f"scene_{frame_id}.jpg"
        if not alt_path.exists():
            import shutil
            shutil.copyfile(output_path, alt_path)
        print(f" -> Frame {frame_id:02d} already rendered on disk, skipping.")
        return output_path

    if aspect_ratio == "9:16":
        gen_w, gen_h = 512, 768
        crop_box = (49, 10, 463, 746)  # 414x736 exact 9:16, trims edge artifacts
        out_w, out_h = SHORTS_WIDTH, SHORTS_HEIGHT  # 720x1280
    else:
        gen_w, gen_h = 768, 464
        crop_box = (12, 16, 756, 434)  # 744x418 exact 16:9, trims corner margin artifacts
        out_w, out_h = LONG_WIDTH, LONG_HEIGHT  # 1280x720

    pipe = get_pipeline()
    generator = torch.Generator(device="cpu").manual_seed(seed)
    enhanced_prompt = _build_clip_safe_prompt(prompt, aspect_ratio)

    print(f" -> Rendering Frame {frame_id:02d} [{gen_w}x{gen_h} -> {out_w}x{out_h} {aspect_ratio}] (seed={seed})...")
    start_gen = time.time()

    image = pipe(
        prompt=enhanced_prompt,
        negative_prompt=NEGATIVE_PROMPT,
        width=gen_w,
        height=gen_h,
        num_inference_steps=26,
        guidance_scale=7.5,
        generator=generator,
    ).images[0]

    # Clean margin crop + HD LANCZOS upscale + subtle micro-contrast & color warmth boost
    image = image.crop(crop_box).resize((out_w, out_h), Image.Resampling.LANCZOS)
    image = image.filter(ImageFilter.UnsharpMask(radius=1.15, percent=60, threshold=2))
    image = ImageEnhance.Color(image).enhance(1.08)
    image = ImageEnhance.Contrast(image).enhance(1.05)

    gen_duration = time.time() - start_gen
    image.save(output_path, quality=96)

    alias_path = output_dir / f"scene_{frame_id}.jpg"
    if alias_path != output_path:
        image.save(alias_path, quality=96)

    print(f" -> Frame {frame_id:02d} rendered in {gen_duration:.2f}s! Saved to: {output_path.name}")
    return output_path


# Alias for backward compatibility
generate_scene_image = generate_frame_image


def generate_all_frame_images(
    frames: list,
    aspect_ratio: str = "9:16",
    master_seed: int = 42,
    auto_free_vram: bool = True,
    output_dir: Path = None,
    progress_callback=None,
) -> list:
    """
    Renders all frames in a story sequentially within RTX 2050 4GB VRAM limits, then wipes VRAM.
    """
    if output_dir is None:
        output_dir = SCENES_DIR
    output_dir.mkdir(parents=True, exist_ok=True)

    rendered_paths = []
    print(f"\n[Visual Engine] Generating {len(frames)} HD Pixar frames ({aspect_ratio}) with {MODEL_ID} + {VAE_ID}...")

    with gpu_render_lock:
        try:
            for idx, frame in enumerate(frames):
                fid = frame.get("frame_id", frame.get("scene_id", idx + 1))
                prompt = frame.get("visual_prompt", "")
                frame_seed = master_seed + (fid * 17)
                path = generate_frame_image(fid, prompt, aspect_ratio=aspect_ratio, seed=frame_seed, output_dir=output_dir)
                rendered_paths.append(path)

                if tracker:
                    tracker.update_frame(idx + 1, len(frames))
                if progress_callback:
                    try:
                        progress_callback(idx + 1, len(frames), path)
                    except Exception:
                        pass
        finally:
            if auto_free_vram:
                free_gpu()

    return rendered_paths


# Alias for backward compatibility
generate_all_scene_images = generate_all_frame_images


if __name__ == "__main__":
    print("Testing Upgraded Visual Engine (9:16 vertical test)...")
    test_dir = BASE_DIR / "output" / "evaluations"
    test_prompt = "single cute fluffy brown bear cub wearing tiny red backpack holding glowing golden acorn lantern in moonlit forest"
    out = generate_frame_image(1, test_prompt, aspect_ratio="9:16", seed=42, output_dir=test_dir)
    print(f"SUCCESS! Rendered crisp vertical frame at: {out}")
    free_gpu()
