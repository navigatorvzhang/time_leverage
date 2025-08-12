import os
import json
from dotenv import load_dotenv

CONFIG_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "config.json")

def load_config():
    """Load configuration from environment variables and config file."""
    # First load from .env file if it exists
    load_dotenv()
    
    config = {
        # Default configuration
        'model': 'gpt-3.5-turbo',
        'max_tokens': 1500,
        'openai_api_key': os.getenv('OPENAI_API_KEY')
    }
    
    # Override with config file if it exists
    if os.path.exists(CONFIG_FILE):
        try:
            with open(CONFIG_FILE, 'r') as f:
                file_config = json.load(f)
                config.update(file_config)
        except Exception as e:
            print(f"Warning: Error loading config file: {e}")
    
    # If API key is still not set, prompt user
    if not config.get('openai_api_key'):
        print("OpenAI API key not found in environment or config file.")
        config['openai_api_key'] = input("Please enter your OpenAI API key: ").strip()
        
        # Save to config file for future use
        save_config(config)
    
    return config

def save_config(config):
    """Save configuration to file."""
    try:
        with open(CONFIG_FILE, 'w') as f:
            # Don't save the API key to the file for security reasons
            file_config = {k: v for k, v in config.items() if k != 'openai_api_key'}
            json.dump(file_config, f, indent=2)
    except Exception as e:
        print(f"Warning: Could not save config file: {e}")
