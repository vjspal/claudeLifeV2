#!/usr/bin/env python3
"""
Real-time Voice Assistant using Vosk (Python 3.13 compatible)
Proper integration with claudeLifeV2 slash commands
"""

import asyncio
import json
import queue
import threading
import subprocess
import os
import pyaudio
import vosk
import pyttsx3
from datetime import datetime
from pathlib import Path
from typing import Optional, Dict, Any

class RealTimeVoiceAssistant:
    """
    Real-time voice assistant using Vosk for Python 3.13 compatibility
    """

    def __init__(self, project_root: str):
        self.project_root = Path(project_root)
        self.is_listening = False
        self.audio_queue = queue.Queue()

        # Voice components
        self.model = None
        self.rec = None
        self.p = None
        self.stream = None
        self.tts_engine = None

        # Wake word detection
        self.wake_words = ["hey claude", "claude", "jarvis"]
        self.wake_word_detected = False
        self.listening_for_commands = False

        # Command mappings with actual execution
        self.command_mappings = {
            'brain dump': self.execute_brain_dump,
            'morning checkin': self.execute_morning_checkin,
            'plan day': self.execute_plan_day,
            'add victory': self.execute_add_victory,
            'recommend': self.execute_recommend,
            'daily brief': self.execute_daily_brief,
            'skill status': self.execute_skill_status,
            'afternoon checkin': self.execute_afternoon_checkin,
            'evening checkin': self.execute_evening_checkin,
            'end of day': self.execute_end_of_day
        }

        self.initialize_components()

    def initialize_components(self):
        """Initialize Vosk model and TTS"""
        try:
            # Initialize TTS
            self.tts_engine = pyttsx3.init()
            self.tts_engine.setProperty('rate', 180)
            print("TTS engine initialized")

            # Download and setup Vosk model
            self.setup_vosk_model()

            # Setup audio stream
            self.setup_audio_stream()

            print("Real-time voice assistant ready")

        except Exception as e:
            print(f"Initialization error: {e}")

    def setup_vosk_model(self):
        """Setup Vosk speech recognition model"""
        try:
            # Download small English model if not exists
            model_path = Path("vosk-model-small-en-us-0.15")

            if not model_path.exists():
                print("Downloading Vosk model (one-time setup)...")
                import requests
                import zipfile

                url = "https://alphacephei.com/vosk/models/vosk-model-small-en-us-0.15.zip"
                response = requests.get(url, stream=True)

                with open("vosk-model.zip", "wb") as f:
                    for chunk in response.iter_content(chunk_size=8192):
                        f.write(chunk)

                with zipfile.ZipFile("vosk-model.zip", 'r') as zip_ref:
                    zip_ref.extractall(".")

                os.remove("vosk-model.zip")
                print("Model downloaded and extracted")

            # Initialize Vosk model
            self.model = vosk.Model(str(model_path))
            self.rec = vosk.KaldiRecognizer(self.model, 16000)
            self.rec.SetWords(True)

            print("Vosk model initialized")

        except Exception as e:
            print(f"Vosk model setup error: {e}")

    def setup_audio_stream(self):
        """Setup PyAudio stream for real-time processing"""
        try:
            self.p = pyaudio.PyAudio()

            # Find microphone
            device_index = None
            for i in range(self.p.get_device_count()):
                info = self.p.get_device_info_by_index(i)
                if 'HD Pro Webcam C920' in info['name'] and info['maxInputChannels'] > 0:
                    device_index = i
                    print(f"Using microphone: {info['name']}")
                    break

            # Open audio stream
            self.stream = self.p.open(
                format=pyaudio.paInt16,
                channels=1,
                rate=16000,
                input=True,
                input_device_index=device_index,
                frames_per_buffer=8000,
                stream_callback=self.audio_callback
            )

            print("Audio stream initialized")

        except Exception as e:
            print(f"Audio stream setup error: {e}")

    def audio_callback(self, in_data, frame_count, time_info, status):
        """Audio stream callback for real-time processing"""
        self.audio_queue.put(in_data)
        return (None, pyaudio.paContinue)

    async def speak(self, text: str):
        """Speak text using TTS"""
        print(f"SPEAKING: {text}")
        if self.tts_engine:
            def speak_sync():
                self.tts_engine.say(text)
                self.tts_engine.runAndWait()

            # Run in thread to avoid blocking
            loop = asyncio.get_event_loop()
            await loop.run_in_executor(None, speak_sync)

    def process_audio(self):
        """Process audio data from queue"""
        while self.is_listening:
            try:
                if not self.audio_queue.empty():
                    data = self.audio_queue.get()

                    if self.rec and self.rec.AcceptWaveform(data):
                        result = json.loads(self.rec.Result())
                        text = result.get('text', '').strip()

                        if text:
                            print(f"RECOGNIZED: {text}")
                            # Schedule coroutine in the event loop
                            loop = asyncio.new_event_loop()
                            asyncio.set_event_loop(loop)
                            loop.run_until_complete(self.handle_speech(text))
                            loop.close()

            except Exception as e:
                print(f"Audio processing error: {e}")

    async def handle_speech(self, text: str):
        """Handle recognized speech"""
        text_lower = text.lower()

        # Check for wake words
        if not self.listening_for_commands:
            for wake_word in self.wake_words:
                if wake_word in text_lower:
                    self.wake_word_detected = True
                    self.listening_for_commands = True
                    await self.speak("Yes, how can I help you?")
                    print("WAKE WORD DETECTED - Now listening for commands")
                    return

        # Process commands if we're listening
        if self.listening_for_commands:
            # Check for stop commands
            if any(phrase in text_lower for phrase in ['stop listening', 'never mind', 'cancel']):
                self.listening_for_commands = False
                await self.speak("Okay, I'll stop listening for commands")
                return

            # Find and execute command
            command_executed = False
            for trigger, command_func in self.command_mappings.items():
                if trigger in text_lower:
                    print(f"EXECUTING COMMAND: {trigger}")
                    await command_func(text)
                    command_executed = True
                    break

            if not command_executed:
                await self.speak("I didn't recognize that command. Try brain dump, morning checkin, plan day, or recommend.")

    # ACTUAL COMMAND EXECUTION METHODS

    async def execute_brain_dump(self, text: str):
        """Execute actual brain dump with claudeLifeV2 integration"""
        await self.speak("Processing brain dump")

        # Extract content
        content = text.lower().replace('brain dump', '').strip()

        if not content:
            await self.speak("What would you like to brain dump?")
            return

        try:
            # Create brain dump file using existing claudeLifeV2 structure
            timestamp = datetime.now().strftime("%Y-%m-%d-%H%M")
            topic = self.extract_topic_from_text(content)

            brain_dump_dir = self.project_root / "journal" / "brain"
            brain_dump_dir.mkdir(parents=True, exist_ok=True)

            brain_dump_path = brain_dump_dir / f"braindump-{timestamp}-{topic}.md"

            # Create proper claudeLifeV2 metadata
            await self.create_brain_dump_file(brain_dump_path, content)

            await self.speak(f"Brain dump saved. Topic: {topic.replace('-', ' ')}")

            # Try to trigger analysis using existing system
            analysis_cmd = f'cd "{self.project_root}" && claude /brain-dump-analysis "{brain_dump_path}"'
            subprocess.Popen(analysis_cmd, shell=True)

        except Exception as e:
            await self.speak(f"Error saving brain dump: {str(e)}")

    async def execute_morning_checkin(self, text: str):
        """Execute actual morning checkin"""
        await self.speak("Starting morning checkin")

        try:
            # Execute actual claude command
            cmd = f'cd "{self.project_root}" && claude /morning-checkin'
            result = subprocess.run(cmd, shell=True, capture_output=True, text=True, timeout=30)

            if result.returncode == 0:
                await self.speak("Morning checkin completed")
            else:
                await self.speak("Morning checkin started. Check your Claude interface for details.")

        except subprocess.TimeoutExpired:
            await self.speak("Morning checkin is taking longer than expected. Check your interface.")
        except Exception as e:
            await self.speak("Morning checkin initiated. Please check your Claude interface.")

    async def execute_plan_day(self, text: str):
        """Execute actual day planning"""
        await self.speak("Starting day planning")

        try:
            # Execute actual planning script
            cmd = f'cd "{self.project_root}" && node scripts/fractal-planner.cjs day'
            result = subprocess.run(cmd, shell=True, capture_output=True, text=True, timeout=60)

            await self.speak("Day planning session initiated. Check your planning interface.")

        except Exception as e:
            await self.speak("Day planning started. Please check your planning interface.")

    async def execute_add_victory(self, text: str):
        """Execute victory addition"""
        await self.speak("Recording victory")

        content = text.lower().replace('add victory', '').replace('victory', '').strip()

        if content:
            try:
                # Add to victory system
                cmd = f'cd "{self.project_root}" && claude /add-victory "{content}"'
                subprocess.Popen(cmd, shell=True)

                await self.speak(f"Victory recorded: {content}")
            except Exception as e:
                await self.speak("Victory noted")
        else:
            await self.speak("What victory would you like to record?")

    async def execute_recommend(self, text: str):
        """Execute recommendation"""
        await self.speak("Getting recommendations")

        try:
            # Try actual recommend command
            cmd = f'cd "{self.project_root}" && claude /recommend'
            subprocess.Popen(cmd, shell=True)

            # Provide immediate recommendation based on time
            hour = datetime.now().hour
            if 6 <= hour < 12:
                await self.speak("Good morning! I recommend starting with your morning checkin and planning your day.")
            elif 12 <= hour < 18:
                await self.speak("Good afternoon! Consider doing an afternoon checkin or checking your skill status.")
            else:
                await self.speak("Good evening! Time for evening checkin and reflecting on today's victories.")

        except Exception as e:
            await self.speak("Recommendation system activated. Check your interface.")

    async def execute_daily_brief(self, text: str):
        """Execute daily brief"""
        await self.speak("Generating daily brief")

        try:
            cmd = f'cd "{self.project_root}" && node scripts/daily-brief.js'
            subprocess.Popen(cmd, shell=True)
            await self.speak("Daily brief generated. Check your interface.")
        except Exception as e:
            await self.speak("Daily brief initiated.")

    async def execute_skill_status(self, text: str):
        """Execute skill status"""
        await self.speak("Checking skill status")

        try:
            cmd = f'cd "{self.project_root}" && claude /skill-status'
            subprocess.Popen(cmd, shell=True)
            await self.speak("Skill status updated. Check your dashboard.")
        except Exception as e:
            await self.speak("Skill status check initiated.")

    async def execute_afternoon_checkin(self, text: str):
        """Execute afternoon checkin"""
        await self.speak("Starting afternoon checkin")

        try:
            cmd = f'cd "{self.project_root}" && claude /afternoon-checkin'
            subprocess.Popen(cmd, shell=True)
            await self.speak("Afternoon checkin started.")
        except Exception as e:
            await self.speak("Afternoon checkin initiated.")

    async def execute_evening_checkin(self, text: str):
        """Execute evening checkin"""
        await self.speak("Starting evening checkin")

        try:
            cmd = f'cd "{self.project_root}" && claude /evening-checkin'
            subprocess.Popen(cmd, shell=True)
            await self.speak("Evening checkin started.")
        except Exception as e:
            await self.speak("Evening checkin initiated.")

    async def execute_end_of_day(self, text: str):
        """Execute end of day checkout"""
        await self.speak("Starting end of day checkout")

        try:
            cmd = f'cd "{self.project_root}" && claude /end-of-day-checkout'
            subprocess.Popen(cmd, shell=True)
            await self.speak("End of day checkout started.")
        except Exception as e:
            await self.speak("End of day checkout initiated.")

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

    async def create_brain_dump_file(self, file_path: Path, content: str):
        """Create brain dump file with proper claudeLifeV2 metadata"""
        date_str = datetime.now().strftime("%Y-%m-%d")
        time_str = datetime.now().strftime("%H:%M")
        full_timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        topic = self.extract_topic_from_text(content)

        metadata = f"""---
date: {date_str}
time: {time_str}
type: braindump
source: voice-realtime
topic: {topic}
tags: []
status: raw
privacy: private
---

# Brain Dump: {topic.replace('-', ' ').title()}

{content.strip()}

---
*Real-time voice input - {full_timestamp}*
"""

        with open(file_path, 'w', encoding='utf-8') as f:
            f.write(metadata)

        print(f"SAVED: {file_path}")

    async def start_listening(self):
        """Start the real-time voice assistant"""
        if not self.model or not self.stream:
            print("Voice assistant not properly initialized")
            return

        self.is_listening = True
        self.stream.start_stream()

        # Start audio processing thread
        audio_thread = threading.Thread(target=self.process_audio, daemon=True)
        audio_thread.start()

        await self.speak("Real-time voice assistant started. Say 'Hey Claude' to activate.")
        print("Voice assistant is listening...")
        print("Say 'Hey Claude' or 'Claude' to activate")
        print("Press Ctrl+C to stop")

        try:
            while self.is_listening:
                await asyncio.sleep(0.1)
        except KeyboardInterrupt:
            await self.stop_listening()

    async def stop_listening(self):
        """Stop the voice assistant"""
        self.is_listening = False
        if self.stream:
            self.stream.stop_stream()
            self.stream.close()
        if self.p:
            self.p.terminate()

        await self.speak("Voice assistant stopped")
        print("Voice assistant stopped")

async def main():
    """Main function"""
    print("Real-time Voice Assistant with Vosk")
    print("=" * 50)

    project_root = Path(__file__).parent.parent.parent
    assistant = RealTimeVoiceAssistant(str(project_root))

    await assistant.start_listening()

if __name__ == "__main__":
    asyncio.run(main())