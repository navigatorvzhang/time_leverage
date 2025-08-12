import os
import json
from datetime import datetime

DATA_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data")

def ensure_data_dir():
    """Ensure the data directory exists."""
    if not os.path.exists(DATA_DIR):
        os.makedirs(DATA_DIR)

def save_data(name, data):
    """Save data to a JSON file with timestamp."""
    ensure_data_dir()
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = f"{name}_{timestamp}.json"
    filepath = os.path.join(DATA_DIR, filename)
    
    # Handle non-serializable objects
    try:
        with open(filepath, 'w') as f:
            json.dump(data, f, indent=2)
    except TypeError as e:
        print(f"Warning: Could not serialize some data: {e}")
        # Convert the data to a string representation if it can't be serialized
        with open(filepath, 'w') as f:
            json.dump(str(data), f, indent=2)
    
    # Also save as latest version
    latest_filepath = os.path.join(DATA_DIR, f"{name}_latest.json")
    try:
        with open(latest_filepath, 'w') as f:
            json.dump(data, f, indent=2)
    except TypeError as e:
        with open(latest_filepath, 'w') as f:
            json.dump(str(data), f, indent=2)
    
    return filepath

def load_data(name):
    """Load the latest data for a given name."""
    filepath = os.path.join(DATA_DIR, f"{name}_latest.json")
    if not os.path.exists(filepath):
        return None
    
    try:
        with open(filepath, 'r') as f:
            return json.load(f)
    except Exception as e:
        print(f"Error loading data from {filepath}: {e}")
        return None

def save_chat_history(role, content, interaction_type=None):
    """Save chat interaction to history file.
    
    Args:
        role (str): 'user' or 'assistant'
        content (str): The message content
        interaction_type (str, optional): Type of interaction (formatting, categorizing, analysis, etc.)
    """
    ensure_data_dir()
    history_file = os.path.join(DATA_DIR, "chat_history.txt")
    
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    
    # Format the header line
    header = f"[{timestamp}] {role.upper()}"
    if interaction_type:
        header += f" ({interaction_type})"
    
    # Format the content, handling potential JSON
    if isinstance(content, (dict, list)):
        try:
            formatted_content = json.dumps(content, ensure_ascii=False, indent=2)
        except:
            formatted_content = str(content)
    else:
        formatted_content = str(content)
    
    with open(history_file, 'a', encoding='utf-8') as f:
        f.write(f"{header}:\n{formatted_content}\n\n")
        
    return history_file
