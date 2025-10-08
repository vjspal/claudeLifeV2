#!/usr/bin/env python3
"""
RealtimeSTT Voice Service - Docker Container
Provides WebSocket API for real-time voice processing
"""

import asyncio
import json
import logging
from typing import Dict, Any

import uvicorn
from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from RealtimeSTT import AudioToTextRecorder

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(title="RealtimeSTT Voice Service")

class VoiceProcessor:
    """Real-time voice processor using RealtimeSTT"""

    def __init__(self):
        self.recorder = None
        self.is_active = False
        self.websocket = None

    async def initialize(self):
        """Initialize RealtimeSTT recorder"""
        try:
            self.recorder = AudioToTextRecorder(
                model="base",
                language="en",
                device="cpu",  # Use CPU for Docker compatibility

                # Voice activity detection
                silero_sensitivity=0.6,
                webrtc_sensitivity=2,
                post_speech_silence_duration=1.0,
                min_length_of_recording=1.0,

                # Real-time transcription
                enable_realtime_transcription=True,
                realtime_model_type="tiny",

                # Callbacks
                on_recording_start=self.on_recording_start,
                on_recording_stop=self.on_recording_stop,
                on_realtime_transcription_update=self.on_realtime_update,

                # Wake word support
                wake_words="jarvis,hey claude",
                wake_words_sensitivity=0.6,
                on_wakeword_detected=self.on_wake_word,

                spinner=False,
                level=logging.WARNING
            )

            logger.info("RealtimeSTT recorder initialized successfully")
            return True

        except Exception as e:
            logger.error(f"Failed to initialize RealtimeSTT: {e}")
            return False

    def on_recording_start(self):
        """Called when recording starts"""
        asyncio.create_task(self.send_event("recording_start", {"status": "listening"}))

    def on_recording_stop(self):
        """Called when recording stops"""
        asyncio.create_task(self.send_event("recording_stop", {"status": "processing"}))

    def on_realtime_update(self, text: str):
        """Called with real-time transcription updates"""
        asyncio.create_task(self.send_event("realtime_transcription", {"text": text}))

    def on_wake_word(self):
        """Called when wake word is detected"""
        asyncio.create_task(self.send_event("wake_word_detected", {"status": "activated"}))

    async def send_event(self, event_type: str, data: Dict[str, Any]):
        """Send event to connected WebSocket"""
        if self.websocket:
            try:
                message = {
                    "type": event_type,
                    "data": data,
                    "timestamp": asyncio.get_event_loop().time()
                }
                await self.websocket.send_text(json.dumps(message))
            except Exception as e:
                logger.error(f"Failed to send event: {e}")

    async def start_listening(self):
        """Start continuous listening"""
        if not self.recorder:
            return False

        self.is_active = True

        try:
            # Start real-time processing
            while self.is_active:
                if self.recorder:
                    text = self.recorder.text()
                    if text:
                        await self.send_event("final_transcription", {
                            "text": text,
                            "confidence": 1.0
                        })

                await asyncio.sleep(0.1)  # Small delay to prevent busy loop

        except Exception as e:
            logger.error(f"Error in listening loop: {e}")
            return False

    async def stop_listening(self):
        """Stop listening"""
        self.is_active = False
        if self.recorder:
            try:
                self.recorder.shutdown()
            except Exception as e:
                logger.error(f"Error shutting down recorder: {e}")

# Global voice processor instance
voice_processor = VoiceProcessor()

@app.on_event("startup")
async def startup_event():
    """Initialize the voice processor on startup"""
    success = await voice_processor.initialize()
    if not success:
        logger.error("Failed to initialize voice processor")

@app.on_event("shutdown")
async def shutdown_event():
    """Clean shutdown"""
    await voice_processor.stop_listening()

@app.websocket("/ws/voice")
async def websocket_voice_endpoint(websocket: WebSocket):
    """WebSocket endpoint for real-time voice processing"""
    await websocket.accept()
    voice_processor.websocket = websocket

    logger.info("Voice WebSocket connection established")

    try:
        # Send initialization message
        await voice_processor.send_event("connected", {"status": "ready"})

        # Start listening task
        listen_task = asyncio.create_task(voice_processor.start_listening())

        # Handle incoming messages
        while True:
            try:
                data = await websocket.receive_text()
                message = json.loads(data)

                command = message.get("command")

                if command == "start_listening":
                    if not voice_processor.is_active:
                        listen_task = asyncio.create_task(voice_processor.start_listening())
                        await voice_processor.send_event("listening_started", {"status": "active"})

                elif command == "stop_listening":
                    await voice_processor.stop_listening()
                    if listen_task:
                        listen_task.cancel()
                    await voice_processor.send_event("listening_stopped", {"status": "inactive"})

                elif command == "ping":
                    await voice_processor.send_event("pong", {"status": "alive"})

            except WebSocketDisconnect:
                break
            except json.JSONDecodeError:
                await voice_processor.send_event("error", {"message": "Invalid JSON received"})
            except Exception as e:
                logger.error(f"Error processing message: {e}")
                await voice_processor.send_event("error", {"message": str(e)})

    except WebSocketDisconnect:
        logger.info("Voice WebSocket connection closed")
    finally:
        voice_processor.websocket = None
        await voice_processor.stop_listening()

@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "service": "RealtimeSTT Voice Service",
        "recorder_active": voice_processor.is_active
    }

@app.get("/")
async def root():
    """Root endpoint with service info"""
    return {
        "service": "RealtimeSTT Voice Service",
        "version": "1.0.0",
        "endpoints": {
            "websocket": "/ws/voice",
            "health": "/health"
        },
        "features": [
            "Real-time speech-to-text",
            "Voice activity detection",
            "Wake word detection",
            "WebSocket streaming"
        ]
    }

if __name__ == "__main__":
    uvicorn.run(
        "voice_service:app",
        host="0.0.0.0",
        port=8000,
        log_level="info",
        reload=False
    )