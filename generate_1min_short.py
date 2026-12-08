import sys
import os
from pathlib import Path

# Ensure root directory is in sys.path
BASE_DIR = Path(__file__).resolve().parent
if str(BASE_DIR) not in sys.path:
    sys.path.insert(0, str(BASE_DIR))

import harness

def main():
    print("=" * 60)
    print("PRODUCING 1-MINUTE VIDEO WITH OUR HARNESS")
    print("Topic: Barnaby Bear and the Whispering Wishing Star")
    print("Target Duration: ~60 Seconds (1 Minute)")
    print("Format: 9:16 Vertical YouTube Short")
    print("=" * 60)

    result = harness.run_production_pipeline(
        topic="Barnaby Bear and the Whispering Wishing Star",
        num_frames=12,
        aspect_ratio="9:16",
        use_local_images=True,
        min_duration_sec=4.5
    )

    print("\n" + "=" * 60)
    print("HARNESS 1-MINUTE PRODUCTION COMPLETE!")
    print(f"Final Video: {result.get('final_video')}")
    print(f"Duration:    {result.get('duration', 0):.2f} seconds")
    print(f"Run Dir:     {result.get('run_dir')}")
    print("=" * 60)

if __name__ == "__main__":
    main()

