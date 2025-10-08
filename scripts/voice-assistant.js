#!/usr/bin/env node
/**
 * Voice Assistant Launcher for claudeLifeV2
 * Provides a convenient way to start the voice assistant from existing script ecosystem
 */

const { spawn } = require('child_process');
const path = require('path');
const fs = require('fs');

const PROJECT_ROOT = path.resolve(__dirname, '..');
const VOICE_DIR = path.join(PROJECT_ROOT, 'src', 'voice');
const VOICE_ASSISTANT_SCRIPT = path.join(VOICE_DIR, 'claude_voice_assistant.py');

async function checkVoiceAssistantSetup() {
    // Check if voice assistant files exist
    if (!fs.existsSync(VOICE_ASSISTANT_SCRIPT)) {
        console.log('❌ Voice assistant not found. Please run setup first:');
        console.log('   python src/voice/setup_voice_assistant.py');
        process.exit(1);
    }

    // Check if requirements are installed
    const requirementsFile = path.join(VOICE_DIR, 'requirements.txt');
    if (!fs.existsSync(requirementsFile)) {
        console.log('❌ Voice assistant requirements file not found.');
        process.exit(1);
    }

    console.log('✅ Voice assistant files found');
}

function launchVoiceAssistant(mode = 'interactive') {
    return new Promise((resolve, reject) => {
        let script;
        let args = [];

        switch (mode) {
            case 'setup':
                script = path.join(VOICE_DIR, 'setup_voice_assistant.py');
                break;
            case 'test':
                script = path.join(VOICE_DIR, 'training_scenarios.py');
                break;
            case 'interactive':
            default:
                script = VOICE_ASSISTANT_SCRIPT;
                break;
        }

        console.log(`🚀 Launching voice assistant in ${mode} mode...`);
        console.log(`📍 Script: ${script}`);

        const pythonProcess = spawn('python', [script, ...args], {
            cwd: PROJECT_ROOT,
            stdio: 'inherit'
        });

        pythonProcess.on('close', (code) => {
            if (code === 0) {
                console.log('✅ Voice assistant completed successfully');
                resolve(code);
            } else {
                console.log(`❌ Voice assistant exited with code ${code}`);
                reject(new Error(`Process exited with code ${code}`));
            }
        });

        pythonProcess.on('error', (err) => {
            console.log(`❌ Failed to start voice assistant: ${err.message}`);
            reject(err);
        });

        // Handle Ctrl+C gracefully
        process.on('SIGINT', () => {
            console.log('\n🛑 Shutting down voice assistant...');
            pythonProcess.kill('SIGINT');
        });
    });
}

function printUsage() {
    console.log('🎙️  Claude Voice Assistant Launcher');
    console.log('');
    console.log('Usage:');
    console.log('  node scripts/voice-assistant.js [mode]');
    console.log('');
    console.log('Modes:');
    console.log('  setup       - Install and configure voice assistant');
    console.log('  test        - Run training scenarios (no voice input required)');
    console.log('  interactive - Start voice assistant (default)');
    console.log('');
    console.log('Examples:');
    console.log('  node scripts/voice-assistant.js setup');
    console.log('  node scripts/voice-assistant.js test');
    console.log('  node scripts/voice-assistant.js');
    console.log('');
    console.log('For direct Python access:');
    console.log('  python src/voice/claude_voice_assistant.py');
    console.log('  python src/voice/training_scenarios.py');
}

function printQuickStart() {
    console.log('🎙️  Claude Voice Assistant Quick Start');
    console.log('=' * 50);
    console.log('');
    console.log('📋 Available Voice Commands:');
    console.log('  "brain dump" - Capture stream-of-consciousness thoughts');
    console.log('  "morning checkin" - Start daily morning routine');
    console.log('  "plan day" - Create time blocks for today');
    console.log('  "add victory" - Record a win or accomplishment');
    console.log('  "recommend" - Get command suggestions');
    console.log('  "evening checkin" - Evening progress review');
    console.log('  "skill status" - Check AI engineering progress');
    console.log('  "daily brief" - Get NSW news and career insights');
    console.log('');
    console.log('🗣️  Usage Tips:');
    console.log('  • Speak clearly and wait for the "speak now" prompt');
    console.log('  • Say "stop listening" to end the session');
    console.log('  • Use natural language - "I want to plan my day" works');
    console.log('  • Background noise may affect recognition accuracy');
    console.log('');
    console.log('🔧 Troubleshooting:');
    console.log('  • If voice recognition fails, try the test mode first');
    console.log('  • Check microphone permissions and audio device settings');
    console.log('  • Run setup mode if you encounter dependency errors');
}

async function main() {
    const args = process.argv.slice(2);
    const mode = args[0] || 'interactive';

    if (mode === 'help' || mode === '--help' || mode === '-h') {
        printUsage();
        return;
    }

    if (mode === 'quickstart') {
        printQuickStart();
        return;
    }

    try {
        if (mode !== 'setup') {
            await checkVoiceAssistantSetup();
        }

        if (mode === 'interactive') {
            printQuickStart();
            console.log('\n🎤 Starting voice assistant...');
            console.log('Press Ctrl+C to stop\n');
        }

        await launchVoiceAssistant(mode);

    } catch (error) {
        console.error(`❌ Error: ${error.message}`);
        console.log('\n💡 Try running setup first:');
        console.log('   node scripts/voice-assistant.js setup');
        process.exit(1);
    }
}

// Run if called directly
if (require.main === module) {
    main().catch(console.error);
}

module.exports = {
    launchVoiceAssistant,
    checkVoiceAssistantSetup
};