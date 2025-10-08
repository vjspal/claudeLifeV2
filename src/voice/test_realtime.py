#!/usr/bin/env python3
"""
Test the real-time voice system components
"""

import asyncio
from pathlib import Path
import sys

# Add current directory to path
sys.path.append(str(Path(__file__).parent))

from realtime_voice_system import RealtimeVoiceSystem

async def test_realtime_system():
    """Test real-time voice system components"""
    print("Testing Real-time Voice System")
    print("=" * 40)

    project_root = Path(__file__).parent.parent.parent
    voice_system = RealtimeVoiceSystem(str(project_root))

    # Test TTS
    print("Testing TTS...")
    await voice_system.speak("Real-time voice system test starting")

    # Test brain dump without voice
    print("Testing brain dump execution...")
    await voice_system.execute_brain_dump("brain dump testing the real-time voice system integration")

    # Test command matching
    print("Testing command matching...")
    commands_to_test = [
        "brain dump this is a test",
        "morning checkin please",
        "recommend something",
        "plan day today"
    ]

    for cmd in commands_to_test:
        matched = voice_system._match_command(cmd)
        print(f"  '{cmd}' -> {matched}")

    print("Real-time system test completed")

if __name__ == "__main__":
    asyncio.run(test_realtime_system())