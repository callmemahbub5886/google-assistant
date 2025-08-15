import speech_recognition as sr
from gtts import gTTS
import os
import webbrowser
import datetime
import tempfile
import subprocess
import re

# ---------------------------
#  SPEAK FUNCTION
# ---------------------------
def speak(text):
    # স্পেশাল ক্যারেক্টার মুছে ফেলা
    text = re.sub(r'[^A-Za-z0-9.,!? ]+', '', text).strip()
    print(f"Assistant: {text}")
    
    # TTS তৈরি ও প্লে করা
    tts = gTTS(text=text, lang='en')
    tmp_file = os.path.join(tempfile.gettempdir(), "assistant_speak.mp3")
    tts.save(tmp_file)
    
    # মাইক্রোফোন OFF (না শোনা)
    global listening
    listening = False
    
    if os.name == 'nt':  # Windows
        os.system(f'start /min {tmp_file}')
    else:  # Linux/macOS
        subprocess.call(['mpg123', tmp_file])
    
    # মাইক্রোফোন আবার ON
    listening = True

# ---------------------------
#  LISTEN FUNCTION
# ---------------------------
def listen():
    r = sr.Recognizer()
    with sr.Microphone() as source:
        print("🎤 Listening...")
        r.pause_threshold = 1
        try:
            audio = r.listen(source, timeout=5)
        except sr.WaitTimeoutError:
            return ""
    try:
        query = r.recognize_google(audio)
        print(f"🗣 You said: {query}")
        return query.lower()
    except sr.UnknownValueError:
        speak("Sorry, I didn't catch that.")
        return ""
    except sr.RequestError:
        speak("Speech recognition service is down.")
        return ""

# ---------------------------
#  HANDLE COMMANDS
# ---------------------------
def handle_command(cmd):
    if "time" in cmd:
        time_str = datetime.datetime.now().strftime("%I:%M %p")
        speak(f"The time is {time_str}")

    elif "date" in cmd:
        date_str = datetime.datetime.now().strftime("%A, %B %d, %Y")
        speak(f"Today is {date_str}")

    elif "open google" in cmd:
        speak("Opening Google")
        webbrowser.open("https://google.com")

    elif "open youtube" in cmd:
        speak("Opening YouTube")
        webbrowser.open("https://youtube.com")

    elif "search" in cmd:
        query = cmd.replace("search", "").strip()
        if query:
            speak(f"Searching for {query}")
            webbrowser.open(f"https://www.google.com/search?q={query}")
        else:
            speak("What should I search for?")

    elif "exit" in cmd or "quit" in cmd or "stop" in cmd:
        speak("Goodbye!")
        exit()

    else:
        speak("I heard you, but I am not sure how to respond. Try: time, date, open Google, open YouTube, search <query>, exit.")

# ---------------------------
#  MAIN LOOP
# ---------------------------
if __name__ == "__main__":
    listening = True
    speak("Hi, I am Google, your personal assistant. How can I help you today?")
    
    while True:
        if listening:
            command = listen()
            if command:
                handle_command(command)
