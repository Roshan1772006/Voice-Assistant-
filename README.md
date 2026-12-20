
# Voice Assistant

A Python-based AI voice assistant featuring speech-to-text, natural language processing, task automation, and hands-free voice responses.

## Features
- **Speech Recognition:** Captures and transcribes spoken commands from the microphone.
- **Voice Synthesis:** Responds hands-free using text-to-speech.
- **Task Automation:** Opens apps, checks system info, searches the web, and handles routine commands.
- **Extensible Commands:** Modular structure for adding custom intents or LLM-backed replies.

## Project Structure
```text
Voice-Assistant-/
├── main.py
├── requirements.txt
└── README.md

```

## Setup & Installation

1. Clone the repository:
```bash
git clone [https://github.com/Roshan1772006/Voice-Assistant-.git](https://github.com/Roshan1772006/Voice-Assistant-.git)
cd Voice-Assistant-

```


2. Create and activate a virtual environment:
```bash
python -m venv .venv
# Windows
.venv\Scripts\activate
# macOS / Linux
source .venv/bin/activate

```


3. Install dependencies:
```bash
pip install -r requirements.txt

```



## Usage

```bash
python main.py

```

## Configuration

Store API keys or audio settings in a local `.env` file (do not commit `.env` to Git):

```env
OPENAI_API_KEY=your_api_key_here

```

## Roadmap

* [ ] Add wake-word detection
* [ ] Support offline STT/TTS models
* [ ] Add unit tests for command handlers


