#!/usr/bin/env python3
"""
Working Voice Assistant for claudeLifeV2 - Windows Compatible
No Unicode characters to avoid Windows console encoding issues
"""

import asyncio
import json
import subprocess
import sys
import time
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Optional

# Use built-in speech recognition fallback for Python 3.13 compatibility
try:
    import speech_recognition as sr
    SPEECH_RECOGNITION_AVAILABLE = True
except ImportError:
    SPEECH_RECOGNITION_AVAILABLE = False
    print("WARNING: speech_recognition not available - will use simulated input")

# TTS using system/OpenAI fallback
try:
    import pyttsx3
    PYTTSX3_AVAILABLE = True
except ImportError:
    PYTTSX3_AVAILABLE = False

try:
    from openai import OpenAI
    OPENAI_AVAILABLE = True
except ImportError:
    OPENAI_AVAILABLE = False

class WorkingVoiceAssistant:
    """
    Windows compatible voice assistant using ASCII-only output
    """

    def __init__(self, project_root: str):
        self.project_root = Path(project_root)
        self.is_listening = False
        self.tts_engine = None
        self.openai_client = None

        # Initialize TTS
        self.setup_tts()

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
        """Setup Text-to-Speech using available engines"""
        if PYTTSX3_AVAILABLE:
            try:
                self.tts_engine = pyttsx3.init()
                # Configure for Robert (Australian voice if available)
                voices = self.tts_engine.getProperty('voices')
                for voice in voices:
                    if 'australian' in voice.name.lower() or 'en-au' in voice.id.lower():
                        self.tts_engine.setProperty('voice', voice.id)
                        break

                self.tts_engine.setProperty('rate', 180)  # Slightly slower for clarity
                print("SUCCESS: pyttsx3 TTS engine initialized")
            except Exception as e:
                print(f"WARNING: pyttsx3 TTS failed: {e}")
                self.tts_engine = None

        if OPENAI_AVAILABLE and not self.tts_engine:
            try:
                # Try to initialize OpenAI TTS as fallback
                self.openai_client = OpenAI()
                print("SUCCESS: OpenAI TTS available as fallback")
            except Exception as e:
                print(f"WARNING: OpenAI TTS not available: {e}")

    async def speak(self, text: str):
        """Speak text using available TTS engine"""
        print(f"SPEAKING: {text}")

        if self.tts_engine:
            try:
                self.tts_engine.say(text)
                self.tts_engine.runAndWait()
            except Exception as e:
                print(f"WARNING: TTS error: {e}")
                print(f"TEXT: {text}")
        else:
            # Fallback to console output
            print(f"TTS OUTPUT: {text}")

    def listen_for_speech(self, timeout: int = 5) -> Optional[str]:
        """Listen for speech input using available methods"""
        if SPEECH_RECOGNITION_AVAILABLE:
            try:
                r = sr.Recognizer()
                with sr.Microphone() as source:
                    print("LISTENING... (speak now)")
                    r.adjust_for_ambient_noise(source, duration=1)
                    audio = r.listen(source, timeout=timeout, phrase_time_limit=10)

                print("PROCESSING speech...")
                text = r.recognize_google(audio)
                print(f"HEARD: {text}")
                return text.lower()

            except sr.WaitTimeoutError:
                print("TIMEOUT: No speech detected")
                return None
            except sr.UnknownValueError:
                print("ERROR: Could not understand audio")
                return None
            except sr.RequestError as e:
                print(f"ERROR: Speech recognition error: {e}")
                return None
        else:
            # Simulation mode for testing
            print("SIMULATION MODE - Enter voice command:")
            try:
                user_input = input(">>> ").strip()
                if user_input:
                    print(f"SIMULATED: {user_input}")
                    return user_input.lower()
            except KeyboardInterrupt:
                return None
            except EOFError:
                return None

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

        # Partial word matching
        for trigger, command in self.command_mappings.items():
            trigger_words = trigger.split()
            if all(word in text_lower for word in trigger_words):
                return command

        return None

    async def execute_slash_command(self, command: str, transcription: str) -> str:
        """Execute slash command through existing claudeLifeV2 system"""
        try:
            if command == '/brain-dump':
                return await self.handle_brain_dump(transcription)
            elif command == '/morning-checkin':
                return await self.handle_morning_checkin()
            elif command == '/plan-day':
                return await self.handle_plan_day()
            elif command == '/add-victory':
                return await self.handle_add_victory(transcription)
            elif command == '/recommend':
                return await self.handle_recommend()
            elif command == '/daily-brief':
                return await self.handle_daily_brief()
            else:
                return f"Command {command} recognized but not yet implemented in voice mode"

        except Exception as e:
            return f"Error executing {command}: {str(e)}"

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

        # Skip common words
        skip_words = {'this', 'is', 'a', 'the', 'and', 'or', 'but', 'so', 'i', 'we', 'you', 'that', 'with', 'for', 'on', 'at', 'by', 'from', 'to', 'in', 'of', 'it', 'be', 'have', 'do', 'will', 'would', 'could', 'should', 'can', 'may', 'might'}
        meaningful_words = [w for w in words[:10] if w not in skip_words and len(w) > 2]

        topic_words = meaningful_words[:max_words] if meaningful_words else words[:max_words]
        return "-".join(topic_words)

    async def create_brain_dump_file(self, file_path: Path, content: str, source: str = "voice"):
        """Create brain dump file with proper claudeLifeV2 metadata"""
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

        print(f"SAVED: Brain dump saved: {file_path}")

    async def handle_morning_checkin(self) -> str:
        """Handle voice morning checkin"""
        return "Morning checkin started. This will integrate with the existing morning checkin slash command."

    async def handle_plan_day(self) -> str:
        """Handle voice day planning"""
        return "Day planning initiated. This will integrate with the existing plan-day slash command."

    async def handle_add_victory(self, transcription: str) -> str:
        """Handle voice victory addition"""
        content = transcription.lower()
        for trigger in ['add victory', 'record win', 'victory']:
            content = content.replace(trigger, '').strip()

        if content:
            return f"Victory recorded: {content}"
        else:
            return "What victory would you like to record?"

    async def handle_recommend(self) -> str:
        """Handle voice recommendation request"""
        current_hour = datetime.now().hour

        if 6 <= current_hour < 12:
            return "Good morning! I recommend starting with your morning checkin and then planning your day."
        elif 12 <= current_hour < 18:
            return "Good afternoon! You might want to do an afternoon checkin or check your skill status."
        else:
            return "Good evening! Consider doing your evening checkin or adding any victories from today."

    async def handle_daily_brief(self) -> str:
        """Handle daily brief request"""
        return "Daily brief requested. This will integrate with the existing daily-brief command."

    async def run_voice_session(self):
        """Run a voice interaction session"""
        await self.speak("Claude Voice Assistant started. What would you like to do?")

        self.is_listening = True
        session_count = 0

        try:
            while self.is_listening and session_count < 20:  # Limit to prevent infinite loops
                session_count += 1

                # Listen for voice input
                transcription = self.listen_for_speech(timeout=10)

                if not transcription:
                    if session_count <= 2:
                        await self.speak("I didn't hear anything. Try again or say 'stop listening' to exit.")
                        continue
                    else:
                        await self.speak("No input detected. Ending session.")
                        break

                print(f"\nTRANSCRIBED: {transcription}")

                # Check for exit commands
                exit_phrases = ['stop listening', 'exit', 'quit', 'goodbye', 'end session']
                if any(phrase in transcription.lower() for phrase in exit_phrases):
                    await self.speak("Goodbye! Voice session ended.")
                    break

                # Match to command
                command = self.match_voice_to_command(transcription)

                if command:
                    print(f"EXECUTING: {command}")
                    await self.speak(f"Executing {command.replace('/', '').replace('-', ' ')}")

                    response = await self.execute_slash_command(command, transcription)
                    print(f"RESPONSE: {response}")
                    await self.speak(response)

                    await self.speak("What else can I help you with?")
                else:
                    response = "I didn't recognize that command. Available commands include brain dump, morning checkin, plan day, add victory, recommend, and daily brief."
                    print(f"UNRECOGNIZED: {response}")
                    await self.speak(response)

        except KeyboardInterrupt:
            print("\nINTERRUPTED: Voice session interrupted by user")
            await self.speak("Session interrupted. Goodbye!")
        except Exception as e:
            print(f"ERROR: Error in voice session: {e}")
            await self.speak("An error occurred. Ending session.")
        finally:
            self.is_listening = False

async def main():
    """Main function for running the compatible voice assistant"""
    print("Claude Voice Assistant - Compatible Mode")
    print("=" * 60)

    if not SPEECH_RECOGNITION_AVAILABLE:
        print("WARNING: Running in SIMULATION MODE")
        print("   Type your commands instead of speaking")
        print("   Real voice requires: pip install SpeechRecognition")

    print("\nAvailable Commands:")
    print("  - 'brain dump' - Capture thoughts")
    print("  - 'morning checkin' - Start daily routine")
    print("  - 'plan day' - Create time blocks")
    print("  - 'add victory' - Record wins")
    print("  - 'recommend' - Get suggestions")
    print("  - 'stop listening' - End session")
    print()

    # Get project root
    project_root = Path(__file__).parent.parent.parent

    # Create and run assistant
    assistant = WorkingVoiceAssistant(str(project_root))
    await assistant.run_voice_session()

if __name__ == "__main__":
    asyncio.run(main())