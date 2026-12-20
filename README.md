# AI Voice Assistant for Windows

This project is a modular Python 3.10+ desktop voice assistant for Windows 10/11. It listens for wake words such as `Jarvis`, `Assistant`, or `Computer`, recognizes English commands, speaks responses, opens apps and websites, reports system status, manages notes and tasks, and can use an OpenAI-compatible chat API.

## Architecture

The assistant is split into clear modules:

- `assistant/speech.py`: microphone setup, noise calibration, continuous listening, wake-word detection, and speech recognition error handling.
- `assistant/tts.py`: natural text-to-speech with adjustable speed, volume, and voice profile.
- `assistant/commands.py`: command processing and intent routing.
- `assistant/actions.py`: application control, website automation, system actions, file management, and web intelligence.
- `assistant/productivity.py`: notes, reminders, and to-do lists.
- `assistant/ai_chat.py`: OpenAI-compatible chat with conversation context.
- `assistant/security.py`: authorization and confirmation for critical commands.
- `assistant/gui.py`: Tkinter GUI showing status, recognized text, responses, system status, and command history.
- `assistant/logger.py`: command logging to `logs/commands.log`.

The flow is:

1. The GUI starts a background listener thread.
2. `SpeechRecognizer` listens to the microphone and filters ambient noise.
3. Wake words activate commands, unless a confirmation is pending.
4. `CommandProcessor` interprets the text.
5. `ActionExecutor` performs the requested action.
6. `TextToSpeech` speaks the response.
7. The GUI updates command history and status.

## Python Compatibility

Use Python `3.10`, `3.11`, or `3.12` on Windows 10/11.

## Installation

Create and activate a virtual environment:

```powershell
cd D:\coding\Python\voice_assistant
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
```

If `PyAudio` fails to install, try:

```powershell
pip install pipwin
pipwin install pyaudio
```

Or install the matching PyAudio wheel for your Python version from a trusted Windows wheel source.

## Optional AI Chat Setup

Set these environment variables before running:

```powershell
$env:OPENAI_API_KEY="your_api_key"
$env:OPENAI_BASE_URL="https://api.openai.com/v1"
$env:OPENAI_MODEL="gpt-4o-mini"
```

Any OpenAI-compatible endpoint can be used by changing `OPENAI_BASE_URL` and `OPENAI_MODEL`.

## Optional Security Setup

Critical actions ask for confirmation. To require an authorization phrase first:

```powershell
$env:ASSISTANT_REQUIRE_AUTH="true"
$env:ASSISTANT_AUTH_PHRASE="authorize jarvis"
```

Then say: `Jarvis authorize jarvis`.

## Run

```powershell
python main.py
```

Example commands:

- `Jarvis open Chrome`
- `Jarvis launch VS Code`
- `Jarvis close Calculator`
- `Jarvis terminate Spotify`
- `Jarvis open YouTube`
- `Jarvis go to GitHub`
- `Jarvis search Python tutorials`
- `Jarvis search Wikipedia for Alan Turing`
- `Jarvis tell me the time`
- `Jarvis weather in Delhi`
- `Jarvis latest news headlines`
- `Jarvis battery status`
- `Jarvis CPU usage`
- `Jarvis RAM usage`
- `Jarvis volume up`
- `Jarvis mute`
- `Jarvis open Downloads`
- `Jarvis create folder test project`
- `Jarvis search files for resume`
- `Jarvis create note remember to revise Python`
- `Jarvis read notes`
- `Jarvis add todo finish assignment`
- `Jarvis read todo list`
- `Jarvis ask AI explain recursion in Python`

## Critical Commands

The assistant requires a spoken confirmation for:

- Shutdown
- Restart
- Sleep
- Lock screen
- Delete folder
- Force terminate application

Example:

```text
Jarvis shutdown PC
Assistant: Please say confirm if you want me to shutdown.
Jarvis confirm
```

## Application Control Notes

Some apps must be available on PATH. If `VS Code`, `Spotify`, or `WhatsApp` does not open, either install the app normally or update `APP_COMMANDS` in `assistant/config.py` with the full executable path.

## Troubleshooting

No microphone detected:

- Check Windows input settings.
- Make sure another app is not exclusively using the microphone.
- Reinstall `SpeechRecognition` and `PyAudio`.

Speech recognition fails:

- Check internet access because Google speech recognition needs the network.
- Speak after the wake word: `Jarvis open notepad`.
- Reduce background noise.

Application path not found:

- Add the application to PATH.
- Update `APP_COMMANDS` in `assistant/config.py`.

Internet unavailable:

- Web search, weather, news, Wikipedia, and AI chat will fail until the connection returns.

Brightness does not change:

- Windows brightness control depends on laptop hardware and WMI support. It may not work on external monitors.

AI chat not working:

- Set `OPENAI_API_KEY`.
- Verify `OPENAI_BASE_URL` and `OPENAI_MODEL`.

## Performance Tips

- Keep the GUI running in the background.
- Use short commands after the wake word.
- Avoid running multiple microphone-heavy apps at the same time.
- The listener thread uses blocking microphone reads to keep CPU usage low.

## Future Enhancements

- Face recognition login.
- Home automation.
- Smart device control.
- Mobile companion app.
- Custom local AI model integration.
- Better voice biometrics.
- Calendar and email integrations.

