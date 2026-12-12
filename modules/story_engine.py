import os
import sys
import json
import time
import urllib.request
from pathlib import Path

# Ensure robust UTF-8 printing on Windows PowerShell
if sys.platform == "win32":
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
        sys.stderr.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass

# Ensure root directory is in sys.path
BASE_DIR = Path(__file__).resolve().parent.parent
if str(BASE_DIR) not in sys.path:
    sys.path.insert(0, str(BASE_DIR))

from config import DEEPSEEK_API_KEY, MEMORY_DIR, VOICE_MAP

DEEPSEEK_URL = "https://api.deepseek.com/chat/completions"

SYSTEM_PROMPT = """You are the Lead Creative Director, Master Storyteller, and Showrunner for "WhimsyWand Tales" (https://www.youtube.com/@WhimsyWandTales).
Tagline: "Big imagination. Magical twists. Heartwarming endings."
Target Audience: Young children (ages 3–8) and families seeking captivating, playful, calming, and unforgettable animated stories.

CHANNEL AESTHETIC & CREATIVE PHILOSOPHY:
- Lush, high-budget 3D Disney/Pixar film aesthetic: expressive big-eyed characters, rich tactile environments, warm volumetric lighting, and enchanting magical details.
- Delightful balance of wonder and comfort: stories should genuinely entertain and surprise children with clever twists, gentle humor, and curiosity—never boring, stiff, or repetitive!
- NEVER reuse cliché openings ("Once upon a quiet twilight...") or forced generic breathing exercises. Every episode must feel like an original Pixar short film!

INFINITE CHARACTERS & ORIGINAL WORLDS (TOTAL CREATIVE FREEDOM):
- You have COMPLETE creative freedom to invent brand-new, original protagonists, quirky sidekicks, talking objects, and unexpected worlds for every story!
- Do NOT default to the same forest animals every time. Explore fresh settings:
  * Cozy human homes from a tiny creature's perspective (under floorboards, inside a clockwork grandfather clock, behind a warm bakery oven)
  * Whimsical sky islands, underwater coral post-offices, cloud bakeries, star-polishing workshops, miniature train stations, or enchanted toy shops
  * Inventive heroes: a curious baby mouse, a shy teacup who whistles, a forgetful moon-painter, a brave paper-boat captain, a tiny detective beetle, a sleepy comet, or anything fresh and lovable!
- Give every hero a distinct quirk, a clear desire, and a vivid `visual_anchor` (exact colors, textures, outfit/prop, expressive eyes) so they stay visually consistent across every frame.

STORYTELLING GUIDELINES (TWISTS, TURNS, RIDDLES & HIGH RETENTION):
1. INSTANT CURIOSITY HOOK (Frame 1): Drop straight into an intriguing mystery, funny mishap, or sensory wonder—a key that floats away giggling, footprints made of glowing jam, or a tiny door humming behind a bookshelf!
2. TWISTS, TURNS & PLAYFUL RIDDLES:
   - Beginning: A relatable dilemma, curious discovery, or playful quest that immediately hooks young minds.
   - Middle (The Adventure & Twists): Include **surprising turns, gentle riddles/clues kids can guess along with, funny misunderstandings, and clever problem-solving**! When a plan fails in a silly or unexpected way, the hero adapts creatively.
   - Climax & Twist Reveal: A heartwarming "aha!" surprise or riddle solved through kindness, wit, or seeing things from a new perspective.
   - Cozy Payoff: Warm, satisfying emotional landing that leaves kids smiling, comforted, and peacefully ready for rest.
3. SPOKEN DIALOGUE CRAFT:
   - Vivid, rhythmic read-aloud storytelling: playful sound words ("click-clack", "tip-toe", "whoosh", "plop"), expressive character dialogue, and natural pacing.
   - Alternate organically between "Narrator" (role "narrator") and character voices ("child_female", "child_male", "animal_cute") for lively, engaging listening.
   - For 16:9 Long Episodes: 14–19 warm words per frame (1–2 flowing, vivid sentences, ~6–7.5s total scene duration including breath).
   - For 9:16 Shorts: Punchy, vivid micro-storytelling (9–13 words per frame, ~3.4–4.0s spoken).
4. STRICT VISUAL PROMPT DISCIPLINE (FOR CRISP 3D PIXAR RENDERING):
   - Keep EVERY `visual_prompt` concise: **22 to 32 words MAX** (never write walls of adjectives!).
   - Explicitly include the active character's exact `visual_anchor` (fur/scale/material color, outfit/prop, ear/eye details) AND a brand-new unique action, camera angle, or warm lighting cue per frame so no two frames ever look the same.
   - Focus on **ONE single clear character per frame** (do NOT put two different creatures in the same visual_prompt — let alternate frames spotlight one hero cleanly!), **medium close-up portrait framing** (clear expressive face and big glossy eyes!), one clear action, and rich atmospheric lighting.
   - NEVER request text, signs, books with words, logos, or multiple split panels in images.
5. VOICE CASTING: Only gentle storybook & child voices ("narrator", "child_female", "child_male", "animal_cute").

Output MUST be valid raw JSON matching this schema:
{
  "episode_id": "ep_001",
  "title": "string",
  "target_age": "3-7",
  "aspect_ratio": "16:9",
  "moral_lesson": "string",
  "seo_tags": ["tag1", "tag2"],
  "character_bible": {
    "characters": [
      {
        "name": "Narrator",
        "role": "storyteller",
        "voice_type": "narrator",
        "visual_anchor": "none",
        "personality": "Warm, gentle, loving bedtime storyteller"
      },
      {
        "name": "Pip the Baby Dragon",
        "role": "main_character",
        "voice_type": "child_male",
        "visual_anchor": "tiny cute purple baby dragon with warm orange belly, small rounded indigo wings, big shiny violet eyes",
        "personality": "Curious, gentle, kind"
      }
    ]
  },
  "frames": [
    {
      "frame_id": 1,
      "speaker": "Narrator",
      "voice_type": "narrator",
      "dialogue": "string",
      "visual_prompt": "medium close-up of a cute purple baby dragon with big violet eyes gazing in wonder at a glowing golden teacup, soft pastel bedroom light",
      "camera_motion": "zoom_in_slow",
      "sfx_cue": "magic_twinkle",
      "bgm_mood": "soothing_lullaby"
    }
  ]
}
Do NOT include markdown formatting (no ```json code blocks). Output ONLY the raw JSON object."""

def load_my_channel_context() -> str:
    """Loads WhimsyWand Tales channel intelligence and published video history."""
    channel_file = MEMORY_DIR / "my_channel.json"
    if not channel_file.exists():
        return ""
    try:
        with open(channel_file, "r", encoding="utf-8") as f:
            data = json.load(f)
        published = [v.get("title") for v in data.get("published_video_audit", [])]
        return (
            f"\nOUR CHANNEL: {data.get('channel_name')} ({data.get('handle')})\n"
            f"Tagline: {data.get('tagline')}\n"
            f"Core Concept: {data.get('description')}\n"
            f"Already Published Videos (DO NOT REPEAT THESE TOPICS):\n" + "\n".join(f"- {p}" for p in published) + "\n"
        )
    except Exception:
        return ""

def load_competitor_context() -> str:
    """Loads trending competitor viral hits from memory/channel_insights.json."""
    insights_file = MEMORY_DIR / "channel_insights.json"
    if not insights_file.exists():
        return ""
    try:
        with open(insights_file, "r", encoding="utf-8") as f:
            data = json.load(f)
        top_vids = data.get("top_videos", [])[:4]
        lines = [f"- '{v.get('title')}' ({v.get('views', 0):,} views)" for v in top_vids]
        return f"\nCOMPETITOR VIRAL HITS (>1M views to model after):\n" + "\n".join(lines) + "\n"
    except Exception:
        return ""

def generate_story(
    prompt_or_topic: str = None,
    num_frames: int = None,
    aspect_ratio: str = "16:9"
) -> dict:
    """
    Autonomous Story Generator for WhimsyWand Tales.
    If prompt_or_topic is None or empty:
      - Reads our channel history (my_channel.json)
      - Inspects competitor viral formulas
      - Automatically creates a brand-new winning story concept!
    Auto-calculates frames if not specified:
      - 9:16 Shorts: 10 frames (~30 seconds)
      - 16:9 Long: 25 frames (~5.0 minutes)
    """
    if not DEEPSEEK_API_KEY:
        raise ValueError("DEEPSEEK_API_KEY is not configured in .env")

    # Auto-calculate frame count if not provided
    if num_frames is None:
        num_frames = 10 if aspect_ratio == "9:16" else 25

    channel_context = load_my_channel_context()
    competitor_context = load_competitor_context()

    if prompt_or_topic and prompt_or_topic.strip():
        user_goal = f"Topic / Direction: {prompt_or_topic.strip()}"
    else:
        user_goal = (
            "AUTONOMOUS VIRAL CREATION TASK:\n"
            "1. Invent a completely fresh, original character cast and whimsical setting (NOT limited to old mascots—surprise the viewer with an unforgettable new world!).\n"
            "2. Craft a captivating plot filled with playful twists, turns, a clever riddle or mystery, funny surprises, and a heartwarming emotional payoff.\n"
            "3. Ensure the story has NOT been published on WhimsyWand Tales before.\n"
            "4. Formulate an irresistible curiosity-gap title that families and children will immediately want to click!"
        )

    if aspect_ratio == "16:9":
        duration_desc = f"~{round(num_frames * 7.5)} seconds (~7.5 seconds per frame, engaging soothing bedtime pacing)"
        pacing_rule = (
            "- FLOWING STORYBOOK DIALOGUE: Each frame dialogue MUST be 14 to 19 words (1-2 gentle, poetic, vivid sentences) "
            "alternating naturally between 'Narrator' (narrator) and child character voices ('child_female', 'child_male', 'animal_cute').\n"
            "- EMOTIONAL STORY ARC: Must include a charming curiosity hook, playful obstacle, warm friendship bonding, tender aha-moment, and dreamy cozy resolution."
        )
    else:
        duration_desc = f"~{round(num_frames * 4.3)} seconds (< 60s YouTube Short)"
        pacing_rule = (
            "- TIGHT VERTICAL SHORT STORYTELLING: Each frame dialogue MUST be 9 to 12 crisp, emotional spoken words (~3.5s spoken). "
            "Must deliver a clear beginning hook -> playful twist -> heartwarming punchline/payoff by the final frame.\n"
            "- SINGLE-SUBJECT PORTRAIT FRAMING: In 9:16 vertical, every visual_prompt MUST center ONE cute character portrait (medium close-up, clear large eyes, 20-32 words max) so images never duplicate vertically."
        )

    user_instructions = f"""{user_goal}

Format: {aspect_ratio} {'Vertical YouTube Short (9:16)' if aspect_ratio == '9:16' else 'Widescreen Bedtime Story Episode (16:9)'}.
Exact Number of Frames: {num_frames}.
Estimated Duration: {duration_desc}.
Target Audience: Toddlers & Young Kids (Ages 3-7).

{channel_context}
{competitor_context}

CRITICAL RULES:
- Generate EXACTLY {num_frames} frames in the "frames" list.
{pacing_rule}
- Keep every `visual_prompt` strictly 20 to 34 words, describing clear visual subject, expression, lighting, and action with NO text or words in the scene.
- Use gentle storybook narrator ("narrator") and sweet child voices ("child_female", "child_male", "animal_cute")."""

    payload = {
        "model": "deepseek-chat",
        "messages": [
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": user_instructions}
        ],
        "temperature": 0.8,
        "max_tokens": 8192,
        "response_format": {"type": "json_object"}
    }

    parsed = None
    for attempt in range(3):
        try:
            req = urllib.request.Request(
                DEEPSEEK_URL,
                headers={
                    "Content-Type": "application/json",
                    "Authorization": f"Bearer {DEEPSEEK_API_KEY}"
                },
                data=json.dumps(payload).encode("utf-8")
            )
            with urllib.request.urlopen(req, timeout=90) as resp:
                res_json = json.loads(resp.read().decode("utf-8"))
            content = res_json["choices"][0]["message"]["content"].strip()
            start_brace = content.find('{')
            end_brace = content.rfind('}')
            raw_json = content[start_brace:end_brace + 1] if (start_brace != -1 and end_brace != -1 and end_brace > start_brace) else content
            try:
                parsed = json.loads(raw_json)
            except Exception:
                import json_repair
                parsed = json_repair.loads(content)
            if isinstance(parsed, dict) and (parsed.get("frames") or parsed.get("scenes")):
                break
        except Exception as e:
            print(f"[Story Engine] LLM attempt {attempt+1} failed ({e}). Retrying...", flush=True)
            time.sleep(2)

    # High-quality fallback story generator if LLM endpoint is down (503/timeout)
    if not parsed or not isinstance(parsed, dict) or not (parsed.get("frames") or parsed.get("scenes")):
        print("[Story Engine] DeepSeek API unavailable; activating WhimsyWand Character Story Fallback.", flush=True)
        parsed = _generate_fallback_story(prompt_or_topic, num_frames, aspect_ratio)

    if not isinstance(parsed, dict):
        import json_repair
        parsed = json_repair.loads(content)
        if not isinstance(parsed, dict):
            parsed = {"title": "WhimsyWand Adventure", "frames": []}
    
    # Standardize 'scenes' / 'frames' keys and normalize required frame fields
    raw_frames = parsed.get("frames") or parsed.get("scenes") or []
    normalized_frames = []
    for i, fr in enumerate(raw_frames):
        if not isinstance(fr, dict):
            continue
        diag = (fr.get("dialogue") or fr.get("text") or fr.get("narration") or fr.get("line") or fr.get("script") or "").strip()
        if not diag:
            diag = "And softly under the warm starlight, peaceful dreams drifted gently through the night."
        fr["frame_id"] = fr.get("frame_id", fr.get("scene_id", i + 1))
        fr["scene_id"] = fr["frame_id"]
        fr["dialogue"] = diag
        fr["speaker"] = fr.get("speaker") or "Narrator"
        fr["visual_prompt"] = (fr.get("visual_prompt") or fr.get("prompt") or fr.get("visual") or diag).strip()
        fr["camera_motion"] = fr.get("camera_motion") or "zoom_in_slow"
        normalized_frames.append(fr)

    parsed["frames"] = normalized_frames
    parsed["scenes"] = normalized_frames

    return parsed

def _generate_fallback_story(topic: str | None, num_frames: int, aspect_ratio: str) -> dict:
    """Produces a canonical WhimsyWand bedtime story package with 30 unique, progressive non-repeating frames."""
    raw_topic = (topic or "").lower()
    
    if "squeaky" in raw_topic or "acorn" in raw_topic:
        title = "Squeaky Squirrel and the Secret Acorn Lullaby"
        char_main = "Squeaky Squirrel"
        char_voice = "child_male"
        friend_char = "Barnaby Bear"
        friend_voice = "child_male"
        items = "golden acorn"
        setting = "the Great Whispering Oak"
    elif "pip" in raw_topic or "dragon" in raw_topic or "compass" in raw_topic:
        title = "Pip the Baby Dragon and the Starlight Compass"
        char_main = "Pip the Dragon"
        char_voice = "child_male"
        friend_char = "Fern the Fairy"
        friend_voice = "child_female"
        items = "starlight compass"
        setting = "the Shimmering Cloud Glade"
    elif "fern" in raw_topic or "fairy" in raw_topic or "grove" in raw_topic:
        title = "Fern the Fairy and the Whispering Grove"
        char_main = "Fern the Fairy"
        char_voice = "child_female"
        friend_char = "Luna the Cloud"
        friend_voice = "child_female"
        items = "dewdrop bell"
        setting = "the Moonlit Fern Hollow"
    elif "benny" in raw_topic or "bunny" in raw_topic or "moonbeam" in raw_topic:
        title = "Benny Bunny and the Moonbeam Dream"
        char_main = "Benny Bunny"
        char_voice = "child_male"
        friend_char = "Barnaby Bear"
        friend_voice = "child_male"
        items = "silver dream clover"
        setting = "the Cozy Clover Meadow"
    else:
        title = "Barnaby Bear and the Blanket of Stars"
        char_main = "Barnaby Bear"
        char_voice = "child_male"
        friend_char = "Pip the Dragon"
        friend_voice = "child_male"
        items = "wishing star"
        setting = "the Peaceful Moonberry Forest"

    # 30 unique progressive narrative steps following the 4-Phase Sleep Slide
    story_steps = [
        # Phase 1: Twilight Setting & Sensory Wonder (Frames 1-6)
        (f"Once upon a quiet twilight in {setting}, the evening sun dipped softly behind the silver hills. Golden fireflies flickered in the lavender mist, whispering that bedtime had arrived.", char_main, char_voice, f"3D Disney Pixar animation, cute {char_main} walking along glowing mossy forest path at sunset, warm pastel lighting"),
        (f"Soft lavender shadows danced between the ancient mossy trees as fireflies began to glow one by one. The sleepy forest took a slow, deep breath, ready for sweet dreams.", char_main, char_voice, "3D Disney Pixar, enchanted forest with hundreds of tiny glowing fireflies in twilight, ethereal fairy tale mood"),
        (f"A gentle evening breeze rustled through the velvet leaves, carrying a quiet lullaby across the glade. {friend_char} smiled softly, listening to the peaceful song of the night.", friend_char, friend_voice, f"3D Disney Pixar, cute {friend_char} sitting on mossy stone listening to night wind, peaceful atmosphere"),
        (f"High above the treetops, the crescent moon smiled down like a glowing silver lantern. Tiny twinkling stars peeked out from behind pastel clouds, watching over everyone below.", char_main, char_voice, "3D Disney Pixar, glowing crescent moon smiling in velvet starry sky with soft glowing clouds"),
        (f"Look over there! whispered {char_main} with wide sparkling eyes. A tiny glowing {items} is nestled in the moss, shining with a cozy little light!", char_main, char_voice, f"3D Disney Pixar, cute {char_main} pointing excitedly at glowing {items} nestled in lush green moss"),
        (f"{friend_char} tiptoed closer on soft velvet paws, eyes shining with gentle wonder. The warm starlight beam felt just like a sweet goodnight hug.", friend_char, friend_voice, f"3D Disney Pixar, {friend_char} leaning down toward the magical glowing {items}, warm soft ambient light"),
        # Phase 2: Gentle Challenge & Curiosity (Frames 7-14)
        (f"The little {items} hummed a quiet, sleepy tune, as if searching for its bedtime home. It flickered so softly, waiting for a kind friend to help.", char_main, char_voice, f"3D Disney Pixar, close-up of luminous {items} pulsing gently with warm golden light, magical sparkles"),
        (f"Do not worry at all, whispered {char_main} with a warm, caring smile. We will keep you safe and guide you straight to your cozy resting place.", char_main, char_voice, f"3D Disney Pixar, cute {char_main} cupping tiny paws around the glowing {items} with loving expression"),
        (f"Together, the two little friends walked softly down the winding path lined with glowing night-blooming lilies. Each flower nodded sleepily as they passed by.", friend_char, friend_voice, f"3D Disney Pixar, {char_main} and {friend_char} walking hand-in-paw down enchanted forest trail of glowing blue lilies"),
        (f"Every step they took was light and quiet, matching the gentle ticking of the night crickets. The whole forest felt so peaceful, calm, and safe.", char_main, char_voice, "3D Disney Pixar, wide cinematic shot of two tiny companions walking peacefully across wooden footbridge over calm reflective stream"),
        (f"Across the babbling brook, smooth river stones sparkled like silver coins in the cool water. The stream sang a relaxing bedtime water melody.", friend_char, friend_voice, "3D Disney Pixar, crystal clear forest stream with moonlight shimmering on polished stones, soothing waterscape"),
        (f"Carefully, {char_main} hopped across the mossy rocks, keeping the warm light safe and snug. Each little leap was steady, gentle, and quiet.", char_main, char_voice, f"3D Disney Pixar, cute {char_main} balancing gently on mossy river stones, holding glowing light high"),
        (f"Hooray! cheer-whispered {friend_char} with a happy little wave. You crossed the brook so smoothly and safely, just like a true brave friend.", friend_char, friend_voice, f"3D Disney Pixar, happy {friend_char} clapping softly on grassy riverbank under moonlit weeping willows"),
        (f"Ahead lay the gentle hill of Star-Drop Glade, bathed in a warm blanket of midnight blue. The grass was cool, soft, and sweet under their paws.", char_main, char_voice, "3D Disney Pixar, peaceful rolling hill dotted with glowing wildflowers leading to hilltop ancient tree under Milky Way"),
        # Phase 3: Somatic Interactivity & Calming Quest (Frames 15-22)
        (f"The night air was getting cooler now, crisp and fresh with the sweet scent of pine needles. {friend_char} pulled their warm fluffy scarf a little closer.", friend_char, friend_voice, f"3D Disney Pixar, {friend_char} snuggling a fluffy warm scarf while gazing at starry horizon"),
        (f"Take a slow, deep breath of the pine breeze with us, whispered {char_main} softly. Breathe in the cool night calm... and breathe out all your worries.", char_main, char_voice, f"3D Disney Pixar, {char_main} closing eyes and taking a peaceful deep breath in the cool forest air"),
        (f"Inhale the cozy night peace once more... and gently blow out all the busy day thoughts. Feel how relaxed and light your body is becoming.", friend_char, friend_voice, "3D Disney Pixar, soft magical breeze carrying dandelion seeds glowing with starlight across the hill"),
        (f"At the very peak of the hill, an enchanted cradle of silver fern leaves was waiting. It was lined with velvety moss, soft as a bedtime cloud.", char_main, char_voice, f"3D Disney Pixar, cozy nest cradle made of silver leaves and soft velvet moss resting on hill peak"),
        (f"Here is your safe bedtime bed, little {items}, whispered {char_main} gently. You can rest your sleepy head and dream the sweetest starry dreams tonight.", char_main, char_voice, f"3D Disney Pixar, cute {char_main} placing glowing {items} gently into the mossy leaf cradle"),
        (f"As the {items} settled down into the soft leaves, a wave of warm golden comfort spread across the entire meadow, glowing with sleepy magic.", friend_char, friend_voice, "3D Disney Pixar, magical ripples of golden warmth radiating across sleeping meadow, lighting up flowers softly"),
        (f"Every sleeping creature in the forest let out a happy, sleepy sigh of pure relaxation. The tiny birds tucked their heads beneath their feathers.", char_main, char_voice, "3D Disney Pixar, cute little forest mice and birds sleeping peacefully in tree hollows, cozy atmosphere"),
        (f"Thank you, kind heroes, echoed the sweet night whisper in the starlight. You have brought peaceful dreams to every corner of our magical woodland.", friend_char, friend_voice, f"3D Disney Pixar, {char_main} and {friend_char} smiling warmly together under starlight canopy"),
        # Phase 4: The Sleep Slide & Goodnight Slumber (Frames 23-30)
        (f"Now, the little friends felt their own eyelids growing heavier and heavier with sweet sleep. It was time to head home to their own cozy beds.", char_main, char_voice, f"3D Disney Pixar, cute {char_main} rubbing sleepy eyes and giving a slow gentle yawn"),
        (f"A slow, cozy yawn drifted across {char_main}'s face as they walked back to their warm burrow. {friend_char} yawned too, rubbing their sleepy eyes.", friend_char, friend_voice, f"3D Disney Pixar, {friend_char} wrapping a soft lavender blanket around their shoulders, eyelids drooping"),
        (f"Inside the cozy hollow tree home, soft moss beds and velvet acorn pillows were waiting. A tiny warm lantern cast a sleepy golden glow.", char_main, char_voice, "3D Disney Pixar, interior of warm cozy hollow tree bedroom with soft moss blankets, glowing candle lantern, night window"),
        (f"{char_main} tucked warmly under the fluffy patchwork quilt, pulling the soft edges right up to their chin. Everything felt snug, warm, and safe.", char_main, char_voice, f"3D Disney Pixar, cute {char_main} tucked cozily in warm blanket bed, smiling softly with heavy sleepy eyes"),
        (f"{friend_char} curled up on the neighboring cloud pillow, letting their breath become slow, gentle, and quiet, ready to drift away.", friend_char, friend_voice, f"3D Disney Pixar, {friend_char} curled up comfortably fast asleep with peaceful expression"),
        (f"Outside, the moon cast a soothing silver blanket over the sleeping forest, keeping everyone safe and protected all through the quiet night.", char_main, char_voice, "3D Disney Pixar, peaceful wide shot of enchanted forest asleep under gentle moonbeams and starry sky"),
        (f"Close your eyes now, little dreamer. Relax your shoulders, let your heavy eyelids rest, and feel how deeply loved you are tonight.", char_main, char_voice, f"3D Disney Pixar, close-up of sleeping {char_main} dreaming happily under soft moonlight glow"),
        (f"Whisper goodnight to the stars, take one last slow bedtime breath... and drift off to sweet, magical dreams. Goodnight, little hero. Goodnight.", friend_char, friend_voice, "3D Disney Pixar, fading starry constellation forming a gentle smiling heart over the silent slumbering forest, fade to dark")
    ]

    frames = []
    total_steps = len(story_steps)
    for idx in range(num_frames):
        fid = idx + 1
        step_idx = min(idx, total_steps - 1)
        dialogue, speaker, role, prompt = story_steps[step_idx]
        if aspect_ratio == "9:16":
            # Keep fallback lines crisp (first sentence <= 13 words) for <60s Shorts
            first_sentence = dialogue.split(".")[0].strip()
            words = first_sentence.split()
            dialogue = " ".join(words[:13]) + ("." if not first_sentence.endswith(("!", "?")) else "")
        cam = ["zoom_in_slow", "pan_right", "zoom_out_slow", "pan_left"][idx % 4]
        frames.append({
            "frame_id": fid,
            "scene_id": fid,
            "dialogue": dialogue,
            "speaker": speaker,
            "speaker_role": role,
            "visual_prompt": prompt,
            "camera_motion": cam,
        })

    return {
        "title": title,
        "moral_lesson": "Kindness, teamwork, and calm breathing bring the sweetest dreams.",
        "characters_used": [char_main, friend_char],
        "frames": frames,
        "scenes": frames
    }

if __name__ == "__main__":
    print("Testing Autonomous WhimsyWand Story Engine...")
    story = generate_story(prompt_or_topic=None, num_frames=3, aspect_ratio="16:9")
    print(f"Autonomous Story Title: '{story.get('title')}'")
    print(f"Moral: '{story.get('moral_lesson')}'")
    for f in story.get("frames", []):
        print(f" - Frame {f.get('frame_id')}: \"{f.get('dialogue')}\" [{f.get('speaker')}] ({len(f.get('dialogue', '').split())} words)")
