# Voice & Speech Features Guide

## Where Voice Features Are Located

### 1. **Voice Input (Speech-to-Text)** 🎤
**Location in GUI:** Left sidebar - Blue "🎤 Voice" button

**How to use:**
- Click the "🎤 Voice" button
- The circle will turn blue and show "Listening..."
- Speak into your microphone
- Your speech will be converted to text and sent automatically
- Click "⏹ Stop" to cancel listening

**Code Location:**
- GUI Button: `gui/app.py` - `_toggle_voice_input()` method (line ~330)
- Speech Recognition: `services/speech/speech_service.py` - `listen()` method (line 58)
- Uses: `speech_recognition` library with Google's speech recognition API

### 2. **Text-to-Speech (TTS)** 🔊
**Location in GUI:** Left sidebar - "🔊 TTS: ON/OFF" toggle button

**How to use:**
- Click the TTS button to toggle text-to-speech on/off
- When ON (green): AI responses will be spoken aloud
- When OFF (gray): AI responses will only appear in text

**Code Location:**
- GUI Toggle: `gui/app.py` - `_toggle_tts()` method (line ~310)
- TTS Implementation: `services/speech/speech_service.py` - `speak()` method (line 46)
- Uses: `pyttsx3` library for offline text-to-speech

### 3. **Text Input** ⌨️
**Location in GUI:** Bottom right - Text input field

**How to use:**
- Type your message in the text field
- Press Enter or click "Send" button
- Your message will be processed and AI will respond

**Code Location:**
- GUI Input: `gui/app.py` - `_send_message()` method (line ~350)
- Processing: `core/jarvis.py` - `process_input()` method (line 101)

## File Locations Summary

### Main Files:
1. **GUI with Voice Controls:** `gui/app.py`
   - Voice input button and handler
   - TTS toggle button
   - Voice listening thread

2. **Speech Service:** `services/speech/speech_service.py`
   - `speak(text)` - Converts text to speech
   - `listen(timeout)` - Converts speech to text
   - Uses pyttsx3 (TTS) and speech_recognition (STT)

3. **Main Application:** `main.py`
   - Initializes speech service
   - Connects GUI to speech features

4. **Core JARVIS:** `core/jarvis.py`
   - Processes input (text or voice)
   - Can speak responses (controlled by GUI in GUI mode)

## Requirements

Make sure you have these installed:
```bash
pip install pyttsx3 speechrecognition
```

**Note:** 
- TTS (pyttsx3) works offline
- Speech Recognition uses Google's API (requires internet connection)
- Microphone access may require permissions on your system

## Features

✅ **Voice Input** - Click microphone button to speak
✅ **Text Input** - Type in the text field
✅ **Text-to-Speech** - Toggle AI voice responses on/off
✅ **Visual Feedback** - Circle changes color when listening/speaking
✅ **Auto-send** - Voice input automatically sends after recognition

