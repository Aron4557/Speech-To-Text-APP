

# Speech-To-Text App — Eluwa Special School

A desktop live speech transcription tool built for **Eluwa Special School**, designed to assist deaf students in the classroom by converting teacher speech to on-screen text in real time.

---

## Purpose

Teachers speak normally — the app transcribes their words instantly on screen, allowing deaf students to follow lessons without an interpreter.

---

## Features

- Live microphone transcription displayed in large readable text
- Runs fully offline — no internet required during class
- Real-time word count
- Export transcript to PDF for student reference after class
- Clean, high-contrast dark UI optimized for classroom display

---

## Prerequisites

- Python 3.9+
- A working microphone

---

## Installation

```bash
git clone https://github.com/Aron4557/Speech-To-Text-APP.git
cd Speech-To-Text-APP
pip install faster-whisper sounddevice numpy fpdf2
```

---

## Running

```bash
python main.py
```

1. Click **▶ START** to begin recording
2. Speak — transcript appears in real time on screen
3. Click **■ STOP** to stop recording
4. Click **↓ EXPORT PDF** to save transcript for students

---

## Tech Stack

| | |
|---|---|
| UI | Python Tkinter |
| Transcription | Faster-Whisper (OpenAI Whisper — CPU) |
| Audio Capture | sounddevice |
| PDF Export | fpdf2 |

---

## Notes

- First run downloads the Whisper model (~75MB) automatically
- Fully offline after first download
- Optimized for English classroom use
