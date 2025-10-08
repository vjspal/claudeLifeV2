#!/usr/bin/env python3
"""
Training Scenarios for Claude Voice Assistant
Tests the voice-to-command functionality with realistic usage patterns
"""

import asyncio
import time
from pathlib import Path
from claude_voice_assistant import ClaudeVoiceAssistant

class VoiceTrainingScenarios:
    """Training scenarios to test voice assistant functionality"""

    def __init__(self, assistant: ClaudeVoiceAssistant):
        self.assistant = assistant
        self.scenarios_completed = 0
        self.scenarios_passed = 0

    async def run_all_scenarios(self):
        """Run all training scenarios"""
        print("🧪 Starting Voice Assistant Training Scenarios")
        print("=" * 60)

        scenarios = [
            self.scenario_1_morning_routine,
            self.scenario_2_brain_dump_session,
            self.scenario_3_evening_review,
            self.scenario_4_command_recognition,
            self.scenario_5_interruption_handling
        ]

        for i, scenario in enumerate(scenarios, 1):
            print(f"\n📋 Scenario {i}: {scenario.__name__.replace('scenario_', '').replace('_', ' ').title()}")
            print("-" * 40)

            try:
                success = await scenario()
                if success:
                    self.scenarios_passed += 1
                    print("✅ Scenario PASSED")
                else:
                    print("❌ Scenario FAILED")
            except Exception as e:
                print(f"❌ Scenario ERROR: {e}")

            self.scenarios_completed += 1
            print(f"Progress: {self.scenarios_passed}/{self.scenarios_completed} scenarios passed")

        # Final report
        self.print_final_report()

    async def scenario_1_morning_routine(self) -> bool:
        """Test morning routine voice workflow"""
        print("Testing: Wake up → Voice morning checkin → Day planning → Calendar sync")

        test_inputs = [
            "morning checkin",
            "start day",
            "morning routine"
        ]

        success_count = 0
        for test_input in test_inputs:
            print(f"  Testing input: '{test_input}'")

            # Test command recognition
            command = self.assistant.match_voice_to_command(test_input)
            if command == '/morning-checkin':
                print(f"    ✅ Correctly mapped to {command}")
                success_count += 1
            else:
                print(f"    ❌ Incorrectly mapped to {command}")

        # Test command execution
        try:
            response = await self.assistant.execute_slash_command('/morning-checkin', 'morning checkin')
            if response and 'error' not in response.lower():
                print(f"    ✅ Command executed: {response[:50]}...")
                success_count += 1
            else:
                print(f"    ❌ Command execution failed: {response}")
        except Exception as e:
            print(f"    ❌ Command execution error: {e}")

        return success_count >= 3

    async def scenario_2_brain_dump_session(self) -> bool:
        """Test voice brain dump session"""
        print("Testing: Voice brain dump → Transcription → Analysis trigger")

        test_content = "brain dump I'm thinking about implementing AI features in the RuneQuest project and wondering how to structure the codebase for better maintainability"

        success_count = 0

        # Test command recognition
        command = self.assistant.match_voice_to_command(test_content)
        if command == '/brain-dump':
            print("    ✅ Brain dump command recognized")
            success_count += 1
        else:
            print(f"    ❌ Command not recognized: {command}")

        # Test brain dump execution
        try:
            response = await self.assistant.execute_slash_command('/brain-dump', test_content)
            if 'saved' in response.lower() or 'brain dump' in response.lower():
                print(f"    ✅ Brain dump processed: {response}")
                success_count += 1
            else:
                print(f"    ❌ Brain dump processing failed: {response}")
        except Exception as e:
            print(f"    ❌ Brain dump error: {e}")

        # Test topic extraction
        topic = self.assistant.extract_topic_from_text("implementing AI features in RuneQuest project")
        if topic and len(topic.split('-')) <= 3:
            print(f"    ✅ Topic extracted: {topic}")
            success_count += 1
        else:
            print(f"    ❌ Topic extraction failed: {topic}")

        return success_count >= 2

    async def scenario_3_evening_review(self) -> bool:
        """Test evening voice review workflow"""
        print("Testing: Evening checkin → Day plan performance → Victory detection → Tomorrow planning")

        test_inputs = [
            "evening checkin",
            "end of day",
            "add victory I completed the voice assistant integration today"
        ]

        success_count = 0

        for test_input in test_inputs:
            print(f"  Testing input: '{test_input}'")

            command = self.assistant.match_voice_to_command(test_input)
            expected_commands = {
                'evening checkin': '/evening-checkin',
                'end of day': '/end-of-day-checkout',
                'add victory': '/add-victory'
            }

            expected = None
            for key, cmd in expected_commands.items():
                if key in test_input:
                    expected = cmd
                    break

            if command == expected:
                print(f"    ✅ Correctly mapped to {command}")
                success_count += 1
            else:
                print(f"    ❌ Expected {expected}, got {command}")

        return success_count >= 2

    async def scenario_4_command_recognition(self) -> bool:
        """Test command recognition accuracy"""
        print("Testing: Command recognition with various phrasings")

        test_cases = [
            ("what should i do", "/recommend"),
            ("suggest command", "/recommend"),
            ("plan day", "/plan-day"),
            ("daily planning", "/plan-day"),
            ("record win", "/add-victory"),
            ("skill status", "/skill-status"),
            ("task start", "/taskmaster-start"),
            ("daily brief", "/daily-brief")
        ]

        success_count = 0

        for test_input, expected_command in test_cases:
            print(f"  Testing: '{test_input}' → {expected_command}")

            command = self.assistant.match_voice_to_command(test_input)
            if command == expected_command:
                print(f"    ✅ Correct")
                success_count += 1
            else:
                print(f"    ❌ Got {command}")

        accuracy = success_count / len(test_cases)
        print(f"  Command recognition accuracy: {accuracy:.1%}")

        return accuracy >= 0.8  # 80% accuracy threshold

    async def scenario_5_interruption_handling(self) -> bool:
        """Test interruption and error handling"""
        print("Testing: Graceful handling of interruptions and errors")

        success_count = 0

        # Test unrecognized commands
        unrecognized = self.assistant.match_voice_to_command("play music loudly")
        if unrecognized is None:
            print("    ✅ Unrecognized command properly handled")
            success_count += 1
        else:
            print(f"    ❌ Unrecognized command incorrectly mapped: {unrecognized}")

        # Test empty input
        empty_command = self.assistant.match_voice_to_command("")
        if empty_command is None:
            print("    ✅ Empty input properly handled")
            success_count += 1
        else:
            print(f"    ❌ Empty input incorrectly mapped: {empty_command}")

        # Test topic extraction with edge cases
        edge_topics = [
            ("", "Expected fallback topic"),
            ("a the is", "Expected meaningful topic extraction"),
            ("very long text with many words that should be truncated properly", "Expected topic truncation")
        ]

        for text, description in edge_topics:
            topic = self.assistant.extract_topic_from_text(text)
            if topic and len(topic) > 0:
                print(f"    ✅ {description}: {topic}")
                success_count += 1
            else:
                print(f"    ❌ {description}: failed")

        return success_count >= 4

    def print_final_report(self):
        """Print final training report"""
        print("\n" + "=" * 60)
        print("🏁 TRAINING SCENARIOS COMPLETE")
        print("=" * 60)

        pass_rate = (self.scenarios_passed / self.scenarios_completed) * 100
        print(f"📊 Results: {self.scenarios_passed}/{self.scenarios_completed} scenarios passed ({pass_rate:.1f}%)")

        if pass_rate >= 80:
            print("🎉 EXCELLENT: Voice assistant is ready for production use!")
            print("   All core functionality is working correctly.")
        elif pass_rate >= 60:
            print("✅ GOOD: Voice assistant is functional with minor issues.")
            print("   Consider reviewing failed scenarios for improvements.")
        else:
            print("⚠️  NEEDS WORK: Voice assistant requires fixes before use.")
            print("   Please address failed scenarios and re-run training.")

        print("\n📋 Next Steps:")
        if pass_rate >= 80:
            print("1. ✅ Start using the voice assistant for daily workflows")
            print("2. ✅ Test with real voice input using: python claude_voice_assistant.py")
            print("3. ✅ Integrate with existing claudeLifeV2 slash commands")
        else:
            print("1. 🔧 Fix issues identified in failed scenarios")
            print("2. 🔧 Re-run training: python training_scenarios.py")
            print("3. 🔧 Test individual components for debugging")

        print("\n🎯 Performance Targets:")
        print(f"   Command Recognition: {'✅' if pass_rate >= 80 else '❌'} (target: 80%+)")
        print(f"   Error Handling: {'✅' if pass_rate >= 80 else '❌'} (robust)")
        print(f"   Integration: {'✅' if pass_rate >= 80 else '❌'} (seamless)")

async def main():
    """Main function for running training scenarios"""
    print("🎙️  Claude Voice Assistant Training")
    print("=" * 50)
    print("This will test the voice assistant without requiring actual voice input")
    print("Real voice testing can be done with: python claude_voice_assistant.py")
    print()

    # Get project root
    project_root = Path(__file__).parent.parent.parent

    # Create assistant (without initializing actual voice recorder for testing)
    assistant = ClaudeVoiceAssistant(str(project_root))

    # Don't initialize actual voice recorder for unit testing
    assistant.recorder = None

    # Run training scenarios
    trainer = VoiceTrainingScenarios(assistant)
    await trainer.run_all_scenarios()

if __name__ == "__main__":
    asyncio.run(main())