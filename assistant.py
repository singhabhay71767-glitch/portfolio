import datetime
import importlib.util
import os
import platform
import subprocess
import sys
import time
import webbrowser
from typing import Optional

try:
    import pyttsx3
except ImportError:  # pragma: no cover - optional dependency
    pyttsx3 = None

try:
    import speech_recognition as sr
except ImportError:  # pragma: no cover - optional dependency
    sr = None

try:
    import win32com.client as wincl
    import pythoncom
except ImportError:  # pragma: no cover - optional dependency
    wincl = None
    pythoncom = None


class VoiceAssistant:
    def __init__(self, name: str = "Drav"):
        self.name = name
        self.recognizer = sr.Recognizer() if sr else None
        self.speaker = None
        self.has_pyaudio = bool(importlib.util.find_spec("pyaudio"))
        self.has_sapi = wincl is not None and pythoncom is not None

        if pyttsx3:
            try:
                self.speaker = pyttsx3.init()
                self.speaker.setProperty("rate", 150)
            except Exception:  # pragma: no cover - runtime dependency may be missing
                self.speaker = None

        if wincl is not None and self.speaker is None:
            try:
                self.speaker = wincl.Dispatch("SAPI.SpVoice")
            except Exception:  # pragma: no cover - runtime dependency may be missing
                self.speaker = None

    def handle_command(self, command: str) -> str:
        text = (command or "").strip().lower()

        if not text:
            return "I didn't catch that. Please say again."

        if any(keyword in text for keyword in ["hello", "hi", "hey"]):
            return f"Hello! I am {self.name}, your desktop voice assistant."

        if "what time" in text:
            now = datetime.datetime.now().strftime("%I:%M %p")
            return f"The time is {now}."

        if "what date" in text or "today" in text:
            today = datetime.datetime.now().strftime("%A, %B %d, %Y")
            return f"Today is {today}."

        if "who are you" in text:
            return f"I am {self.name}, your personal desktop assistant."

        if "joke" in text:
            return "Why do developers prefer dark mode? Because light attracts bugs."

        if "open" in text or "launch" in text or "start" in text:
            target = self._extract_target(text)
            if target:
                return self._open_target(target)
            return "Please tell me which application or file to open."

        if "search" in text and ("web" in text or "internet" in text):
            query = self._extract_search_query(text)
            if query:
                webbrowser.open(f"https://www.google.com/search?q={query}")
                return f"Searching the web for {query}."
            return "Please provide a search query."

        if "shutdown" in text or "turn off computer" in text or "power off" in text:
            self._shutdown_system()
            return "Shutting down the computer."

        if "exit" in text or "bye" in text or "goodbye" in text:
            return "Goodbye!"

        return "Sorry, I didn't understand that command."

    def _extract_target(self, text: str) -> str:
        for prefix in ["open ", "launch ", "start ", "open the ", "launch the ", "start the "]:
            if text.startswith(prefix):
                return text[len(prefix):].strip()
        return text.replace("open", "", 1).replace("launch", "", 1).replace("start", "", 1).strip()

    def _extract_search_query(self, text: str) -> str:
        for prefix in [
            "search web for ",
            "search the web for ",
            "search internet for ",
            "search for ",
            "search web ",
            "search the web ",
            "search internet ",
        ]:
            if text.startswith(prefix):
                return text[len(prefix):].strip()
        return text.replace("search", "", 1).replace("web", "", 1).replace("internet", "", 1).strip()

    def _open_target(self, target: str) -> str:
        target = target.strip()
        if not target:
            return "Please tell me which application or file to open."

        if target.startswith(("http://", "https://")):
            webbrowser.open(target)
            return f"Opening {target}."

        if os.path.exists(target):
            try:
                os.startfile(target)
            except AttributeError:
                subprocess.Popen([target])
            return f"Opening {target}."

        app_map = {
            "notepad": "notepad.exe",
            "calculator": "calc.exe",
            "browser": "msedge.exe",
            "chrome": "chrome.exe",
            "edge": "msedge.exe",
            "explorer": "explorer.exe",
            "cmd": "cmd.exe",
            "terminal": "wt.exe",
            "paint": "mspaint.exe",
            "vscode": "code.exe",
            "visual studio code": "code.exe",
        }

        website_map = {
            "youtube": "https://www.youtube.com",
            "google": "https://www.google.com",
            "github": "https://github.com",
            "gmail": "https://mail.google.com",
        }

        if target in app_map:
            try:
                os.startfile(app_map[target])
                return f"Opening {target}."
            except AttributeError:
                subprocess.Popen(app_map[target])
                return f"Opening {target}."

        if target in website_map:
            webbrowser.open(website_map[target])
            return f"Opening {target}."

        return "I can open common apps like Notepad, Calculator, Browser, or websites like YouTube and GitHub."

    def _shutdown_system(self) -> None:
        if platform.system() == "Windows":
            os.system("shutdown /s /t 1")
        else:
            os.system("shutdown -h now")

    def get_voice_status(self) -> str:
        if sr is None and not self.has_sapi:
            return "Voice input is unavailable because SpeechRecognition is not installed."
        if not hasattr(sr, "Microphone") and not self.has_sapi:
            return "Voice input is unavailable because the microphone backend is not available."
        if wincl is None and pyttsx3 is None:
            return "Speech output is unavailable because no compatible speech engine is installed."
        if self.has_pyaudio:
            return "Voice support is available."
        if self.has_sapi:
            return "Voice support is available using Windows SAPI."
        return "Voice input is unavailable because PyAudio is not installed and Windows SAPI is unavailable."

    def speak(self, text: str) -> None:
        if self.speaker is None:
            return

        try:
            if hasattr(self.speaker, "Say"):
                self.speaker.Speak(text)
            elif hasattr(self.speaker, "say"):
                self.speaker.say(text)
                self.speaker.runAndWait()
        except Exception:
            pass

    def listen_for_command(self) -> Optional[str]:
        if self.has_pyaudio and sr and self.recognizer:
            try:
                with sr.Microphone() as source:
                    self.recognizer.adjust_for_ambient_noise(source, duration=0.5)
                    self.speak("Listening...")
                    audio = self.recognizer.listen(source, timeout=5, phrase_time_limit=5)
                return self.recognizer.recognize_google(audio)
            except Exception:
                pass

        if self.has_sapi:
            return self._listen_with_sapi()

        return None

    def _listen_with_sapi(self, timeout: int = 10) -> Optional[str]:
        if not wincl or not pythoncom:
            return None

        class SapiEvents:
            def __init__(self):
                self.text = None
                self.done = False

            def OnRecognition(self, StreamNumber, StreamPosition, RecognitionType, Result):
                try:
                    self.text = Result.PhraseInfo.GetText()
                    self.done = True
                except Exception:
                    self.text = None
                    self.done = True

        try:
            recognizer = wincl.Dispatch("SAPI.SpSharedRecognizer")
            context = recognizer.CreateRecoContext()
            grammar = context.CreateGrammar()
            grammar.DictationSetState(1)
            events = wincl.WithEvents(context, SapiEvents)

            start = time.time()
            while not getattr(events, "done", False) and time.time() - start < timeout:
                pythoncom.PumpWaitingMessages()
                time.sleep(0.05)

            grammar.DictationSetState(0)
            return getattr(events, "text", None)
        except Exception:
            return None

    def run(self, use_voice: Optional[bool] = None) -> None:
        if use_voice is None:
            use_voice = self.has_pyaudio or self.has_sapi

        self.speak(f"Hello! I am {self.name}, your desktop voice assistant.")
        print(f"Voice Assistant ready. Type a command or press Ctrl+C to exit.")
        print(self.get_voice_status())

        while True:
            try:
                if use_voice:
                    if not self.has_pyaudio and self.has_sapi:
                        print("Using Windows SAPI for voice recognition.")
                    command = self.listen_for_command()
                    if not command:
                        print("No voice input detected. Falling back to text input.")
                        use_voice = False
                        continue
                    print(f"Heard: {command}")
                else:
                    command = input("You: ")
            except KeyboardInterrupt:
                break

            if command is None:
                continue

            if command.lower() in {"exit", "quit", "bye", "goodbye"}:
                self.speak("Goodbye!")
                break

            response = self.handle_command(command)
            print(f"{self.name}: {response}")
            self.speak(response)


if __name__ == "__main__":
    assistant = VoiceAssistant()
    assistant.run()
