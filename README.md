# Drav Voice Assistant

A simple Python voice assistant inspired by Jarvis/Nova-style desktop control.

## Features
- Greet the user
- Tell the current time and date
- Open common desktop apps
- Search the web
- Shut down the computer

## Run
```powershell
& "C:/Users/Radhe Radhe/AppData/Local/Programs/Python/Python314/python.exe" assistant.py
```

## Voice support
This version uses Windows speech support for spoken replies and can work with SpeechRecognition for microphone input when available. For the best experience on Windows, make sure:

- your microphone is connected and not muted
- Windows Sound Settings allow microphone access for Python
- you are running the assistant from a normal PowerShell window

If you want to use live voice commands, you can also install:

```powershell
pip install SpeechRecognition pyttsx3
```

## Test
```powershell
& "C:/Users/Radhe Radhe/AppData/Local/Programs/Python/Python314/python.exe" -m unittest discover -s tests -v
```
