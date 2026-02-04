# JARVIS AI Assistant

A Python-based AI assistant with a modern GUI interface and local AI capabilities (no API calls required).

## Features

- 🎨 **Modern GUI Interface** - Beautiful, user-friendly graphical interface built with tkinter
- 🤖 **Local AI** - Intelligent responses using pattern matching and context awareness (no API keys needed)
- 💾 **Memory System** - Remembers conversations and user preferences
- 🎤 **Speech Support** - Optional text-to-speech capabilities
- 🔌 **Extensible** - Plugin-based capability system

## Installation

1. Install dependencies:
```bash
pip install -r requirements.txt
```

2. Note: `tkinter` comes with Python by default. If you encounter issues:
   - **Linux**: Install `python3-tk` package
   - **Windows/Mac**: Should work out of the box

## Usage

### GUI Mode (Default)
Run the application with the graphical interface:
```bash
python main.py
```

### Console Mode
Run in terminal/console mode:
```bash
python main.py --console
```

## How It Works

### Local AI Provider
The local AI uses:
- **Pattern Matching** - Recognizes common queries and responds appropriately
- **Context Awareness** - Uses conversation history to provide relevant responses
- **Rule-Based Intelligence** - Handles greetings, questions, math, and more
- **No Internet Required** - All processing happens locally

### Supported Features
- Greetings and farewells
- Questions (what, how, why, when, where)
- Mathematical calculations
- General conversation
- Code generation (basic templates)
- Context-aware responses

## Project Structure

```
jarvis/
├── main.py                 # Entry point
├── gui/                    # GUI components
│   └── app.py              # Main GUI application
├── services/
│   └── ai/
│       ├── local_ai_provider.py  # Local AI (no APIs)
│       └── openai_provider.py    # Optional OpenAI provider
├── core/                   # Core JARVIS logic
├── memory/                 # Memory management
├── capabilities/           # Plugin system
└── config/                 # Configuration
```

## Customization

You can extend the local AI by modifying `services/ai/local_ai_provider.py`:
- Add new patterns to the knowledge base
- Create custom response handlers
- Enhance context understanding

## Requirements

- Python 3.7+
- tkinter (usually included with Python)
- See `requirements.txt` for other dependencies

## License

This project is part of your personal projects collection.

