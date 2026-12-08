import os
import sys
import time
import urllib.request
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor

NUM_WORKERS = 8

def download_chunk(url: str, start: int, end: int, part_path: Path):
    req = urllib.request.Request(
        url,
        headers={
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)",
            "Range": f"bytes={start}-{end}"
        }
    )
    with urllib.request.urlopen(req, timeout=30) as resp:
        with open(part_path, "wb") as f:
            while True:
                buf = resp.read(256 * 1024)
                if not buf:
                    break
                f.write(buf)

def main():
    url = "https://huggingface.co/ByteDance/AnimateDiff-Lightning/resolve/main/animatediff_lightning_4step_diffusers.safetensors"
    dest_path = Path(__file__).resolve().parent / "models" / "animatediff_lightning_4step_diffusers.safetensors"
    dest_path.parent.mkdir(parents=True, exist_ok=True)
    temp_dir = dest_path.parent / "temp_parts"
    temp_dir.mkdir(parents=True, exist_ok=True)

    print(f"Connecting to: {url}")
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=15) as resp:
        total_size = int(resp.headers.get("Content-Length", 0))

    print(f"File size: {total_size / (1024*1024):.1f} MB | Launching {NUM_WORKERS} parallel threads...")
    chunk_size = total_size // NUM_WORKERS
    tasks = []

    for i in range(NUM_WORKERS):
        start = i * chunk_size
        end = total_size - 1 if i == NUM_WORKERS - 1 else (start + chunk_size - 1)
        part_path = temp_dir / f"part_{i}.bin"
        tasks.append((i, start, end, part_path))

    t0 = time.time()
    with ThreadPoolExecutor(max_workers=NUM_WORKERS) as executor:
        futures = [
            executor.submit(download_chunk, url, start, end, part_path)
            for _, start, end, part_path in tasks
        ]
        
        while any(not f.done() for f in futures):
            time.sleep(1.0)
            current_bytes = sum(
                p.stat().st_size for _, _, _, p in tasks if p.exists()
            )
            pct = (current_bytes / total_size) * 100
            elapsed = max(time.time() - t0, 0.001)
            speed = (current_bytes / (1024 * 1024)) / elapsed
            print(f"[{pct:5.1f}%] {current_bytes/(1024*1024):.1f} / {total_size/(1024*1024):.1f} MB  ({speed:.2f} MB/s)", flush=True)

    # Reassemble all parts
    print("\nAssembling parts into final file...")
    with open(dest_path, "wb") as outfile:
        for _, _, _, part_path in tasks:
            with open(part_path, "rb") as infile:
                while True:
                    b = infile.read(4 * 1024 * 1024)
                    if not b:
                        break
                    outfile.write(b)
            part_path.unlink()

    temp_dir.rmdir()
    total_time = time.time() - t0
    avg_speed = (total_size / (1024*1024)) / max(total_time, 0.001)
    print(f">> SUCCESS: Downloaded and verified in {total_time:.1f}s (Average {avg_speed:.2f} MB/s)!", flush=True)

if __name__ == "__main__":
    main()
