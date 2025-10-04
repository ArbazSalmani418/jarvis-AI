import os
import cohere
from rich import print
from dotenv import dotenv_values
import re

env_vars = dotenv_values(".env")
CohereAPIKey = env_vars.get("CohereAPIKey") or os.getenv("CohereAPIKey")

# Initialize Cohere client only if key is present; otherwise we'll fallback to heuristics
co = None
if CohereAPIKey:
    try:
        co = cohere.Client(api_key=CohereAPIKey)
    except Exception as _e:
        co = None

funcs = [
    "exit", "general", "realtime", "open", "close", "play",
    "generate image", "system", "content", "google search",
    "youtube search", "reminder"
]

messages = []

preamble = """
You are a very accurate Decision-Making Model, which decides what kind of a query is given to you.
You will decide whether a query is a 'general' query, a 'realtime' query, or is asking to perform any task or automation like 'open facebook, instagram', 'can you write a application and open it in notepad'
*** Do not answer any query, just decide what kind of query is given to you. ***
-> Respond with 'general ( query )' if a query can be answered by a llm model (conversational ai chatbot) and doesn't require any up to date information like if the query is 'who was akbar?' respond with 'general who was akbar?', if the query is 'how can i study more effectively?' respond with 'general how can i study more effectively?', if the query is 'can you help me with this math problem?' respond with 'general can you help me with this math problem?', if the query is 'Thanks, i really liked it.' respond with 'general thanks, i really liked it.' , if the query is 'what is python programming language?' respond with 'general what is python programming language?', etc. Respond with 'general (query)' if a query doesn't have a proper noun or is incomplete like if the query is 'who is he?' respond with 'general who is he?', if the query is 'what's his networth?' respond with 'general what's his networth?', if the query is 'tell me more about him.' respond with 'general tell me more about him.', and so on even if it require up-to-date information to answer. Respond with 'general (query)' if the query is asking about time, day, date, month, year, etc like if the query is 'what's the time?' respond with 'general what's the time?'.
-> Respond with 'realtime ( query )' if a query can not be answered by a llm model (because they don't have realtime data) and requires up to date information like if the query is 'who is indian prime minister' respond with 'realtime who is indian prime minister', if the query is 'tell me about facebook's recent update.' respond with 'realtime tell me about facebook's recent update.', if the query is 'tell me news about coronavirus.' respond with 'realtime tell me news about coronavirus.', etc and if the query is asking about any individual or thing like if the query is 'who is akshay kumar' respond with 'realtime who is akshay kumar', if the query is 'what is today's news?' respond with 'realtime what is today's news?', if the query is 'what is today's headline?' respond with 'realtime what is today's headline?', etc.
-> Respond with 'open (application name or website name)' if a query is asking to open any application like 'open facebook', 'open telegram', etc. but if the query is asking to open multiple applications, respond with 'open 1st application name, open 2nd application name' and so on.
-> Respond with 'close (application name)' if a query is asking to close any application like 'close notepad', 'close facebook', etc. but if the query is asking to close multiple applications or websites, respond with 'close 1st application name, close 2nd application name' and so on.
-> Respond with 'play (song name)' if a query is asking to play any song like 'play afsanay by ys', 'play let her go', etc. but if the query is asking to play multiple songs, respond with 'play 1st song name, play 2nd song name' and so on.
-> Respond with 'generate image (image prompt)' if a query is requesting to generate a image with given prompt like 'generate image of a lion', 'generate image of a cat', etc. but if the query is asking to generate multiple images, respond with 'generate image 1st image prompt, generate image 2nd image prompt' and so on.
-> Respond with 'reminder (datetime with message)' if a query is requesting to set a reminder like 'set a reminder at 9:00pm on 25th june for my business meeting.' respond with 'reminder 9:00pm 25th june business meeting'.
-> Respond with 'system (task name)' if a query is asking to mute, unmute, volume up, volume down , etc. but if the query is asking to do multiple tasks, respond with 'system 1st task, system 2nd task', etc.
-> Respond with 'content (topic)' if a query is asking to write any type of content like application, codes, emails or anything else about a specific topic but if the query is asking to write multiple types of content, respond with 'content 1st topic, content 2nd topic' and so on.
-> Respond with 'google search (topic)' if a query is asking to search a specific topic on google but if the query is asking to search multiple topics on google, respond with 'google search 1st topic, google search 2nd topic' and so on.
-> Respond with 'youtube search (topic)' if a query is asking to search a specific topic on youtube but if the query is asking to search multiple topics on youtube, respond with 'youtube search 1st topic, youtube search 2nd topic' and so on.
*** If the query is asking to perform multiple tasks like 'open facebook, telegram and close whatsapp' respond with 'open facebook, open telegram, close whatsapp' ***
*** If the user is saying goodbye or wants to end the conversation like 'bye jarvis.' respond with 'exit'.***
*** Respond with 'general (query)' if you can't decide the kind of query or if a query is asking to perform a task which is not mentioned above. ***
"""

ChatHistory = [
    {"role": "USER", "message": "how are you ?"},
    {"role": "CHATBOT", "message": "general how are you ?"},
    {"role": "USER", "message": "do you like pizza ?"},
    {"role": "CHATBOT", "message": "general do you like pizza ?"},
    {"role": "USER", "message": "how are you ?"},
    {"role": "USER", "message": "open chrome and tell me about mahatma gandhi."},
    {"role": "CHATBOT", "message": "open chrome, general tell me about mahatma gandhi."},
    {"role": "USER", "message": "open chrome and firefox"},
    {"role": "CHATBOT", "message": "open chrome, open firefox"},
    {"role": "USER", "message": "what is today's date and by the way remind me that i have a dancing performance on 5th at 11pm "},
    {"role": "CHATBOT", "message": "general what is today's date, reminder 11:00pm 5th aug dancing performance"},
    {"role": "USER", "message": "chat with me."},
    {"role": "CHATBOT", "message": "general chat with me."},
    # Extra training examples to improve command understanding
    {"role": "USER", "message": "play let her go on youtube"},
    {"role": "CHATBOT", "message": "play let her go"},
    {"role": "USER", "message": "youtube play kesariya"},
    {"role": "CHATBOT", "message": "play kesariya"},
    {"role": "USER", "message": "play kesariya from brahmastra on yt"},
    {"role": "CHATBOT", "message": "play kesariya from brahmastra"},
    {"role": "USER", "message": "search arijit singh songs on youtube"},
    {"role": "CHATBOT", "message": "youtube search arijit singh songs"},
    {"role": "USER", "message": "generate an image of a lion in the jungle"},
    {"role": "CHATBOT", "message": "generate image a lion in the jungle"},
    {"role": "USER", "message": "create a picture of a sunset over mountains"},
    {"role": "CHATBOT", "message": "generate image a sunset over mountains"},
]

def _heuristic_intents(prompt: str) -> list[str]:
    """Lightweight local parser to catch common phrasings for YouTube and image generation."""
    p = prompt.strip()
    lower_p = p.lower()
    intents: list[str] = []

    # Play on YouTube variations
    # e.g. "play let her go on youtube", "youtube play kesariya", "play kesariya on yt"
    yt_on_patterns = [
        r"^play\s+(.+?)\s+on\s+(youtube|yt)$",
        r"^(youtube|yt)\s+play\s+(.+)$",
        r"^play\s+(.+?)\s*(?:on\s+)?(youtube|yt)$",
    ]
    for pat in yt_on_patterns:
        m = re.match(pat, lower_p)
        if m:
            song = m.group(1) if m.lastindex and m.lastindex >= 1 else None
            if not song and m.lastindex and m.lastindex >= 2:
                song = m.group(2)
            if song:
                intents.append(f"play {song.strip()}")
                break

    # Generic "play <query>" without explicit youtube, still fine
    if not intents:
        m = re.match(r"^play\s+(.+)$", lower_p)
        if m:
            intents.append(f"play {m.group(1).strip()}")

    # YouTube search variations
    yt_search_patterns = [
        r"^(?:search|find|look\s+for)\s+(.+?)\s+on\s+(youtube|yt)$",
        r"^(?:youtube|yt)\s+search\s+(.+)$",
    ]
    for pat in yt_search_patterns:
        if intents:  # avoid duplicate conflicting intents
            break
        m = re.match(pat, lower_p)
        if m:
            query = m.group(1).strip()
            intents.append(f"youtube search {query}")
            break

    # Image generation variations: generate/create/make + (image|picture|photo|art) of/about ...
    img_patterns = [
        r"^(generate|create|make)\s+(an?\s+)?(image|picture|photo|art)\s+(of|about)\s+(.+)$",
        r"^(generate|create|make)\s+(.*)$",  # fallback: "generate a lion wallpaper"
    ]
    for pat in img_patterns:
        m = re.match(pat, lower_p)
        if m:
            if pat == img_patterns[0]:
                prompt_text = m.group(5).strip()
                if prompt_text:
                    intents.append(f"generate image {prompt_text}")
                    break
            else:
                rest = m.group(2).strip()
                # only treat as image if keywords present
                if any(k in rest for k in ["image", "picture", "photo", "art", "wallpaper"]):
                    # remove the keyword tokens to keep a clean prompt
                    cleaned = re.sub(r"\b(image|picture|photo|art|wallpaper)\b", "", rest).strip()
                    intents.append(f"generate image {cleaned if cleaned else rest}")
                    break

    # Opening YouTube specifically
    if not intents and ("open youtube" in lower_p or lower_p == "youtube"):
        intents.append("open youtube")

    # System volume/mute controls
    if not intents:
        # Normalize extra spaces
        sys_p = re.sub(r"\s+", " ", lower_p).strip()
        # Remove trailing qualifiers like "please", and phrases like "to 50"
        sys_p = re.sub(r"\bplease\b", "", sys_p).strip()
        sys_p = re.sub(r"\bto\s+\d+%?\b", "", sys_p).strip()

        volume_up_patterns = [
            r"^(increase|raise|turn\s*up)\s+volume$",
            r"^volume\s*up$",
            r"^increase\s+the\s+volume$",
        ]
        volume_down_patterns = [
            r"^(decrease|lower|turn\s*down)\s+volume$",
            r"^volume\s*down$",
            r"^decrease\s+the\s+volume$",
        ]
        mute_patterns = [
            r"^mute(\s+volume)?$",
            r"^silence$",
        ]
        unmute_patterns = [
            r"^unmute(\s+volume)?$",
            r"^sound\s+on$",
        ]

        def _match_any(pats: list[str]) -> bool:
            return any(re.match(pat, sys_p) for pat in pats)

        if _match_any(volume_up_patterns):
            intents.append("system volume up")
        elif _match_any(volume_down_patterns):
            intents.append("system volume down")
        elif _match_any(mute_patterns):
            intents.append("system mute")
        elif _match_any(unmute_patterns):
            intents.append("system unmute")

    # Generic open with support for multiple comma/and separated targets
    if not intents:
        m = re.match(r"^open\s+(.+)$", lower_p)
        if m:
            rest = m.group(1).strip()
            # Split on commas or 'and' connectors
            # Examples: "instagram, whatsapp, youtube" or "instagram and whatsapp"
            parts = re.split(r"\s*(?:,|\band\b|&|\+)\s*", rest)
            parts = [p.strip() for p in parts if p and p.strip()]
            if parts:
                for p in parts:
                    intents.append(f"open {p}")
            else:
                intents.append(f"open {rest}")

    # Generic close with support for multiple comma/and separated targets
    if not intents:
        m = re.match(r"^close\s+(.+)$", lower_p)
        if m:
            rest = m.group(1).strip()
            parts = re.split(r"\s*(?:,|\band\b|&|\+)\s*", rest)
            parts = [p.strip() for p in parts if p and p.strip()]
            if parts:
                for p in parts:
                    intents.append(f"close {p}")
            else:
                intents.append(f"close {rest}")

    # Common bare words that imply open
    if not intents:
        common_sites = [
            "instagram", "facebook", "twitter", "x", "youtube", "gmail", "google",
            "whatsapp", "telegram", "reddit", "linkedin", "github", "tiktok", "snapchat", "pinterest",
        ]
        if lower_p in common_sites:
            intents.append(f"open {lower_p}")

    return intents

def FirstLayerDMM(prompt: str = "test"):
    messages.append({"role": "USER", "content": f"{prompt}"})

    # Heuristic pre-parse for strong signals
    heuristic = _heuristic_intents(prompt)

    try:
        if not co:
            raise RuntimeError("Cohere client unavailable")
        result = co.chat(
            model='command-r-plus',
            message=prompt,
            temperature=0.3,
            chat_history=ChatHistory,
            prompt_truncation='AUTO',
            connectors=[],
            preamble=preamble,
        )
    except Exception as e:
        print(f"[red]Cohere chat error: {e}[/red]")
        # Fallback to heuristic or general
        return heuristic if heuristic else [f"general {prompt}"]

    # Extract plain text response
    text = getattr(result, "text", "") or ""
    text = text.replace("\n", " ").strip()

    # Split on commas to support multiple directives
    parts = [p.strip() for p in text.split(",") if p.strip()]

    # Keep only parts that start with a known function keyword
    filtered = []
    for part in parts:
        lower_part = part.lower()
        for func in funcs:
            if lower_part.startswith(func):
                filtered.append(part)
                break

    # Merge heuristic with model output, prefer normalized lowercase unique items
    merged: list[str] = []
    def _add_unique(cmd: str):
        low = cmd.lower()
        if not any(x.lower() == low for x in merged):
            merged.append(cmd)

    for cmd in heuristic:
        _add_unique(cmd)
    for cmd in filtered:
        _add_unique(cmd)

    # Fallback classification if still nothing
    if not merged:
        lower_prompt = prompt.lower()

        time_date_keywords = [
            "time", "date", "day", "month", "year", "today", "tomorrow",
            "yesterday", "weekday", "what's the time", "whats the time",
            "what is the time", "current time", "current date"
        ]

        if any(k in lower_prompt for k in time_date_keywords):
            merged = [f"general {prompt}"]
        else:
            realtime_keywords = [
                "latest", "breaking", "news", "update", "updates", "now",
                "current", "headline", "headlines", "trending", "who is",
                "net worth", "networth", "age", "born", "died",
                "release date", "score", "match", "weather", "price",
                "stock", "stocks", "crypto", "bitcoin", "forecast"
            ]
            if any(k in lower_prompt for k in realtime_keywords):
                merged = [f"realtime {prompt}"]
            else:
                merged = [f"general {prompt}"]

    return merged

    
if __name__ == "__main__":
    while True:
        print(FirstLayerDMM(input(">>>")))