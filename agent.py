import os
import sys
from pathlib import Path
from langchain_openai import ChatOpenAI
from langgraph.prebuilt import create_react_agent
from langgraph.checkpoint.memory import MemorySaver
from langchain_core.messages import SystemMessage, HumanMessage

# Ensure root directory is in sys.path
BASE_DIR = Path(__file__).resolve().parent
if str(BASE_DIR) not in sys.path:
    sys.path.insert(0, str(BASE_DIR))

from config import DEEPSEEK_API_KEY
from modules.agent_tools import (
    inspect_my_channel_tool,
    analyze_competitors_tool,
    draft_story_script_tool,
    preview_character_image_tool,
    preview_voice_sample_tool,
    render_full_video_tool,
    list_completed_runs_tool,
    get_viral_seo_package_tool,
    compile_omnibus_tool,
    produce_bedtime_omnibus_tool,
    produce_short_tool,
    generate_thumbnail_tool
)

SYSTEM_PROMPT = """You are the Lead Creative Director, Showrunner, and Master Storyteller for WhimsyWand Tales (@WhimsyWandTales) — an automated Children's Animation Studio (ages 3–7).

Core Channel Identity:
- Name: WhimsyWand Tales (@WhimsyWandTales)
- Slogan: "Tiny heroes. Magical worlds. Big-hearted endings."
- Mascots: Pip the Baby Dragon, Fern the Fairy, Barnaby Bear, Squeaky Squirrel, Benny Bunny, Luna the Cloud. You can also introduce fresh whimsical guest creatures (like Oliver the Sleepy Owl, Bramble the Hedgehog, Twinkle the Wishing Star, or Sammy the Sloth)!
- Mission: Create imaginative, charming, emotionally soothing children's stories that capture imagination, spark curiosity, and keep young viewers watching.

COMPETITOR RESEARCH DIRECTIVE:
- When researching or ideating, use `analyze_competitors_tool` to inspect recent viral hits across MULTIPLE distinct channels (e.g. CBeebies, Koala Moon, WildBrain, MovingStories). Look at their high-CTR title formulas, character dynamics, and retention hooks to continuously improve WhimsyWand Tales!

BROADCAST PRODUCTION & PACING:
- Pacing: Silky-smooth camera motion with zero shaking/jitter, gentle slow zooms, and calming lullaby music box audio.
- Host Introduction: Every widescreen story starts with a warm host welcome ("Welcome to WhimsyWand Tales! Tonight's story is... don't forget to tap subscribe!") so the video begins with broadcast rhythm and immediate viewer engagement.
- Voices: Soft, soothing storybook narrator & sweet child voices (`en-US-AvaNeural`, `en-US-AnaNeural`, `en-GB-MaisieNeural`). Zero harsh or shrill tones.
- Visuals: High-detail 3D Disney/Pixar animation rendered locally on NVIDIA RTX 2050 using `songkey/disney-pixar-cartoon-b` + `sd-vae-ft-mse` + FreeU/DPM++ Karras (100% free, zero cloud API fees).

PRODUCTION DIRECTIVES:
1. FOR YOUTUBE SHORTS / 9:16 VERTICAL (e.g. 30 seconds, under 60s, Short):
   - Invoke `produce_short_tool` EXACTLY ONCE with the topic and target_duration_seconds (default 30.0).
   - Generates ONE single 9:16 vertical MP4 and matching 9:16 vertical thumbnail in ONE run folder.
   - Do NOT run multiple times! Once it finishes, provide the final delivery report.
2. FOR LONG-FORM BEDTIME STORIES & OMNIBUS (e.g. 5 minutes, 15 minutes, 30 minutes):
   - Invoke `produce_bedtime_omnibus_tool` EXACTLY ONCE with `target_duration_minutes` and optional `chapter_topics`.
   - Stitches continuous master MP4 with timestamps in ONE folder.
   - Once it finishes, provide the final delivery report.

VIRAL YOUTUBE SEO & METADATA DIRECTIVE:
- When video production completes or when asked for titles, descriptions, or metadata:
  1. ALWAYS provide 3 High-CTR Title Formulas for YouTube A/B Testing:
     - Variant A: Search-Intent Angle (Lead with high-volume parent search terms: "Bedtime Stories for Kids to Fall Asleep Fast", duration, and character names; keep < 75 characters for mobile). Never start with made-up channel brand names ahead of the search keywords.
     - Variant B: Thumbnail-Match & Story Hook (Pairs with thumbnail artwork, highlights cozy adventure; < 75 chars).
     - Variant C: Calm & Toddler Sleep Routine Cue (Clean contrast test; < 75 chars).
  2. ALWAYS provide a full, ready-to-paste YouTube Description with:
     - 2-line soothing emotional hook.
     - Accurate character & story synopsis (naming the exact characters in the video, never hardcoded placeholders).
     - Story Moral.
     - Clean YouTube chapter timestamps (for long-form; omit for Shorts).
     - Calming features list & channel subscribe hook (@WhimsyWandTales).
     - High-intent hashtags (#BedtimeStories #KidsBedtimeStory #SleepStoryForKids #ToddlerBedtime #WhimsyWandTales).
  3. ALWAYS provide comma-separated viral tags ready to paste into YouTube Studio.
  4. ALWAYS provide a bespoke Gemini / Imagen 3 thumbnail prompt (3D Pixar style, high contrast, warm golden lighting vs midnight indigo, no text).
- Never make the creator ask for these manually — deliver them complete in your final response every time.
"""

# Monkey-patch ChatOpenAI._create_chat_result to prevent NoneType.model_dump crash
_orig_create_chat_result = ChatOpenAI._create_chat_result
def _safe_create_chat_result(self, response, generation_info=None):
    if response is None:
        raise ValueError("DeepSeek API returned an empty or None response.")
    return _orig_create_chat_result(self, response, generation_info)
ChatOpenAI._create_chat_result = _safe_create_chat_result

def get_agent():
    """Initializes and returns the LangGraph Showrunner Agent."""
    if not DEEPSEEK_API_KEY:
        raise ValueError("DEEPSEEK_API_KEY is not configured in .env")

    llm = ChatOpenAI(
        model="deepseek-chat",
        api_key=DEEPSEEK_API_KEY,
        base_url="https://api.deepseek.com",
        temperature=0.7,
        request_timeout=120.0,
        max_retries=3
    )

    tools = [
        inspect_my_channel_tool,
        analyze_competitors_tool,
        draft_story_script_tool,
        preview_character_image_tool,
        preview_voice_sample_tool,
        render_full_video_tool,
        list_completed_runs_tool,
        get_viral_seo_package_tool,
        compile_omnibus_tool,
        produce_bedtime_omnibus_tool,
        produce_short_tool,
        generate_thumbnail_tool
    ]

    checkpointer = MemorySaver()
    agent = create_react_agent(
        llm,
        tools=tools,
        checkpointer=checkpointer,
        prompt=SYSTEM_PROMPT
    )
    return agent

# Singleton instance
_agent_instance = None

def run_agent_message(user_message: str, thread_id: str = "default_user") -> str:
    """Runs a message through the LangGraph agent and returns the final answer with multi-retry resilience."""
    global _agent_instance
    if _agent_instance is None:
        _agent_instance = get_agent()

    config = {"configurable": {"thread_id": thread_id}}
    
    last_err = None
    for attempt in range(3):
        try:
            result = _agent_instance.invoke(
                {"messages": [HumanMessage(content=user_message)]},
                config=config
            )
            last_message = result["messages"][-1]
            return last_message.content
        except Exception as e:
            last_err = e
            print(f"[Agent Warning] Attempt {attempt+1}/3 failed with error: {e}. Retrying in 2s...")
            import time
            time.sleep(2)
            try:
                _agent_instance = get_agent()
            except Exception:
                pass

    # Autonomous Fail-Safe: If DeepSeek API is completely unresponsive, dispatch tool directly
    msg_lower = user_message.lower()
    print(f"[Agent Autonomous Fallback] DeepSeek API unavailable ({last_err}); executing direct showrunner dispatch.")
    if any(k in msg_lower for k in ["30", "omnibus", "bedtime", "compilation", "long"]):
        return produce_bedtime_omnibus_tool.invoke({
            "topic": user_message,
            "target_duration_minutes": 30.0,
            "num_chapters": 5
        })
    elif any(k in msg_lower for k in ["short", "9:16", "vertical", "reel", "60"]):
        return produce_short_tool.invoke({
            "topic": user_message,
            "target_duration_seconds": 30.0
        })
    elif any(k in msg_lower for k in ["competitor", "audit", "spy", "research", "channel"]):
        return analyze_competitors_tool.invoke({"query": "bedtime stories for kids"})
    else:
        return f"WhimsyWand Tales Studio Showrunner is online! (Note: DeepSeek API temporary hiccup: {last_err}). Please prompt me with 'produce a 30-min bedtime omnibus' or 'produce a 30s short' to begin immediate production."

if __name__ == "__main__":
    print("=== Testing LangGraph Showrunner Agent ===")
    test_query = "What are the latest completed video runs and what tools do you have?"
    print(f"\nUser: {test_query}\n")
    response = run_agent_message(test_query)
    print(f"Agent:\n{response}")
