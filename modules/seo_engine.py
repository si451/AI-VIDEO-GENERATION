"""
WhimsyWand Tales — YouTube SEO & Metadata Engine
Generates high-CTR A/B test titles, search-optimized descriptions, clean chapter timestamps,
ranked tags, and bespoke Gemini thumbnail prompts for both 16:9 Long Episodes and 9:16 Shorts.
"""

from pathlib import Path
import re
from typing import Dict, List, Optional, Any

def clean_concept_title(title: str, max_len: int = 42) -> str:
    """Extracts a concise, readable concept title without run-on sentences."""
    if not title:
        return "Cozy Bedtime Adventure"
    cleaned = title.strip()
    for delim in [" — ", " – ", " - ", ": ", " | "]:
        if delim in cleaned:
            parts = cleaned.split(delim)
            if len(parts[0].strip()) >= 6:
                cleaned = parts[0].strip()
                break
    cleaned = re.sub(r'^(WhimsyWand\s+(Tales\s+)?(Bedtime\s+Stories\s+)?(Omnibus\s+)?)', '', cleaned, flags=re.IGNORECASE).strip()
    if not cleaned or len(cleaned) < 4:
        cleaned = "Cozy Sleepytime Tales"
    if len(cleaned) > max_len:
        cleaned = cleaned[:max_len].rsplit(" ", 1)[0].strip()
    return cleaned

def extract_character_names(character_bible: Optional[Dict[str, Any]] = None, frames: Optional[List[Dict[str, Any]]] = None) -> List[str]:
    """Extracts distinct character names, filtering out Narrator."""
    names = []
    if character_bible and "characters" in character_bible:
        for c in character_bible["characters"]:
            cname = c.get("name", "")
            if cname and cname.lower() not in ["narrator", "storyteller", "none"] and cname not in names:
                names.append(cname)
    if not names and frames:
        for f in frames:
            spk = f.get("speaker", "")
            if spk and spk.lower() not in ["narrator", "storyteller", "none"] and spk not in names:
                names.append(spk)
    return names

def extract_character_anchors(character_bible: Optional[Dict[str, Any]] = None) -> List[Dict[str, str]]:
    """Extracts character visual anchors for Gemini thumbnail prompts."""
    anchors = []
    if character_bible and "characters" in character_bible:
        for c in character_bible["characters"]:
            cname = c.get("name", "")
            if cname and cname.lower() not in ["narrator", "storyteller", "none"]:
                anchors.append({
                    "name": cname,
                    "anchor": c.get("visual_anchor", ""),
                    "personality": c.get("personality", "")
                })
    return anchors

def generate_seo_package(
    title: str,
    aspect_ratio: str = "16:9",
    duration_sec: float = 60.0,
    moral_lesson: str = "",
    character_bible: Optional[Dict[str, Any]] = None,
    chapters: Optional[List[str]] = None,
    frames: Optional[List[Dict[str, Any]]] = None,
    all_story_packages: Optional[List[Dict[str, Any]]] = None
) -> Dict[str, Any]:
    """
    Builds a complete, YouTube-search-optimized publishing package:
    - 3 High-CTR A/B testing titles (Search Intent, Story/Curiosity, Calm Routine)
    - 1 Ready-to-paste description with clean timestamps & moral
    - Curated YouTube tags
    - Bespoke Gemini thumbnail generation prompt
    - Formatted markdown string ready for user-facing copy
    """
    is_short = aspect_ratio == "9:16" or duration_sec <= 65.0
    clean_title = clean_concept_title(title)
    
    # Extract characters across single story or multi-chapter omnibus
    all_chars = []
    all_anchors = []
    if all_story_packages:
        for pkg in all_story_packages:
            pkg_bible = pkg.get("character_bible", {})
            for c in extract_character_names(pkg_bible, pkg.get("frames", [])):
                if c not in all_chars:
                    all_chars.append(c)
            for a in extract_character_anchors(pkg_bible):
                if not any(x["name"] == a["name"] for x in all_anchors):
                    all_anchors.append(a)
    else:
        all_chars = extract_character_names(character_bible, frames)
        all_anchors = extract_character_anchors(character_bible)

    if not all_chars:
        all_chars = ["Luna the Little Cloud", "Oliver the Sleepy Owl", "Barnaby Bear"]

    lead_char = all_chars[0]
    lead_char_short = lead_char.split(" the ")[0] if " the " in lead_char else lead_char.split()[0]
    second_char = all_chars[1] if len(all_chars) > 1 else ""
    second_char_short = second_char.split(" the ")[0] if " the " in second_char else second_char.split()[0] if second_char else ""

    dur_mins = max(1, int(round(duration_sec / 60.0)))
    dur_label = f"{dur_mins}-Min " if dur_mins >= 2 else ""

    clean_moral = moral_lesson.strip() if moral_lesson else "Kindness and teamwork make magic happen."
    if clean_moral.endswith("."):
        clean_moral = clean_moral[:-1]

    # --- 1. A/B TEST TITLES ---
    ab_titles = []
    if is_short:
        # Short titles: Must be punchy, curiosity-driven, include #Shorts, < 75 chars
        # Title 1: Emotional dilemma / curiosity hook
        t1 = f"Can {lead_char_short} Help a Sleepy Friend Home? 🌙 Bedtime Story #Shorts"
        if len(t1) > 75:
            t1 = f"Can {lead_char_short} Help? 🌙 Cute Bedtime Story #Shorts"
        
        # Title 2: Search-intent & cute character hook
        t2 = f"{clean_title} 🌙 Sweet Bedtime Story for Kids #Shorts"
        if len(t2) > 75:
            t2 = f"{clean_title[:38]} 🌙 Bedtime Story #Shorts"
            
        # Title 3: Moral & animation hook
        short_moral = clean_moral[:40].rsplit(" ", 1)[0] if len(clean_moral) > 42 else clean_moral
        t3 = f"{short_moral} ✨ 3D Disney/Pixar Bedtime Story #Shorts"
        if len(t3) > 75:
            t3 = f"Even the Smallest Light Can Guide You Home 🌙✨ #Shorts"
            
        ab_titles = [t1, t2, t3]
        primary_title = ab_titles[0]
    else:
        # Long-form / Omnibus: Parent & Sleep-Aid Search-Intent FIRST (avoids COPPA AI override), < 75 chars
        # Title 1: Calm Sleep Wind-Down (No "for Kids" trigger)
        if dur_mins >= 8:
            t1 = f"{dur_mins} Min Calming Bedtime Story to Fall Asleep Fast 🌙 {clean_title}"
        else:
            t1 = f"Calming Bedtime Story to Fall Asleep Fast 🌙 {clean_title}"
        if len(t1) > 75:
            t1 = f"{dur_mins} Min Calming Bedtime Story to Fall Asleep Fast 🌙 {clean_title[:24]}"

        # Title 2: Thumbnail Sync & Story Adventure Hook
        num_tales = len(chapters) - 1 if (chapters and "welcome" in chapters[0].lower()) else (len(chapters) if chapters else 5)
        if num_tales >= 2:
            t2 = f"{clean_title} & {num_tales} Cozy Sleep Tales ✨ {dur_label}Bedtime Wind-Down"
        else:
            t2 = f"{clean_title} ✨ {dur_label}Soothing Bedtime Story & Lullaby"
        if len(t2) > 75:
            t2 = f"{clean_title[:36]} ✨ {dur_label}Soothing Bedtime Story"

        # Title 3: Deep Sleep Routine Cue
        if dur_mins >= 8:
            t3 = f"Soothing Bedtime Stories & Deep Sleep Lullaby ({dur_mins} Min) | {clean_title}"
        else:
            t3 = f"Soothing Bedtime Stories & Deep Sleep Lullaby | {clean_title}"
        if len(t3) > 75:
            t3 = f"Soothing Bedtime Stories & Lullaby | {clean_title[:35]}"

        ab_titles = [t1, t2, t3]
        primary_title = ab_titles[0]

    # --- 2. READY-TO-PASTE DESCRIPTION ---
    chars_sentence = ", ".join(all_chars[:5])
    if len(all_chars) > 5:
        chars_sentence += ", and friends"

    desc_lines = []
    if is_short:
        desc_lines.append(f"A gentle 3D animated bedtime short for kids and toddlers about kindness, friendship, and cozy nighttime dreams. 🌙✨\n")
        desc_lines.append(f"Follow {chars_sentence} as they discover that: {clean_moral}.\n")
        desc_lines.append(f"📖 Moral of the Story: {clean_moral}.\n")
        desc_lines.append(f"💡 Watch full 30-minute calming bedtime compilations and sleep stories on @WhimsyWandTales!\n")
        desc_lines.append(f"🔔 Subscribe to WhimsyWand Tales (@WhimsyWandTales) for new wholesome children's cartoon stories every week!\n")
        
        char_hashtags = " ".join([f"#{c.replace(' ', '')}" for c in all_chars[:3]])
        desc_lines.append(f"#Shorts #BedtimeStories #KidsBedtimeStory #CuteAnimation #ToddlerStories {char_hashtags} #WhimsyWandTales")
    else:
        desc_lines.append(f"{dur_mins} minutes of gentle, soothing bedtime stories for kids and toddlers to wind down and fall asleep peacefully under the Moonberry Forest stars. 🌙✨\n")
        desc_lines.append(f"Follow {chars_sentence} across calm nighttime adventures designed for quiet bedtime routines and sweet dreams.\n")
        desc_lines.append(f"📖 Moral of the Story: {clean_moral}.\n")
        
        if chapters:
            desc_lines.append("⏱️ Chapters & Sleep Timestamps:")
            for ch in chapters:
                desc_lines.append(ch)
            desc_lines.append("")
            
        desc_lines.append("✨ Features:")
        desc_lines.append("• Soothing storybook narrator & sweet child voices")
        desc_lines.append("• Warm Disney/Pixar-style animations with slow camera drifts")
        desc_lines.append("• Calming felt-piano stereo lullaby background music\n")
        desc_lines.append("🔔 Subscribe to WhimsyWand Tales (@WhimsyWandTales) for weekly magical bedtime stories and calming sleep compilations!\n")
        
        char_hashtags = " ".join([f"#{c.replace(' ', '')}" for c in all_chars[:3]])
        dur_hashtag = f"#{dur_mins}MinuteBedtimeStory" if dur_mins >= 5 else ""
        desc_lines.append(f"#BedtimeStories #KidsBedtimeStory #SleepStoryForKids #ToddlerBedtime #CalmKidsStories {char_hashtags} #WhimsyWandTales {dur_hashtag}".strip())

    youtube_description = "\n".join(desc_lines)

    # --- 3. VIRAL SEO TAGS ---
    base_tags = [
        "bedtime stories for kids",
        "sleep story for toddlers",
        "soothing bedtime stories",
        "disney pixar animation",
        "kids cartoon",
        "sleep cartoon",
        "calm stories for kids",
        "whimsywand tales"
    ]
    if is_short:
        base_tags.extend(["shorts", "animation shorts", "youtube shorts", "cute cartoon"])
    else:
        base_tags.extend([f"{dur_mins} minutes bedtime story", "fairy tale compilation", "30 minutes bedtime story", "toddler sleep music"])
        
    for c in all_chars[:4]:
        base_tags.append(c.lower())
        base_tags.append(f"{c.lower()} bedtime story")

    # Remove duplicates preserving order
    seen_tags = set()
    unique_tags = []
    for t in base_tags:
        clean_t = t.strip()
        if clean_t and clean_t not in seen_tags:
            seen_tags.add(clean_t)
            unique_tags.append(clean_t)

    # --- 4. BESPOKE GEMINI THUMBNAIL PROMPT ---
    orientation = "Vertical 9:16" if is_short else "Widescreen 16:9"
    primary_anchor = all_anchors[0]["anchor"] if all_anchors and all_anchors[0].get("anchor") else f"cute 3D Pixar {lead_char}"
    second_anchor_str = ""
    if len(all_anchors) > 1 and all_anchors[1].get("anchor"):
        second_anchor_str = f", alongside a {all_anchors[1]['anchor']}"

    gemini_prompt = (
        f"{orientation} 3D Pixar-style animated film still for a cozy children's bedtime story thumbnail. "
        f"In the center foreground on an enchanted mossy night path in Moonberry Forest, a {primary_anchor}{second_anchor_str}. "
        f"The characters have huge, bright expressive glossy eyes and gentle warm smiles, bathed in a warm golden stardust glow. "
        f"Background features glowing blue-and-violet moonberries, sleepy fireflies, and a warm glowing crescent moon in a deep midnight-indigo twilight sky. "
        f"Cinematic volumetric lighting, ultra-soft subsurface skin and fur textures, high contrast between warm gold light and calm dark blue background, "
        f"clean framing with plenty of breathing space near edges. No text, no letters, no watermark, no logos."
    )

    # --- 5. MARKDOWN PUBLISHING PACKAGE (For Chat / Reporting) ---
    formatted_package = (
        f"### 🏆 3 High-CTR Titles for YouTube A/B Testing (Test & Compare)\n"
        f"1. **Search-Intent Angle (Highest Search Volume)**:\n"
        f"   ```text\n   {ab_titles[0]}\n   ```\n"
        f"2. **Thumbnail-Match & Story Hook (High Browse CTR)**:\n"
        f"   ```text\n   {ab_titles[1]}\n   ```\n"
        f"3. **Calm & Toddler Sleep Routine Cue (Clean Contrast)**:\n"
        f"   ```text\n   {ab_titles[2]}\n   ```\n\n"
        f"### 📋 Ready-to-Paste Description\n"
        f"```text\n{youtube_description}\n```\n\n"
        f"### 🏷️ Viral Tags (Copy to YouTube Studio Tags Field)\n"
        f"```text\n{', '.join(unique_tags)}\n```\n\n"
        f"### 🎨 Gemini Thumbnail Prompt\n"
        f"```text\n{gemini_prompt}\n```"
    )

    return {
        "youtube_title": primary_title,
        "ab_titles": ab_titles,
        "youtube_description": youtube_description,
        "youtube_tags": unique_tags,
        "gemini_thumbnail_prompt": gemini_prompt,
        "formatted_package": formatted_package
    }

