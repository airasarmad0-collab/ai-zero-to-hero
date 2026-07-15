import os
import json
import time
import webbrowser
import subprocess
import pyttsx3
import speech_recognition as sr
import pyautogui
from dotenv import load_dotenv
from openai import OpenAI

# ================== INIT ==================
load_dotenv()
client = OpenAI(api_key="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")

engine = pyttsx3.init()
engine.setProperty("rate", 180)

def speak(text):
    print("Jarvis:", text)
    engine.say(text)
    engine.runAndWait()

# ================== MEMORY ==================
MEMORY_FILE = "memory.json"

def load_memory():
    if os.path.exists(MEMORY_FILE):
        return json.load(open(MEMORY_FILE, "r"))
    return {}

def save_memory(mem):
    with open(MEMORY_FILE, "w") as f:
        json.dump(mem, f, indent=2)

memory = load_memory()

# ================== LISTEN ==================
def listen():
    r = sr.Recognizer()
    with sr.Microphone() as source:
        print("Listening...")
        r.adjust_for_ambient_noise(source)
        audio = r.listen(source)

    try:
        return r.recognize_google(audio).lower()
    except:
        return ""

# ================== TOOLS (SAFE ACTIONS) ==================
def open_app(name):
    apps = {
        "chrome": r"C:\Program Files\Google\Chrome\Application\chrome.exe",
        "notepad": "notepad.exe",
        "cmd": "cmd.exe",
        "calculator": "calc.exe",
        "vscode": r"C:\Users\{}\AppData\Local\Programs\Microsoft VS Code\Code.exe".format(os.getenv("USERNAME"))
    }

    if name in apps:
        subprocess.Popen(apps[name], shell=True)
        speak(f"Opening {name}")
    else:
        speak("App not found")

def open_url(url):
    webbrowser.open(url)
    speak("Opening website")

def type_text(text):
    pyautogui.write(text)
    speak("Typing completed")

def click():
    pyautogui.click()
    speak("Clicked")

# ================== TOOL ROUTER ==================
def run_tool(tool):
    try:
        t = tool.get("type")

        if t == "open_app":
            open_app(tool["name"])

        elif t == "open_url":
            open_url(tool["url"])

        elif t == "type":
            type_text(tool["text"])

        elif t == "click":
            click()

    except Exception as e:
        speak(f"Tool error: {e}")

# ================== AI BRAIN (PLANNER) ==================
def ai_agent(task):
    system = f"""
You are Jarvis, an Iron-Man style AI assistant.

You must do ONE of two things:

1. If simple question → return:
   {{"type":"chat","message":"..." }}

2. If action needed → return:
   {{
     "type":"plan",
     "steps":[
        {{"type":"open_app","name":"chrome"}},
        {{"type":"open_url","url":"https://google.com"}}
     ]
   }}

AVAILABLE TOOLS:
- open_app(name)
- open_url(url)
- type(text)
- click()

USER MEMORY:
{memory}

RULES:
- Output ONLY valid JSON
- No explanation text
"""
    
    res = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[
            {"role": "system", "content": system},
            {"role": "user", "content": task}
        ]
    )

    output = res.choices[0].message.content

    try:
        data = json.loads(output)

        # CHAT RESPONSE
        if data["type"] == "chat":
            speak(data["message"])
            return

        # PLAN EXECUTION
        if data["type"] == "plan":
            speak("Executing plan...")

            for step in data["steps"]:
                run_tool(step)
                time.sleep(1)

            speak("Task completed.")

    except Exception as e:
        speak("AI returned invalid format.")
        print(output)

# ================== WAKE LOOP ==================
def jarvis():
    speak("Jarvis online. Say 'jarvis' to activate.")

    while True:
        text = listen()

        if "jarvis" in text:
            speak("Yes sir?")
            command = listen()

            if "exit" in command:
                speak("Shutting down.")
                break

            # MEMORY UPDATE
            if "my name is" in command:
                name = command.replace("my name is", "").strip()
                memory["name"] = name
                save_memory(memory)
                speak(f"Stored. Hello {name}")

            ai_agent(command)

        time.sleep(0.5)

# ================== START ==================
if __name__ == "__main__":
    jarvis()