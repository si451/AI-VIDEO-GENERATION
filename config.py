import os
import shutil
from pathlib import Path
from dotenv import load_dotenv

# Load environment variables
BASE_DIR = Path(__file__).resolve().parent
load_dotenv(BASE_DIR / ".env")

DEEPSEEK_API_KEY = os.getenv("DEEPSEEK_API_KEY")
YOUTUBE_API_KEY = os.getenv("YOUTUBE_API_KEY")
HF_TOKEN = os.getenv("HF_TOKEN")

# Paths
MODULES_DIR = BASE_DIR / "modules"
MEMORY_DIR = BASE_DIR / "memory"
ASSETS_DIR = BASE_DIR / "assets"
OUTPUT_DIR = BASE_DIR / "output"
SCENES_DIR = OUTPUT_DIR / "scenes"
AUDIO_DIR = OUTPUT_DIR / "audio"
FINAL_DIR = OUTPUT_DIR / "final"

# Lightweight device detection without forcing ~1.2GB CUDA DLL pagefile commit on every non-GPU worker
DEVICE = "cuda" if shutil.which("nvidia-smi") else "cpu"

# Video Dimensions & Aspect Ratios
# 9:16 Vertical for YouTube Shorts / Reels / TikTok
SHORTS_WIDTH = 720
SHORTS_HEIGHT = 1280
SHORTS_IMG_WIDTH = 512
SHORTS_IMG_HEIGHT = 896

# 16:9 Widescreen for Standard YouTube Videos
LONG_WIDTH = 1280
LONG_HEIGHT = 720
LONG_IMG_WIDTH = 768
LONG_IMG_HEIGHT = 512

VIDEO_FPS = 30

# Soothing, silky, non-shrill bedtime & children's voices (Zero harsh authority baritone)
# en-US-AvaNeural: Warm, expressive, caring, gentle storybook narrator
# en-US-AnaNeural: Sweet, gentle young child voice (modulated softly)
# en-GB-MaisieNeural: Soft, friendly young British child character voice
VOICE_MAP = {
    "narrator": "en-US-AvaNeural",       # Warm, caring soothing narrator
    "child_female": "en-US-AnaNeural",   # Sweet, gentle little girl child
    "child_male": "en-GB-MaisieNeural",  # Soft, warm child companion
    "animal_cute": "en-US-AnaNeural",    # Sweet baby animal voice
    "default": "en-US-AvaNeural",        # Soothing default fallback
}
