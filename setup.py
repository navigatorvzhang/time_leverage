import os
import subprocess
import sys

def setup():
    """Setup the time tracking app"""
    print("Setting up Time Tracking App...")
    
    # Install requirements
    print("Installing dependencies...")
    subprocess.check_call([sys.executable, "-m", "pip", "install", "-r", "requirements.txt"])
    
    # Create .env file if it doesn't exist
    if not os.path.exists('.env'):
        print("\nCreating .env file...")
        api_key = input("Enter your OpenAI API key: ").strip()
        with open('.env', 'w') as f:
            f.write(f"OPENAI_API_KEY={api_key}\n")
        print(".env file created!")
    
    # Create directories
    os.makedirs('data', exist_ok=True)
    os.makedirs('chat_history', exist_ok=True)
    
    print("\nSetup complete!")
    print("Run 'python main.py' to start the app")

if __name__ == "__main__":
    setup()
