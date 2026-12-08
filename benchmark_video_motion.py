import os
import sys
import time
from pathlib import Path
import torch
from huggingface_hub import hf_hub_download
from safetensors.torch import load_file
from diffusers import AnimateDiffPipeline, MotionAdapter, EulerDiscreteScheduler
from diffusers.utils import export_to_video

def main():
    print("=" * 60)
    print("ANIMATEDIFF-LIGHTNING BENCHMARK (RTX 2050 4GB)")
    print("=" * 60)

    device = "cuda" if torch.cuda.is_available() else "cpu"
    print(f"Device: {device}")
    if device == "cuda":
        print(f"GPU: {torch.cuda.get_device_name(0)}")
        print(f"Total VRAM: {torch.cuda.get_device_properties(0).total_memory / (1024**3):.2f} GB")
        torch.cuda.reset_peak_memory_stats()

    step = 4
    local_weights = Path(__file__).resolve().parent / "models" / f"animatediff_lightning_{step}step_diffusers.safetensors"
    # Point directly to local cache to bypass any HF network hang
    base_local = Path(os.environ["USERPROFILE"]) / ".cache" / "huggingface" / "hub" / "models--Yntec--DisneyPixarCartoon768" / "snapshots" / "5549ad937ff5c18be3e1bef0474a2c922004bd67"
    if not base_local.exists():
        base_local = "Yntec/DisneyPixarCartoon768"

    print("\n1. Loading Motion Adapter...")
    adapter = MotionAdapter().to(device, dtype=torch.float16)
    adapter.load_state_dict(load_file(str(local_weights)))

    print("\n2. Loading AnimateDiff Pipeline from local SSD (fp16)...")
    pipe = AnimateDiffPipeline.from_pretrained(
        str(base_local),
        motion_adapter=adapter,
        torch_dtype=torch.float16,
        variant="fp16",
        local_files_only=True,
    )

    pipe.scheduler = EulerDiscreteScheduler.from_config(
        pipe.scheduler.config,
        timestep_spacing="trailing",
        beta_schedule="linear",
    )

    # 4GB VRAM protections with sequential offload
    print("\n3. Enabling Memory Optimizations (Sequential CPU Offload)...")
    pipe.enable_vae_slicing()
    if hasattr(pipe.vae, "enable_tiling"):
        pipe.vae.enable_tiling()
    
    # Sequential CPU offload swaps layer by layer: peak VRAM ~2.6 GB!
    pipe.enable_sequential_cpu_offload()

    prompt = (
        "masterpiece, best quality, 3d pixar animation, adorable fluffy cute baby bear Barnaby, "
        "smiling happily, gently waving hand, blinking big sweet brown eyes, glowing bioluminescent fireflies "
        "floating softly around, enchanted Moonberry forest night, magical soft lighting, 8k render"
    )
    negative_prompt = (
        "bad quality, worse quality, low resolution, blurry, distorted anatomy, "
        "extra limbs, static, ugly, dark, deformed, jpeg artifacts"
    )

    print("\n4. Generating 16-frame Animated Motion Clip (512x512, 4 steps)...")
    t0 = time.time()
    
    output = pipe(
        prompt=prompt,
        negative_prompt=negative_prompt,
        num_frames=16,
        guidance_scale=1.5,
        num_inference_steps=step,
        generator=torch.Generator("cuda").manual_seed(42),
        width=512,
        height=512,
    )
    
    elapsed = time.time() - t0
    peak_vram = torch.cuda.max_memory_allocated() / (1024**3) if device == "cuda" else 0
    print(f"\n>> GENERATION COMPLETE in {elapsed:.2f} seconds!")
    print(f">> Peak VRAM used: {peak_vram:.2f} GB / 4.00 GB")

    frames = output.frames[0]
    out_dir = Path(__file__).resolve().parent / "runs" / "test_animation"
    out_dir.mkdir(parents=True, exist_ok=True)
    out_mp4 = out_dir / "barnaby_wave_animated.mp4"

    export_to_video(frames, str(out_mp4), fps=8)
    print(f">> Video saved successfully to: {out_mp4}")
    print(f">> File size: {out_mp4.stat().st_size / 1024:.1f} KB")

if __name__ == "__main__":
    main()
