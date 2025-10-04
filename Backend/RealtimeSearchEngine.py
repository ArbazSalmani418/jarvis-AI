import os
from googlesearch import search
from groq import Groq
from json import load, dump
import datetime
from dotenv import dotenv_values

env_vars = dotenv_values(".env")

Username = env_vars.get("Username") or os.getenv("Username") or "User"
Assistantname = env_vars.get("Assistantname") or os.getenv("Assistantname") or "Jarvis"
GroqAPIKey = env_vars.get("GroqAPIKey") or os.getenv("GroqAPIKey")
GroqModel = env_vars.get("GroqModel") or os.getenv("GroqModel") or "llama-3.1-8b-instant"

if not GroqAPIKey:
    raise RuntimeError("GroqAPIKey not found in .env or environment variables.")

client = Groq(api_key=GroqAPIKey)

System = f"""You are {Assistantname}, a precise realtime assistant for {Username}.
Rules:
- Use ONLY the provided Google search results and realtime info to answer.
- If the user's question has a false premise, politely correct it and give the correct fact.
- Prefer concise, direct answers. Avoid fluff.
- If unsure, say what is unknown and suggest a better query.
- At the end, include 1–3 source URLs that best support your answer under 'Sources:'.
Output format:
<answer>

Sources:
- <url 1>
- <url 2>
"""

# Ensure Data directory and chat log exist
if not os.path.exists("Data"):
    os.makedirs("Data", exist_ok=True)

try:
    with open(r"Data\ChatLog.json", "r") as f:
        messages = load(f)
except Exception:
    messages = []
    with open(r"Data\ChatLog.json", "w") as f:
        dump(messages, f)

def GoogleSearch(query):
    try:
        results = list(search(query, advanced=True, num_results=5))
    except Exception as e:
        return f"The search results for '{query}' are :\n[start]\n(google search error: {e})\n[end]"

    Answer = f"The search results for '{query}' are :\n[start]\n"

    for r in results:
        try:
            title = getattr(r, 'title', '') or ''
            desc = getattr(r, 'description', '') or ''
            url = getattr(r, 'url', '') or ''
            Answer += f"Title: {title}\nURL: {url}\nDescription: {desc}\n\n"
        except Exception:
            continue

    Answer += "[end]"
    return Answer

def AnswerModifier(Answer):
    lines = Answer.split('\n')
    non_empty_lines = [line for line in lines if line.strip()]
    modified_answer = '\n'.join(non_empty_lines)
    return modified_answer

SystemChatBot = [
    {"role": "system", "content": System},
    {"role": "user", "content": "Hi"},
    {"role": "assistant", "content": "Hello, Sir, how can I help you?"}
]

def Information():
    data = ""
    current_date_time = datetime.datetime.now()
    day = current_date_time.strftime("%A")
    date = current_date_time.strftime("%d")
    month = current_date_time.strftime("%B")
    year = current_date_time.strftime("%Y")
    hour = current_date_time.strftime("%H")
    minute = current_date_time.strftime("%M")
    second = current_date_time.strftime("%S")
    data += f"Use This Real-time Information if needed:\n"
    data += f"Day: {day}\n"
    data += f"Date: {date}\n"
    data += f"Month: {month}\n"
    data += f"Year: {year}\n"
    data += f"Time: {hour} hours: {minute} minutes: {second} seconds.\n"
    return data

def RealtimeSearchEngine(prompt):
    global SystemChatBot, messages

    with open(r"Data\ChatLog.json", "r") as f:
        messages = load(f)
    messages.append({"role": "user", "content": f"{prompt}"})

    SystemChatBot.append({"role": "system", "content": GoogleSearch(prompt)})

    # Keep chat history concise to reduce noise
    recent_messages = messages[-6:] if len(messages) > 6 else messages
    groq_messages = SystemChatBot + [{"role": "system", "content": Information()}] + recent_messages

    Answer = ""
    # Try streaming first
    try:
        completion = client.chat.completions.create(
            model=GroqModel,
            messages=groq_messages,
            max_tokens=768,
            temperature=0.2,
            top_p=1,
            stream=True,
        )

        for chunk in completion:
            try:
                delta = chunk.choices[0].delta
                if delta and getattr(delta, 'content', None):
                    Answer += delta.content
            except Exception:
                continue
    except Exception:
        # Fallback to non-streaming and, if configured, a stronger model
        try_models = [GroqModel]
        if GroqModel != "llama-3.1-70b-versatile":
            try_models.append("llama-3.1-70b-versatile")
        for mdl in try_models:
            try:
                resp = client.chat.completions.create(
                    model=mdl,
                    messages=groq_messages,
                    max_tokens=768,
                    temperature=0.2,
                    top_p=1,
                    stream=False,
                )
                Answer = resp.choices[0].message.content or ""
                break
            except Exception:
                continue

    # If streaming yielded no content, attempt a single non-stream fallback
    if not Answer:
        try:
            resp = client.chat.completions.create(
                model=GroqModel,
                messages=groq_messages,
                max_tokens=768,
                temperature=0.2,
                top_p=1,
                stream=False,
            )
            Answer = resp.choices[0].message.content or ""
        except Exception:
            pass

    Answer = Answer.strip().replace("</s>", "")
    messages.append({"role": "assistant", "content": Answer})

    with open(r"Data\ChatLog.json", "w") as f:
        dump(messages, f, indent=4)

    SystemChatBot.pop()
    return AnswerModifier(Answer=Answer)

if __name__ == "__main__":
    while True:
        prompt = input("Enter Your Query: ")
        print(RealtimeSearchEngine(prompt))