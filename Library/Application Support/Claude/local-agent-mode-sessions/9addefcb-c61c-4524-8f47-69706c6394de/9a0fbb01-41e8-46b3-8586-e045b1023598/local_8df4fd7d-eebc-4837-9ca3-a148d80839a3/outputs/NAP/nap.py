#!/usr/bin/env python3
"""
NAP — Voice Assistant
Listens for a wake word, transcribes your speech,
processes commands, and speaks back using ElevenLabs.

Integrates with Gmail for email commands.

Usage:
    python nap.py
"""

import os
import sys
import struct
import wave
import time
import json
import tempfile
import threading
from pathlib import Path

# ── Load environment ───────────────────────────────
from dotenv import load_dotenv
load_dotenv()

ELEVENLABS_API_KEY = os.getenv("ELEVENLABS_API_KEY")
PICOVOICE_ACCESS_KEY = os.getenv("PICOVOICE_ACCESS_KEY")
GOOGLE_CREDENTIALS_PATH = os.getenv("GOOGLE_CREDENTIALS_PATH", "credentials.json")
ELEVENLABS_VOICE_ID = os.getenv("ELEVENLABS_VOICE_ID", "21m00Tcm4TlvDq8ikWAM")
WAKE_WORD = os.getenv("WAKE_WORD", "computer")

# ── Colors ─────────────────────────────────────────
G = "\033[92m"   # green
R = "\033[91m"   # red
Y = "\033[93m"   # yellow
C = "\033[96m"   # cyan
B = "\033[1m"    # bold
W = "\033[0m"    # reset


# ═══════════════════════════════════════════════════
#  GMAIL HELPER
# ═══════════════════════════════════════════════════
class GmailHelper:
    """Handles Gmail API authentication and operations."""

    SCOPES = ["https://www.googleapis.com/auth/gmail.readonly",
              "https://www.googleapis.com/auth/gmail.send"]

    def __init__(self, credentials_path):
        self.credentials_path = credentials_path
        self.service = None
        self.creds = None

    def authenticate(self):
        """Authenticate with Gmail API using OAuth."""
        from google.oauth2.credentials import Credentials
        from google_auth_oauthlib.flow import InstalledAppFlow
        from google.auth.transport.requests import Request
        from googleapiclient.discovery import build

        token_path = Path(self.credentials_path).parent / "token.json"

        if token_path.exists():
            self.creds = Credentials.from_authorized_user_file(str(token_path), self.SCOPES)

        if not self.creds or not self.creds.valid:
            if self.creds and self.creds.expired and self.creds.refresh_token:
                self.creds.refresh(Request())
            else:
                flow = InstalledAppFlow.from_client_secrets_file(self.credentials_path, self.SCOPES)
                self.creds = flow.run_local_server(port=0)
            with open(token_path, "w") as token:
                token.write(self.creds.to_json())

        self.service = build("gmail", "v1", credentials=self.creds)
        print(f"  {G}✓ Gmail authenticated{W}")
        return True

    def get_unread_count(self):
        """Get count of unread emails."""
        results = self.service.users().messages().list(
            userId="me", q="is:unread", maxResults=100
        ).execute()
        messages = results.get("messages", [])
        return len(messages)

    def get_recent_emails(self, count=5):
        """Get recent email subjects and senders."""
        results = self.service.users().messages().list(
            userId="me", maxResults=count
        ).execute()
        messages = results.get("messages", [])

        emails = []
        for msg in messages:
            detail = self.service.users().messages().get(
                userId="me", id=msg["id"], format="metadata",
                metadataHeaders=["Subject", "From"]
            ).execute()
            headers = {h["name"]: h["value"] for h in detail["payload"]["headers"]}
            emails.append({
                "subject": headers.get("Subject", "(no subject)"),
                "from": headers.get("From", "unknown"),
                "snippet": detail.get("snippet", "")
            })
        return emails


# ═══════════════════════════════════════════════════
#  TEXT-TO-SPEECH (ElevenLabs)
# ═══════════════════════════════════════════════════
def speak(text):
    """Convert text to speech using ElevenLabs and play it."""
    import requests
    import sounddevice as sd
    import numpy as np

    print(f"  {C}🔊 Speaking: {text[:80]}...{W}" if len(text) > 80 else f"  {C}🔊 Speaking: {text}{W}")

    url = f"https://api.elevenlabs.io/v1/text-to-speech/{ELEVENLABS_VOICE_ID}"
    headers = {
        "xi-api-key": ELEVENLABS_API_KEY,
        "Content-Type": "application/json"
    }
    payload = {
        "text": text,
        "model_id": "eleven_turbo_v2_5",
        "voice_settings": {
            "stability": 0.4,
            "similarity_boost": 0.8,
            "style": 0.3,
            "use_speaker_boost": True
        }
    }

    try:
        resp = requests.post(url, json=payload, headers=headers, timeout=30)
        if resp.status_code == 200:
            # Save to temp file and play
            with tempfile.NamedTemporaryFile(suffix=".mp3", delete=False) as f:
                f.write(resp.content)
                temp_path = f.name

            # Play using system command (cross-platform fallback)
            if sys.platform == "darwin":
                os.system(f"afplay {temp_path}")
            elif sys.platform == "linux":
                os.system(f"mpg123 -q {temp_path} 2>/dev/null || ffplay -nodisp -autoexit {temp_path} 2>/dev/null")
            else:
                os.system(f"start {temp_path}")

            os.unlink(temp_path)
        else:
            print(f"  {R}✗ ElevenLabs error: {resp.status_code}{W}")
    except Exception as e:
        print(f"  {R}✗ Speech error: {e}{W}")


# ═══════════════════════════════════════════════════
#  COMMAND PROCESSOR
# ═══════════════════════════════════════════════════
def process_command(text, gmail):
    """Process a voice command and return a response."""
    text_lower = text.lower().strip()

    # ── Email commands ───────────────────────────
    if any(word in text_lower for word in ["email", "mail", "inbox", "unread"]):
        if not gmail or not gmail.service:
            return "Gmail is not connected. Please check your credentials."

        if "unread" in text_lower or "how many" in text_lower:
            count = gmail.get_unread_count()
            return f"You have {count} unread emails."

        elif "read" in text_lower or "latest" in text_lower or "recent" in text_lower:
            emails = gmail.get_recent_emails(3)
            if not emails:
                return "Your inbox is empty."
            response = f"Here are your {len(emails)} most recent emails. "
            for i, email in enumerate(emails, 1):
                sender = email["from"].split("<")[0].strip()
                response += f"Email {i}: From {sender}, subject: {email['subject']}. "
            return response

        else:
            count = gmail.get_unread_count()
            return f"You have {count} unread emails. Say 'read my emails' to hear them."

    # ── Time ─────────────────────────────────────
    elif any(word in text_lower for word in ["time", "clock", "hour"]):
        from datetime import datetime
        now = datetime.now()
        return f"It's {now.strftime('%I:%M %p')} on {now.strftime('%A, %B %d')}."

    # ── Greeting ─────────────────────────────────
    elif any(word in text_lower for word in ["hello", "hi ", "hey", "good morning", "good evening"]):
        return "Hello! I'm NAP, your voice assistant. How can I help?"

    # ── Help ──────────────────────────────────────
    elif "help" in text_lower or "what can you do" in text_lower:
        return ("I can check your emails, tell you the time, "
                "and more features are coming soon. Just speak after the wake word!")

    # ── Stop ─────────────────────────────────────
    elif any(word in text_lower for word in ["stop", "quit", "exit", "goodbye", "shut down"]):
        speak("Goodbye!")
        sys.exit(0)

    # ── Default ──────────────────────────────────
    else:
        return f"I heard: {text}. I'm not sure how to help with that yet."


# ═══════════════════════════════════════════════════
#  WAKE WORD + LISTEN LOOP
# ═══════════════════════════════════════════════════
def main():
    print(f"\n{B}{'═'*50}")
    print(f"  NAP — Voice Assistant")
    print(f"{'═'*50}{W}\n")

    # ── Validate env ─────────────────────────────
    missing = []
    if not ELEVENLABS_API_KEY or ELEVENLABS_API_KEY.startswith("PASTE"):
        missing.append("ELEVENLABS_API_KEY")
    if not PICOVOICE_ACCESS_KEY or PICOVOICE_ACCESS_KEY.startswith("PASTE"):
        missing.append("PICOVOICE_ACCESS_KEY")

    if missing:
        print(f"  {R}✗ Missing API keys in .env file:{W}")
        for key in missing:
            print(f"    {Y}→ {key}{W}")
        print(f"\n  {C}Open the .env file and paste your keys.{W}\n")
        sys.exit(1)

    # ── Init Gmail ───────────────────────────────
    gmail = None
    if os.path.exists(GOOGLE_CREDENTIALS_PATH):
        print(f"  {C}Connecting to Gmail...{W}")
        try:
            gmail = GmailHelper(GOOGLE_CREDENTIALS_PATH)
            gmail.authenticate()
        except Exception as e:
            print(f"  {Y}⚠ Gmail setup failed: {e}{W}")
            print(f"  {Y}  (Email commands won't work, but NAP will still run){W}")
            gmail = None
    else:
        print(f"  {Y}⚠ No credentials.json found — email features disabled{W}")

    # ── Init Porcupine (wake word) ───────────────
    print(f"  {C}Loading wake word detector...{W}")
    try:
        import pvporcupine
        import pyaudio

        porcupine = pvporcupine.create(
            access_key=PICOVOICE_ACCESS_KEY,
            keywords=[WAKE_WORD]
        )

        pa = pyaudio.PyAudio()
        audio_stream = pa.open(
            rate=porcupine.sample_rate,
            channels=1,
            format=pyaudio.paInt16,
            input=True,
            frames_per_buffer=porcupine.frame_length
        )

        print(f"  {G}✓ Wake word detector ready{W}")
        print(f"  {G}✓ Listening for '{WAKE_WORD}'...{W}")

    except ImportError as e:
        print(f"  {R}✗ Missing library: {e}{W}")
        print(f"  {Y}  Run: pip install -r requirements.txt{W}")
        sys.exit(1)
    except Exception as e:
        print(f"  {R}✗ Wake word init failed: {e}{W}")
        sys.exit(1)

    # ── Init Cheetah (speech-to-text) ────────────
    print(f"  {C}Loading speech-to-text...{W}")
    try:
        import pvcheetah
        cheetah = pvcheetah.create(access_key=PICOVOICE_ACCESS_KEY)
        print(f"  {G}✓ Speech-to-text ready{W}")
    except ImportError:
        print(f"  {Y}⚠ pvcheetah not installed — using basic mode{W}")
        cheetah = None
    except Exception as e:
        print(f"  {Y}⚠ STT init failed: {e}{W}")
        cheetah = None

    # ── Main loop ────────────────────────────────
    print(f"\n  {B}{G}🎙  NAP is running!{W}")
    print(f"  {C}Say '{WAKE_WORD}' to activate, then speak your command.{W}")
    print(f"  {C}Press Ctrl+C to quit.{W}\n")

    speak("NAP is ready. Say the wake word to begin.")

    try:
        while True:
            # Read audio frame
            pcm = audio_stream.read(porcupine.frame_length, exception_on_overflow=False)
            pcm = struct.unpack_from("h" * porcupine.frame_length, pcm)

            # Check for wake word
            keyword_index = porcupine.process(pcm)

            if keyword_index >= 0:
                print(f"\n  {G}🟢 Wake word detected!{W}")
                speak("I'm listening.")

                if cheetah:
                    # ── Record with Cheetah STT ──────
                    print(f"  {C}🎤 Listening...{W}")
                    transcript = ""
                    silence_frames = 0
                    max_silence = 30  # ~1.5 seconds of silence to stop

                    while True:
                        pcm = audio_stream.read(cheetah.frame_length, exception_on_overflow=False)
                        pcm = struct.unpack_from("h" * cheetah.frame_length, pcm)
                        partial, is_endpoint = cheetah.process(pcm)
                        transcript += partial

                        if is_endpoint:
                            final = cheetah.flush()
                            transcript += final
                            break

                        # Basic silence detection
                        energy = sum(abs(s) for s in pcm) / len(pcm)
                        if energy < 200:
                            silence_frames += 1
                        else:
                            silence_frames = 0

                        if silence_frames > max_silence and len(transcript) > 0:
                            final = cheetah.flush()
                            transcript += final
                            break

                    transcript = transcript.strip()
                    if transcript:
                        print(f"  {B}📝 You said: {transcript}{W}")
                        response = process_command(transcript, gmail)
                        speak(response)
                    else:
                        print(f"  {Y}  (didn't catch that){W}")
                        speak("Sorry, I didn't catch that. Try again.")

                else:
                    # ── Fallback: record WAV for external STT ──
                    print(f"  {Y}⚠ No STT available — recording 5 seconds of audio{W}")
                    frames = []
                    for _ in range(0, int(porcupine.sample_rate / porcupine.frame_length * 5)):
                        data = audio_stream.read(porcupine.frame_length, exception_on_overflow=False)
                        frames.append(data)

                    # Save WAV
                    wav_path = "last_command.wav"
                    with wave.open(wav_path, "wb") as wf:
                        wf.setnchannels(1)
                        wf.setsampwidth(pa.get_sample_size(pyaudio.paInt16))
                        wf.setframerate(porcupine.sample_rate)
                        wf.writeframes(b"".join(frames))

                    print(f"  {C}  Saved audio to {wav_path}{W}")
                    speak("I recorded your command but speech-to-text isn't available. "
                          "Install pvcheetah to enable it.")

    except KeyboardInterrupt:
        print(f"\n\n  {Y}NAP shutting down...{W}\n")
    finally:
        audio_stream.close()
        pa.terminate()
        porcupine.delete()
        if cheetah:
            cheetah.delete()


if __name__ == "__main__":
    main()
