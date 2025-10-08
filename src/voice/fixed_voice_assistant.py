#!/usr/bin/env python3
"""
Fixed Voice Assistant with proper microphone detection
"""

import asyncio
import speech_recognition as sr
import pyttsx3
from datetime import datetime
from pathlib import Path
from typing import Optional

class FixedVoiceAssistant:
    """Voice assistant with proper microphone handling"""

    def __init__(self, project_root: str):
        self.project_root = Path(project_root)
        self.is_listening = False
        self.tts_engine = None
        self.recognizer = sr.Recognizer()
        self.microphone = None

        # Setup TTS and microphone
        self.setup_tts()
        self.setup_microphone()

        # Command mappings
        self.command_mappings = {
            'brain dump': '/brain-dump',
            'capture thoughts': '/brain-dump',
            'voice note': '/brain-dump',
            'morning checkin': '/morning-checkin',
            'start day': '/morning-checkin',
            'plan day': '/plan-day',
            'daily planning': '/plan-day',
            'add victory': '/add-victory',
            'record win': '/add-victory',
            'recommend': '/recommend',
            'what should i do': '/recommend',
            'afternoon checkin': '/afternoon-checkin',
            'evening checkin': '/evening-checkin',
            'end of day': '/end-of-day-checkout',
            'skill status': '/skill-status',
            'daily brief': '/daily-brief'
        }

    def setup_tts(self):
        """Setup Text-to-Speech"""
        try:
            self.tts_engine = pyttsx3.init()
            self.tts_engine.setProperty('rate', 180)
            print("SUCCESS: TTS engine initialized")
        except Exception as e:
            print(f"WARNING: TTS failed: {e}")

    def setup_microphone(self):
        """Setup microphone with proper device selection"""
        try:
            # List available microphones
            mic_list = sr.Microphone.list_microphone_names()
            print("Available microphones:")
            for i, name in enumerate(mic_list):
                print(f"  {i}: {name}")

            # Try to find a good microphone
            preferred_mics = ['HD Pro Webcam C920', 'Krisp Microphone']
            mic_index = None

            for i, name in enumerate(mic_list):
                for preferred in preferred_mics:
                    if preferred in name:
                        mic_index = i
                        print(f"SELECTED: Microphone {i}: {name}")
                        break
                if mic_index is not None:
                    break

            # Initialize microphone
            if mic_index is not None:
                self.microphone = sr.Microphone(device_index=mic_index)
            else:
                self.microphone = sr.Microphone()  # Use default

            # Calibrate for ambient noise
            print("Calibrating microphone for ambient noise...")
            with self.microphone as source:
                self.recognizer.adjust_for_ambient_noise(source, duration=2)

            print("SUCCESS: Microphone calibrated")

        except Exception as e:
            print(f"ERROR: Microphone setup failed: {e}")
            self.microphone = None

    async def speak(self, text: str):
        """Speak text using TTS"""
        print(f"SPEAKING: {text}")
        if self.tts_engine:
            try:
                self.tts_engine.say(text)
                self.tts_engine.runAndWait()
            except Exception as e:
                print(f"TTS error: {e}")

    def listen_for_speech(self, timeout: int = 10) -> Optional[str]:
        """Listen for speech with proper error handling"""
        if not self.microphone:
            print("ERROR: No microphone available")
            return None

        try:
            print("LISTENING... (speak now)")
            with self.microphone as source:
                # Listen for audio with timeout
                audio = self.recognizer.listen(source, timeout=timeout, phrase_time_limit=15)

            print("PROCESSING speech...")

            # Try Google Speech Recognition
            try:
                text = self.recognizer.recognize_google(audio)
                print(f"RECOGNIZED: {text}")
                return text.lower()
            except sr.RequestError as e:
                print(f"Google API error: {e}")
                return None
            except sr.UnknownValueError:
                print("Could not understand speech")
                return None

        except sr.WaitTimeoutError:
            print("TIMEOUT: No speech detected")
            return None
        except Exception as e:
            print(f"ERROR: Speech recognition failed: {e}")
            return None

    def match_voice_to_command(self, transcription: str) -> Optional[str]:
        """Match voice input to slash command"""
        if not transcription:
            return None

        text_lower = transcription.lower().strip()

        # Direct command mapping
        for trigger, command in self.command_mappings.items():
            if trigger in text_lower:
                return command

        return None

    async def handle_brain_dump(self, transcription: str) -> str:
        """Handle voice brain dump"""
        try:
            # Extract content (remove command trigger)
            content = transcription
            for trigger in ['brain dump', 'capture thoughts', 'voice note']:
                content = content.replace(trigger, '').strip()

            if not content:
                return "No brain dump content detected. Please speak your thoughts after the command."

            # Create brain dump file
            timestamp = datetime.now().strftime("%Y-%m-%d-%H%M")
            topic = self.extract_topic_from_text(content)

            brain_dump_dir = self.project_root / "journal" / "brain"
            brain_dump_dir.mkdir(parents=True, exist_ok=True)

            brain_dump_path = brain_dump_dir / f"braindump-{timestamp}-{topic}.md"
            await self.create_brain_dump_file(brain_dump_path, content, source="voice")

            return f"Brain dump saved successfully. File: {brain_dump_path.name}"

        except Exception as e:
            return f"Error processing brain dump: {str(e)}"

    def extract_topic_from_text(self, text: str, max_words: int = 3) -> str:
        """Extract topic from text for filename"""
        import re
        words = re.findall(r'\b\w+\b', text.lower())
        if not words:
            return "voice-note"

        skip_words = {'this', 'is', 'a', 'the', 'and', 'or', 'but', 'so', 'i', 'we', 'you', 'that', 'with', 'for', 'on', 'at', 'by', 'from', 'to', 'in', 'of', 'it', 'be', 'have', 'do', 'will', 'would', 'could', 'should', 'can', 'may', 'might'}
        meaningful_words = [w for w in words[:10] if w not in skip_words and len(w) > 2]
        topic_words = meaningful_words[:max_words] if meaningful_words else words[:max_words]
        return "-".join(topic_words)

    async def create_brain_dump_file(self, file_path: Path, content: str, source: str = "voice"):
        """Create brain dump file with proper metadata"""
        date_str = datetime.now().strftime("%Y-%m-%d")
        time_str = datetime.now().strftime("%H:%M")
        full_timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        topic = self.extract_topic_from_text(content)

        metadata = f"""---
date: {date_str}
time: {time_str}
type: braindump
source: {source}
topic: {topic}
tags: []
status: raw
privacy: private
---

# Brain Dump: {topic.replace('-', ' ').title()}

{content.strip()}

---
*Voice input - {full_timestamp}*
"""

        with open(file_path, 'w', encoding='utf-8') as f:
            f.write(metadata)

        print(f"SAVED: {file_path}")

    async def test_voice_recognition(self):
        """Test voice recognition without full session"""
        print("VOICE RECOGNITION TEST")
        print("=" * 30)

        if not self.microphone:
            print("ERROR: No microphone available for testing")
            return

        await self.speak("Voice recognition test. Please say something.")

        for i in range(3):
            print(f"\nTest {i+1}/3:")
            result = self.listen_for_speech(timeout=10)
            if result:
                command = self.match_voice_to_command(result)
                print(f"  Transcription: {result}")
                print(f"  Matched command: {command}")

                if command == '/brain-dump':
                    response = await self.handle_brain_dump(result)
                    print(f"  Response: {response}")
            else:
                print("  No speech detected")

        await self.speak("Voice recognition test complete")

async def main():
    """Test the fixed voice assistant"""
    print("Fixed Voice Assistant Test")
    print("=" * 40)

    project_root = Path(__file__).parent.parent.parent
    assistant = FixedVoiceAssistant(str(project_root))

    # Test voice recognition
    await assistant.test_voice_recognition()

if __name__ == "__main__":
    asyncio.run(main())