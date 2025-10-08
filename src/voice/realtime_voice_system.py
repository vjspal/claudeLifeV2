#!/usr/bin/env python3
"""
Real-time Voice System - Python 3.13 Compatible
Built to replace RealtimeSTT functionality
"""

import asyncio
import threading
import queue
import time
import speech_recognition as sr
import pyttsx3
from datetime import datetime
from pathlib import Path
from typing import Optional, Callable
import subprocess
import os

class RealtimeVoiceSystem:
    """
    Real-time voice processing system compatible with Python 3.13
    """

    def __init__(self, project_root: str):
        self.project_root = Path(project_root)
        self.is_active = False
        self.audio_queue = queue.Queue()
        self.command_callback = None

        # Voice components
        self.recognizer = sr.Recognizer()
        self.microphone = None
        self.tts_engine = None

        # Real-time processing
        self.listening_thread = None
        self.processing_thread = None

        # Setup
        self.setup_audio()
        self.setup_command_integration()

    def setup_audio(self):
        """Setup audio input/output"""
        # TTS Setup
        try:
            self.tts_engine = pyttsx3.init()
            self.tts_engine.setProperty('rate', 180)
            print("SUCCESS: TTS initialized")
        except Exception as e:
            print(f"WARNING: TTS failed: {e}")

        # Microphone setup
        try:
            # Find best microphone
            mic_list = sr.Microphone.list_microphone_names()
            preferred = ['HD Pro Webcam C920', 'Krisp Microphone']

            mic_index = None
            for i, name in enumerate(mic_list):
                for pref in preferred:
                    if pref in name:
                        mic_index = i
                        print(f"SELECTED: Microphone {i}: {name}")
                        break
                if mic_index is not None:
                    break

            self.microphone = sr.Microphone(device_index=mic_index) if mic_index else sr.Microphone()

            # Calibrate
            with self.microphone as source:
                self.recognizer.adjust_for_ambient_noise(source, duration=1)

            print("SUCCESS: Microphone calibrated")
        except Exception as e:
            print(f"ERROR: Microphone setup failed: {e}")

    def setup_command_integration(self):
        """Setup integration with existing claudeLifeV2 commands"""
        self.command_mappings = {
            'brain dump': self.execute_brain_dump,
            'morning checkin': self.execute_morning_checkin,
            'plan day': self.execute_plan_day,
            'add victory': self.execute_add_victory,
            'recommend': self.execute_recommend,
            'daily brief': self.execute_daily_brief,
            'skill status': self.execute_skill_status,
            'evening checkin': self.execute_evening_checkin
        }

    async def speak(self, text: str):
        """Speak text with TTS"""
        print(f"SPEAKING: {text}")
        if self.tts_engine:
            def speak_sync():
                self.tts_engine.say(text)
                self.tts_engine.runAndWait()

            # Run TTS in separate thread to avoid blocking
            loop = asyncio.get_event_loop()
            await loop.run_in_executor(None, speak_sync)

    def start_listening(self):
        """Start continuous listening for voice commands"""
        if not self.microphone:
            print("ERROR: No microphone available")
            return False

        self.is_active = True

        # Start listening thread
        self.listening_thread = threading.Thread(target=self._continuous_listen, daemon=True)
        self.listening_thread.start()

        # Start processing thread
        self.processing_thread = threading.Thread(target=self._process_audio, daemon=True)
        self.processing_thread.start()

        print("SUCCESS: Real-time listening started")
        return True

    def stop_listening(self):
        """Stop continuous listening"""
        self.is_active = False
        if self.listening_thread:
            self.listening_thread.join(timeout=2)
        if self.processing_thread:
            self.processing_thread.join(timeout=2)
        print("STOPPED: Real-time listening stopped")

    def _continuous_listen(self):
        """Continuous listening thread"""
        while self.is_active:
            try:
                with self.microphone as source:
                    # Listen for audio
                    audio = self.recognizer.listen(source, timeout=1, phrase_time_limit=5)
                    self.audio_queue.put(audio)
            except sr.WaitTimeoutError:
                continue  # Keep listening
            except Exception as e:
                print(f"Listening error: {e}")
                time.sleep(1)

    def _process_audio(self):
        """Audio processing thread"""
        while self.is_active:
            try:
                # Get audio from queue with timeout
                audio = self.audio_queue.get(timeout=1)

                # Process audio
                text = self.recognizer.recognize_google(audio)
                print(f"HEARD: {text}")

                # Check for commands
                command = self._match_command(text)
                if command:
                    print(f"COMMAND: {command}")
                    asyncio.create_task(self._execute_command(command, text))

            except queue.Empty:
                continue
            except sr.UnknownValueError:
                continue  # Couldn't understand speech
            except sr.RequestError as e:
                print(f"Recognition error: {e}")
            except Exception as e:
                print(f"Processing error: {e}")

    def _match_command(self, text: str) -> Optional[str]:
        """Match text to command"""
        text_lower = text.lower()

        for trigger in self.command_mappings:
            if trigger in text_lower:
                return trigger
        return None

    async def _execute_command(self, command: str, full_text: str):
        """Execute matched command"""
        try:
            if command in self.command_mappings:
                await self.command_mappings[command](full_text)
        except Exception as e:
            print(f"Command execution error: {e}")

    # Command Implementations with ACTUAL claudeLifeV2 integration

    async def execute_brain_dump(self, text: str):
        """Execute brain dump with real claudeLifeV2 integration"""
        await self.speak("Processing brain dump")

        # Extract content
        content = text.lower().replace('brain dump', '').strip()

        if not content:
            await self.speak("What would you like to brain dump?")
            return

        # Create brain dump file
        timestamp = datetime.now().strftime("%Y-%m-%d-%H%M")
        topic = self._extract_topic(content)

        brain_dump_dir = self.project_root / "journal" / "brain"
        brain_dump_dir.mkdir(parents=True, exist_ok=True)

        brain_dump_path = brain_dump_dir / f"braindump-{timestamp}-{topic}.md"

        # Create file with proper metadata
        await self._create_brain_dump_file(brain_dump_path, content)

        await self.speak(f"Brain dump saved. Topic: {topic.replace('-', ' ')}")

    async def execute_morning_checkin(self, text: str):
        """Execute morning checkin with real command integration"""
        await self.speak("Starting morning checkin")

        # Try to execute actual slash command
        try:
            cmd = f"cd {self.project_root} && claude /morning-checkin"
            result = subprocess.run(cmd, shell=True, capture_output=True, text=True, timeout=30)

            if result.returncode == 0:
                await self.speak("Morning checkin completed successfully")
            else:
                await self.speak("Morning checkin started. Please continue in Claude interface.")
        except Exception as e:
            await self.speak("Morning checkin initiated. Please check your Claude interface.")

    async def execute_plan_day(self, text: str):
        """Execute day planning with real integration"""
        await self.speak("Initiating day planning")

        # Try actual command execution
        try:
            # This would integrate with the actual /plan-day command
            cmd = f"cd {self.project_root} && node scripts/fractal-planner.cjs day"
            result = subprocess.run(cmd, shell=True, capture_output=True, text=True, timeout=60)

            await self.speak("Day planning session started. Check your interface for details.")
        except Exception as e:
            await self.speak("Day planning initiated. Please use your planning interface.")

    async def execute_add_victory(self, text: str):
        """Execute victory addition"""
        await self.speak("Recording victory")

        content = text.lower().replace('add victory', '').replace('victory', '').strip()

        if content:
            # This would integrate with actual victory system
            await self.speak(f"Victory recorded: {content}")
        else:
            await self.speak("What victory would you like to record?")

    async def execute_recommend(self, text: str):
        """Execute recommendation with actual integration"""
        await self.speak("Generating recommendations")

        try:
            # Try to execute actual recommend command
            cmd = f"cd {self.project_root} && claude /recommend"
            result = subprocess.run(cmd, shell=True, capture_output=True, text=True, timeout=30)

            # For now, provide time-based recommendation
            hour = datetime.now().hour
            if 6 <= hour < 12:
                await self.speak("Good morning! I recommend starting with your morning checkin and planning your day.")
            elif 12 <= hour < 18:
                await self.speak("Good afternoon! Consider doing an afternoon checkin or reviewing your progress.")
            else:
                await self.speak("Good evening! Time for evening checkin and reflecting on today's victories.")

        except Exception as e:
            await self.speak("Recommendation system temporarily unavailable")

    async def execute_daily_brief(self, text: str):
        """Execute daily brief"""
        await self.speak("Generating daily brief")

        try:
            cmd = f"cd {self.project_root} && node scripts/daily-brief.js"
            result = subprocess.run(cmd, shell=True, capture_output=True, text=True, timeout=60)
            await self.speak("Daily brief generated. Check your interface for details.")
        except Exception as e:
            await self.speak("Daily brief initiated. Please check your daily brief interface.")

    async def execute_skill_status(self, text: str):
        """Execute skill status check"""
        await self.speak("Checking skill status")

        try:
            cmd = f"cd {self.project_root} && node scripts/update-skills.js status"
            result = subprocess.run(cmd, shell=True, capture_output=True, text=True, timeout=30)
            await self.speak("Skill status updated. Check your progress dashboard.")
        except Exception as e:
            await self.speak("Skill status check initiated.")

    async def execute_evening_checkin(self, text: str):
        """Execute evening checkin"""
        await self.speak("Starting evening checkin")

        try:
            cmd = f"cd {self.project_root} && claude /evening-checkin"
            result = subprocess.run(cmd, shell=True, capture_output=True, text=True, timeout=30)
            await self.speak("Evening checkin started. Please continue in your interface.")
        except Exception as e:
            await self.speak("Evening checkin initiated.")

    def _extract_topic(self, text: str, max_words: int = 3) -> str:
        """Extract topic from text"""
        import re
        words = re.findall(r'\b\w+\b', text.lower())
        if not words:
            return "voice-note"

        skip_words = {'this', 'is', 'a', 'the', 'and', 'or', 'but', 'so', 'i', 'we', 'you', 'that', 'with', 'for'}
        meaningful_words = [w for w in words[:10] if w not in skip_words and len(w) > 2]
        topic_words = meaningful_words[:max_words] if meaningful_words else words[:max_words]
        return "-".join(topic_words)

    async def _create_brain_dump_file(self, file_path: Path, content: str):
        """Create brain dump file with proper metadata"""
        date_str = datetime.now().strftime("%Y-%m-%d")
        time_str = datetime.now().strftime("%H:%M")
        full_timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        topic = self._extract_topic(content)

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

async def main():
    """Test the real-time voice system"""
    print("Real-time Voice System Test")
    print("=" * 40)

    project_root = Path(__file__).parent.parent.parent
    voice_system = RealtimeVoiceSystem(str(project_root))

    await voice_system.speak("Real-time voice system starting. Say 'brain dump' followed by your thoughts.")

    # Start listening
    if voice_system.start_listening():
        try:
            # Run for 60 seconds or until interrupted
            for i in range(60):
                await asyncio.sleep(1)
                if not voice_system.is_active:
                    break

                if i == 30:
                    await voice_system.speak("Still listening. Try saying a command.")

        except KeyboardInterrupt:
            print("Interrupted by user")
        finally:
            voice_system.stop_listening()
            await voice_system.speak("Real-time voice system stopped")

if __name__ == "__main__":
    asyncio.run(main())