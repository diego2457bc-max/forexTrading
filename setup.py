"""
Setup Script for Forex MVP
Installs dependencies and sets up the environment
"""

import subprocess
import sys
import os

def install_requirements():
    """Install required packages"""
    print("📦 Installing dependencies...")
    try:
        subprocess.check_call([sys.executable, "-m", "pip", "install", "-r", "requirements.txt"])
        print("✅ Dependencies installed successfully!")
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ Error installing dependencies: {e}")
        return False

def create_directories():
    """Create necessary directories"""
    print("📁 Creating directories...")
    try:
        os.makedirs("logs", exist_ok=True)
        print("✅ Directories created!")
        return True
    except Exception as e:
        print(f"❌ Error creating directories: {e}")
        return False

def main():
    """Main setup function"""
    print("🚀 Setting up Forex Trading MVP...")
    
    # Install dependencies
    if not install_requirements():
        return False
    
    # Create directories
    if not create_directories():
        return False
    
    print("\n🎉 Setup completed successfully!")
    print("\n📋 Next steps:")
    print("1. Update config.py with your MT5 credentials")
    print("2. Run 'python test_mvp.py' to test the system")
    print("3. Run 'python main.py' to start trading")
    
    return True

if __name__ == "__main__":
    main()
