#!/usr/bin/env python3
"""
Test the working voice assistant
"""

import asyncio
from pathlib import Path
import sys

# Add current directory to path
sys.path.append(str(Path(__file__).parent))

from working_voice_assistant import WorkingVoiceAssistant

async def test_voice_assistant():
    """Test the voice assistant basic functionality"""
    print("Testing Claude Voice Assistant")
    print("=" * 50)

    # Get project root
    project_root = Path(__file__).parent.parent.parent

    # Create assistant
    assistant = WorkingVoiceAssistant(str(project_root))

    # Test command recognition
    test_commands = [
        "brain dump testing the voice integration",
        "morning checkin",
        "plan day",
        "add victory completed voice assistant setup",
        "recommend",
        "daily brief"
    ]

    print("\nTesting command recognition:")
    for cmd in test_commands:
        matched = assistant.match_voice_to_command(cmd)
        print(f"  '{cmd}' -> {matched}")

    # Test brain dump functionality
    print("\nTesting brain dump execution:")
    response = await assistant.execute_slash_command(
        '/brain-dump',
        'brain dump testing voice integration with claudeLifeV2 system for Robert'
    )
    print(f"  Brain dump response: {response}")

    # Test TTS
    print("\nTesting TTS:")
    await assistant.speak("Voice assistant test completed successfully")

    # Test topic extraction
    print("\nTesting topic extraction:")
    topics = [
        "testing voice integration with claude",
        "planning the ai engineering roadmap",
        "victory completing the voice assistant"
    ]
    for text in topics:
        topic = assistant.extract_topic_from_text(text)
        print(f"  '{text}' -> '{topic}'")

    print("\nTest completed successfully!")

if __name__ == "__main__":
    asyncio.run(test_voice_assistant())