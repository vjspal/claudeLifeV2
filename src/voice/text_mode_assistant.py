#!/usr/bin/env python3
"""
Text-only mode for voice assistant when no microphone is available
"""

import asyncio
from pathlib import Path
import sys

# Add current directory to path
sys.path.append(str(Path(__file__).parent))

from working_voice_assistant import WorkingVoiceAssistant

class TextModeAssistant(WorkingVoiceAssistant):
    """Text-only version that doesn't require microphone"""

    def listen_for_speech(self, timeout: int = 5) -> str:
        """Always use text input mode"""
        print("\nENTER COMMAND (or 'stop listening' to exit):")
        try:
            user_input = input(">>> ").strip()
            if user_input:
                print(f"INPUT: {user_input}")
                return user_input.lower()
            return None
        except KeyboardInterrupt:
            return "stop listening"
        except EOFError:
            return "stop listening"

async def main():
    """Run text-only voice assistant"""
    print("Claude Voice Assistant - TEXT MODE")
    print("=" * 50)
    print("No microphone required - type your commands")
    print()
    print("Available Commands:")
    print("  - 'brain dump [content]' - Capture thoughts")
    print("  - 'morning checkin' - Start daily routine")
    print("  - 'plan day' - Create time blocks")
    print("  - 'add victory [content]' - Record wins")
    print("  - 'recommend' - Get suggestions")
    print("  - 'stop listening' - End session")
    print()

    # Get project root
    project_root = Path(__file__).parent.parent.parent

    # Create and run assistant
    assistant = TextModeAssistant(str(project_root))
    await assistant.run_voice_session()

if __name__ == "__main__":
    asyncio.run(main())