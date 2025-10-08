#!/usr/bin/env python3
"""
Setup script for Claude Voice Assistant
Installs dependencies and configures the voice system for claudeLifeV2
"""

import os
import sys
import subprocess
import platform
from pathlib import Path

def run_command(command, description):
    """Run a command and handle errors"""
    print(f"📦 {description}...")
    try:
        result = subprocess.run(command, shell=True, check=True, capture_output=True, text=True)
        print(f"✅ {description} completed")
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ {description} failed: {e}")
        print(f"Error output: {e.stderr}")
        return False

def check_python_version():
    """Check if Python version is compatible"""
    version = sys.version_info
    if version.major < 3 or (version.major == 3 and version.minor < 8):
        print("❌ Python 3.8 or higher is required")
        return False
    print(f"✅ Python {version.major}.{version.minor}.{version.micro} detected")
    return True

def check_cuda_availability():
    """Check if CUDA is available for GPU acceleration"""
    try:
        import torch
        if torch.cuda.is_available():
            print(f"✅ CUDA available - {torch.cuda.device_count()} GPU(s) detected")
            print(f"   Primary GPU: {torch.cuda.get_device_name(0)}")
            return True
        else:
            print("⚠️  CUDA not available - will use CPU (slower performance)")
            return False
    except ImportError:
        print("⚠️  PyTorch not yet installed - CUDA check will be performed after installation")
        return None

def install_system_dependencies():
    """Install system-level dependencies based on OS"""
    system = platform.system().lower()

    if system == "linux":
        print("🐧 Detected Linux - installing system dependencies...")
        commands = [
            "sudo apt-get update",
            "sudo apt-get install -y python3-dev portaudio19-dev ffmpeg"
        ]
        for cmd in commands:
            if not run_command(cmd, f"Installing system dependency: {cmd.split()[-1]}"):
                return False

    elif system == "darwin":  # macOS
        print("🍎 Detected macOS - installing system dependencies...")
        if not run_command("brew install portaudio ffmpeg", "Installing portaudio and ffmpeg via Homebrew"):
            print("⚠️  Please install Homebrew first: https://brew.sh/")
            return False

    elif system == "windows":
        print("🪟 Detected Windows - manual setup may be required for some audio libraries")
        print("   If you encounter issues, please install:")
        print("   - Microsoft Visual C++ Build Tools")
        print("   - FFmpeg (via chocolatey: choco install ffmpeg)")

    return True

def install_python_dependencies():
    """Install Python dependencies"""
    voice_dir = Path(__file__).parent
    requirements_file = voice_dir / "requirements.txt"

    if not requirements_file.exists():
        print("❌ requirements.txt not found")
        return False

    # Install basic requirements first
    basic_cmd = f"{sys.executable} -m pip install --upgrade pip setuptools wheel"
    if not run_command(basic_cmd, "Upgrading pip and setuptools"):
        return False

    # Install main requirements
    install_cmd = f"{sys.executable} -m pip install -r {requirements_file}"
    if not run_command(install_cmd, "Installing Python dependencies"):
        return False

    return True

def setup_cuda_pytorch():
    """Setup CUDA-optimized PyTorch if CUDA is available"""
    try:
        import torch
        if torch.cuda.is_available():
            cuda_version = torch.version.cuda
            print(f"🚀 CUDA {cuda_version} detected - PyTorch is already CUDA-enabled")
            return True
        else:
            print("⚠️  Installing CPU-only PyTorch - for better performance, install CUDA manually")
            return True
    except ImportError:
        print("❌ PyTorch not properly installed")
        return False

def create_test_script():
    """Create a test script to verify the installation"""
    voice_dir = Path(__file__).parent
    test_script = voice_dir / "test_voice_setup.py"

    test_content = '''#!/usr/bin/env python3
"""
Test script for Claude Voice Assistant setup
"""

def test_imports():
    """Test that all required modules can be imported"""
    try:
        print("🧪 Testing imports...")

        # Test RealtimeSTT
        from RealtimeSTT import AudioToTextRecorder
        print("✅ RealtimeSTT imported successfully")

        # Test guided-capture
        from guided_capture import GuidedCapture
        print("✅ GuidedCapture imported successfully")

        # Test torch
        import torch
        print(f"✅ PyTorch {torch.__version__} imported successfully")
        if torch.cuda.is_available():
            print(f"✅ CUDA available with {torch.cuda.device_count()} GPU(s)")
        else:
            print("⚠️  CUDA not available - using CPU")

        # Test audio libraries
        import pyaudio
        print("✅ PyAudio imported successfully")

        import soundfile
        print("✅ SoundFile imported successfully")

        print("\\n🎉 All imports successful! Voice assistant is ready to use.")
        return True

    except ImportError as e:
        print(f"❌ Import error: {e}")
        return False

def test_microphone():
    """Test microphone access"""
    try:
        import pyaudio

        print("\\n🎤 Testing microphone access...")
        p = pyaudio.PyAudio()

        # List audio devices
        print("Available audio devices:")
        for i in range(p.get_device_count()):
            info = p.get_device_info_by_index(i)
            if info['maxInputChannels'] > 0:
                print(f"  {i}: {info['name']} (inputs: {info['maxInputChannels']})")

        p.terminate()
        print("✅ Microphone access test completed")
        return True

    except Exception as e:
        print(f"❌ Microphone test failed: {e}")
        return False

if __name__ == "__main__":
    print("🧪 Testing Claude Voice Assistant Setup")
    print("=" * 50)

    if test_imports() and test_microphone():
        print("\\n🎉 Setup verification successful!")
        print("\\nTo start the voice assistant, run:")
        print("python claude_voice_assistant.py")
    else:
        print("\\n❌ Setup verification failed")
        print("Please check the installation and try again")
'''

    with open(test_script, 'w') as f:
        f.write(test_content)

    print(f"✅ Test script created: {test_script}")
    return test_script

def main():
    """Main setup function"""
    print("🎙️  Claude Voice Assistant Setup")
    print("=" * 50)

    # Check Python version
    if not check_python_version():
        sys.exit(1)

    # Check CUDA availability
    cuda_available = check_cuda_availability()

    # Install system dependencies
    if not install_system_dependencies():
        print("⚠️  Some system dependencies may not have installed correctly")
        print("   You can continue, but voice features might not work properly")

    # Install Python dependencies
    if not install_python_dependencies():
        print("❌ Failed to install Python dependencies")
        sys.exit(1)

    # Setup CUDA PyTorch if available
    if cuda_available:
        setup_cuda_pytorch()

    # Create test script
    test_script = create_test_script()

    print("\n🎉 Setup completed!")
    print("\nNext steps:")
    print(f"1. Test the installation: python {test_script}")
    print("2. Start the voice assistant: python claude_voice_assistant.py")
    print("\nFor better performance, consider:")
    print("- Installing CUDA-enabled PyTorch if you have an NVIDIA GPU")
    print("- Using a good quality microphone")
    print("- Running in a quiet environment")

if __name__ == "__main__":
    main()