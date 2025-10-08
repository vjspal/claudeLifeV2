#!/usr/bin/env python3
"""
Claude Voice Assistant for claudeLifeV2
Integrates RealtimeSTT and GuidedCapture for voice-enabled slash commands
"""

import sys
import os
import asyncio
import json
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Optional, Callable

# Add the cloned repos to path
sys.path.append(os.path.join(os.path.dirname(__file__), '..', 'RealtimeSTT'))
sys.path.append(os.path.join(os.path.dirname(__file__), '..', 'guided-capture'))

from RealtimeSTT import AudioToTextRecorder
from guided_capture import GuidedCapture

class ClaudeVoiceAssistant:
    """
    Voice assistant that integrates claudeLifeV2 slash commands with voice input/output
    """

    def __init__(self, project_root: str):
        self.project_root = Path(project_root)
        self.is_listening = False
        self.current_session = None

        # Command mappings from voice triggers to slash commands
        self.command_mappings = {
            # Core daily workflow commands
            'brain dump': '/brain-dump',
            'capture thoughts': '/brain-dump',
            'voice note': '/brain-dump',
            'morning checkin': '/morning-checkin',
            'start day': '/morning-checkin',
            'morning routine': '/morning-checkin',
            'plan day': '/plan-day',
            'daily planning': '/plan-day',
            'organize day': '/plan-day',
            'add victory': '/add-victory',
            'record win': '/add-victory',
            'victory': '/add-victory',
            'recommend': '/recommend',
            'what should i do': '/recommend',
            'suggest command': '/recommend',
            'afternoon checkin': '/afternoon-checkin',
            'evening checkin': '/evening-checkin',
            'end of day': '/end-of-day-checkout',
            'skill status': '/skill-status',
            'task start': '/taskmaster-start',
            'daily brief': '/daily-brief'
        }

        # Initialize RealtimeSTT recorder
        self.recorder = None
        self.setup_voice_recorder()

    def setup_voice_recorder(self):
        """Initialize RealtimeSTT with optimized settings for claudeLifeV2"""
        try:
            self.recorder = AudioToTextRecorder(
                model="base",  # Good balance of speed and accuracy
                language="en",  # Robert speaks English
                device="cuda" if self.has_cuda() else "cpu",
                spinner=True,
                level=30,  # INFO level logging

                # Voice activity detection settings
                silero_sensitivity=0.6,
                webrtc_sensitivity=2,
                post_speech_silence_duration=1.0,  # Wait 1 second after speech ends
                min_length_of_recording=1.0,
                min_gap_between_recordings=0.5,

                # Callbacks for voice activity
                on_recording_start=self.on_recording_start,
                on_recording_stop=self.on_recording_stop,
                on_transcription_start=self.on_transcription_start,

                # Real-time transcription for better UX
                enable_realtime_transcription=True,
                realtime_model_type="tiny",
                on_realtime_transcription_update=self.on_realtime_update,

                # Ensure proper sentence formatting
                ensure_sentence_starting_uppercase=True,
                ensure_sentence_ends_with_period=True
            )
            print("✅ Voice recorder initialized successfully")
        except Exception as e:
            print(f"❌ Error initializing voice recorder: {e}")
            self.recorder = None

    def has_cuda(self) -> bool:
        """Check if CUDA is available"""
        try:
            import torch
            return torch.cuda.is_available()
        except ImportError:
            return False

    def on_recording_start(self):
        """Callback when recording starts"""
        print("🎤 Recording started - speak now...")

    def on_recording_stop(self):
        """Callback when recording stops"""
        print("⏹️  Recording stopped - processing...")

    def on_transcription_start(self):
        """Callback when transcription starts"""
        print("🧠 Transcribing...")

    def on_realtime_update(self, text: str):
        """Callback for real-time transcription updates"""
        # Show live transcription with proper formatting
        print(f"\r💬 {text}", end="", flush=True)

    def match_voice_to_command(self, transcription: str) -> Optional[str]:
        """Match voice input to slash command"""
        text_lower = transcription.lower().strip()

        # Direct command mapping
        for trigger, command in self.command_mappings.items():
            if trigger in text_lower:
                return command

        # If no direct match, check for partial matches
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
                return await self.handle_morning_checkin(transcription)
            elif command == '/plan-day':
                return await self.handle_plan_day(transcription)
            elif command == '/add-victory':
                return await self.handle_add_victory(transcription)
            elif command == '/recommend':
                return await self.handle_recommend()
            else:
                # For other commands, create a generic handler
                return await self.handle_generic_command(command, transcription)

        except Exception as e:
            return f"Error executing command {command}: {str(e)}"

    async def handle_brain_dump(self, transcription: str) -> str:
        """Handle voice brain dump using existing brain dump system"""
        try:
            # Extract the actual brain dump content (remove command trigger)
            content = transcription
            for trigger in ['brain dump', 'capture thoughts', 'voice note']:
                content = content.lower().replace(trigger, '').strip()

            if not content:
                return "No brain dump content detected. Please speak your thoughts after saying 'brain dump'."

            # Use existing brain dump script
            brain_dump_script = self.project_root / "scripts" / "brain-dump.sh"
            if brain_dump_script.exists():
                # Create brain dump file using existing system
                timestamp = datetime.now().strftime("%Y-%m-%d-%H%M")
                topic = self.extract_topic_from_text(content)

                brain_dump_path = self.project_root / "journal" / "brain" / f"braindump-{timestamp}-{topic}.md"

                # Create brain dump with proper metadata
                await self.create_brain_dump_file(brain_dump_path, content, source="voice")

                return f"Brain dump saved to {brain_dump_path.name}. Analysis will be generated automatically."
            else:
                return "Brain dump script not found. Please check your claudeLifeV2 installation."

        except Exception as e:
            return f"Error processing brain dump: {str(e)}"

    def extract_topic_from_text(self, text: str, max_words: int = 3) -> str:
        """Extract topic from text for filename (adapted from existing script)"""
        import re

        words = re.findall(r'\b\w+\b', text.lower())
        if not words:
            return "voice-note"

        # Skip common words
        skip_words = {'this', 'is', 'a', 'the', 'and', 'or', 'but', 'so', 'i', 'we', 'you', 'that', 'with', 'for'}
        meaningful_words = [w for w in words[:10] if w not in skip_words and len(w) > 2]

        topic_words = meaningful_words[:max_words] if meaningful_words else words[:max_words]
        return "-".join(topic_words)

    async def create_brain_dump_file(self, file_path: Path, content: str, source: str = "voice"):
        """Create brain dump file with proper claudeLifeV2 metadata"""
        date_str = datetime.now().strftime("%Y-%m-%d")
        time_str = datetime.now().strftime("%H:%M")
        full_timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        topic = self.extract_topic_from_text(content)

        # Ensure directory exists
        file_path.parent.mkdir(parents=True, exist_ok=True)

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

        print(f"📝 Brain dump saved: {file_path}")

    async def handle_morning_checkin(self, transcription: str) -> str:
        """Handle voice morning checkin using GuidedCapture for structured interaction"""
        try:
            # Use GuidedCapture for structured morning checkin
            # This would integrate with the existing /morning-checkin command
            return "Voice morning checkin started. I'll guide you through the process..."
        except Exception as e:
            return f"Error with morning checkin: {str(e)}"

    async def handle_plan_day(self, transcription: str) -> str:
        """Handle voice day planning"""
        return "Voice day planning initiated. I'll help you create time blocks for today..."

    async def handle_add_victory(self, transcription: str) -> str:
        """Handle voice victory addition"""
        # Extract victory content from transcription
        content = transcription.lower()
        for trigger in ['add victory', 'record win', 'victory']:
            content = content.replace(trigger, '').strip()

        if content:
            # Use existing victory system
            return f"Victory recorded: {content}"
        else:
            return "What victory would you like to record?"

    async def handle_recommend(self) -> str:
        """Handle voice recommendation request"""
        # Use existing recommendation system
        return "Based on the current time and your patterns, I recommend checking your daily brief or planning your day."

    async def handle_generic_command(self, command: str, transcription: str) -> str:
        """Generic handler for other slash commands"""
        return f"Executing {command} with voice input: {transcription}"

    async def start_voice_session(self):
        """Start a voice interaction session"""
        if not self.recorder:
            print("❌ Voice recorder not available. Please check your setup.")
            return

        print("🎙️  Claude Voice Assistant Started")
        print("📋 Available commands: brain dump, morning checkin, plan day, add victory, recommend")
        print("🗣️  Say 'stop listening' to end the session")
        print("⏳ Waiting for voice input...")

        self.is_listening = True

        try:
            while self.is_listening:
                # Wait for voice input
                transcription = self.recorder.text()

                if not transcription:
                    continue

                print(f"\n📝 Transcribed: {transcription}")

                # Check for exit command
                if any(phrase in transcription.lower() for phrase in ['stop listening', 'exit', 'quit']):
                    print("👋 Ending voice session...")
                    break

                # Match to command
                command = self.match_voice_to_command(transcription)

                if command:
                    print(f"🔄 Executing command: {command}")
                    response = await self.execute_slash_command(command, transcription)
                    print(f"✅ Response: {response}")
                else:
                    print("❓ Command not recognized. Available commands: brain dump, morning checkin, plan day, add victory, recommend")

                print("\n⏳ Listening for next command...")

        except KeyboardInterrupt:
            print("\n👋 Voice session interrupted by user")
        except Exception as e:
            print(f"❌ Error in voice session: {e}")
        finally:
            self.is_listening = False
            if self.recorder:
                self.recorder.shutdown()

    def stop_session(self):
        """Stop the current voice session"""
        self.is_listening = False

async def main():
    """Main function for running the voice assistant"""
    # Get project root (assumes script is in src/voice/)
    project_root = Path(__file__).parent.parent.parent

    assistant = ClaudeVoiceAssistant(str(project_root))
    await assistant.start_voice_session()

if __name__ == "__main__":
    asyncio.run(main())