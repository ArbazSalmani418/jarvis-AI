import json  # Ensure the import is used
from json import load, dump
from importlib import util as _import_util, import_module as _import_module
import requests
import datetime

# Optional: dotenv
_dotenv = _import_util.find_spec("dotenv")
if _dotenv is not None:
    dotenv_values = _import_module("dotenv").dotenv_values
else:
    def dotenv_values(_):
        return {}

# Optional: groq
_groq = _import_util.find_spec("groq")
if _groq is not None:
    Groq = _import_module("groq").Groq
else:
    Groq = None

env_vars = dotenv_values(".env")
Username = env_vars.get("Username") or "User"
Assistantname = env_vars.get("Assistantname") or "Jarvis"
GroqAPIKey = env_vars.get("GroqAPIKey")
GroqModel = env_vars.get("GroqModel")

client = None
if GroqAPIKey and Groq is not None:
    try:
        client = Groq(api_key=GroqAPIKey)
    except Exception as e:
        client = None
        print(f"Failed to initialize Groq client: {e}")

messages = []

System = f"""Hello, I am {Username}, You are a very accurate and advanced AI chatbot named {Assistantname} which also has real-time up-to-date information from the internet.
*** Do not tell time until I ask, do not talk too much, just answer the question.***
*** Reply in only English, even if the question is in Hindi, reply in English.***
*** Do not provide notes in the output, just answer the question and never mention your training data. ***
"""

SystemChatBot = [
    {"role": "system", "content": System}
]

import os
data_dir = os.path.join("Data")
chatlog_path = os.path.join(data_dir, "ChatLog.json")

try:
    if not os.path.exists(data_dir):
        os.makedirs(data_dir)
    if not os.path.exists(chatlog_path):
        with open(chatlog_path, "w", encoding="utf-8") as f:
            dump([], f)
    with open(chatlog_path, "r", encoding="utf-8") as f:
        messages = load(f)
except FileNotFoundError:
    with open(chatlog_path, "w", encoding="utf-8") as f:
        dump([], f)
except json.JSONDecodeError:
    print("ChatLog.json is empty or corrupted. Initializing with an empty list.")
    with open(chatlog_path, "w", encoding="utf-8") as f:
        dump([], f)

def RealtimeInformation():
    current_date_time = datetime.datetime.now()
    day = current_date_time.strftime("%A")
    date = current_date_time.strftime("%d")
    month = current_date_time.strftime("%B")
    year = current_date_time.strftime("%Y")
    hour = current_date_time.strftime("%H")
    minute = current_date_time.strftime("%M")
    second = current_date_time.strftime("%S")

    data = f"Please use this real-time information if needed:\n"
    data += f"Day: {day}\nDate: {date}\nMonth: {month}\nYear: {year}\n"
    data += f"Time: {hour} hours, {minute} minutes, {second} seconds.\n"
    return data

def AnswerModifier(Answer):
    lines = Answer.split('\n')
    non_empty_lines = [line for line in lines if line.strip()]
    modified_answer = '\n'.join(non_empty_lines)
    return modified_answer

def ChatBot(Query):
    """ This function sends the user's query to the chatbot and returns the AI's response """

    try:
        with open(chatlog_path, "r", encoding="utf-8") as f:
            messages = load(f)

        messages.append({"role": "user", "content": f"{Query}"})

        if not client:
            return "Chat service is not configured. Please set GroqAPIKey in .env."

        model_name = GroqModel or "llama-3.3-70b-versatile"

        try:
            completion = client.chat.completions.create(
                model=model_name,
                messages=SystemChatBot + [{"role": "system", "content": RealtimeInformation()}] + messages,
                max_tokens=1024,
                temperature=0.7,
                top_p=1,
                stream=True,
                stop=None
            )
        except Exception:
            completion = client.chat.completions.create(
                model="llama-3.1-8b-instant",
                messages=SystemChatBot + [{"role": "system", "content": RealtimeInformation()}] + messages,
                max_tokens=1024,
                temperature=0.7,
                top_p=1,
                stream=True,
                stop=None
            )

        Answer = ""

        for chunk in completion:
            if chunk.choices[0].delta.content:
                Answer += chunk.choices[0].delta.content

        Answer = Answer.replace("</s>", "")

        messages.append({"role": "assistant", "content": Answer})

        with open(chatlog_path, "w", encoding="utf-8") as f:
            dump(messages, f, indent=4)

        return Answer  # Return the answer to the main function

    except requests.exceptions.RequestException as e:
        print(f"Connection error: {e}")
        with open(chatlog_path, "w", encoding="utf-8") as f:
            dump([], f, indent=4)
        return "Connection error, please try again."
    except Exception as e:
        print(f"Error: {e}")
        with open(chatlog_path, "w", encoding="utf-8") as f:
            dump([], f, indent=4)
        return "An error occurred, please try again."

if __name__ == "__main__":
    while True:
        user_input = input("Enter Your Question: ")
        response = ChatBot(user_input)
        print(response)  # Print the response to the user