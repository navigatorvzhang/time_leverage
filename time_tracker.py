import os
import json
import sys
from datetime import datetime
from tabulate import tabulate
from api_handler import ChatGPTAPI
from data_handler import save_data, load_data, save_chat_history

def display_table(table_data, headers=None):
    """Display data in a formatted table."""
    print(tabulate(table_data, headers=headers, tablefmt="grid"))

def main():
    print("=== Time Tracking App ===")
    print("Enter your time-based activities (format: HH:MM-HH:MM Activity description)")
    print("You can paste multiple lines at once. Enter a blank line when finished.")
    print("Example:")
    print("09:00-10:30 Team meeting")
    print("10:30-12:00 Project work")
    print("13:00-14:30 Client call\n")
    
    print("Enter your activities:")
    
    # Step 1: Collect raw time tracking data as a block of text
    lines = []
    try:
        while True:
            line = input()
            if not line.strip():
                break
            lines.append(line)
    except EOFError:
        # Handle EOF (Ctrl+D) as input termination
        pass
    except KeyboardInterrupt:
        # Handle Ctrl+C
        print("\nInput interrupted. Processing what was entered.")
        
    if not lines:
        print("No data entered. Exiting.")
        return
        
    # Process the input
    raw_input = "\n".join(lines)
    print(f"\nReceived {len(lines)} time entries.")
    
    # Save raw input to chat history
    save_chat_history("user", raw_input, "raw_input")
    
    # Initialize API handler
    api = ChatGPTAPI()
    
    # Step 2: Format raw data through ChatGPT API
    print("\nFormatting your time entries...")
    formatted_data = api.get_formatted_table(raw_input)
    
    # Display and save formatted data
    print("\n=== Formatted Time Activities ===")
    if isinstance(formatted_data, dict):
        if 'data' in formatted_data and 'headers' in formatted_data:
            display_table(formatted_data['data'], formatted_data['headers'])
        else:
            # Try to convert the dictionary to a table format
            headers = list(formatted_data.keys())
            if all(isinstance(formatted_data[key], list) for key in headers):
                # Transpose data if it's column-oriented
                data = list(zip(*[formatted_data[key] for key in headers]))
                display_table(data, headers)
            else:
                # Just display key-value pairs
                display_table([[k, v] for k, v in formatted_data.items()], ["Field", "Value"])
    elif isinstance(formatted_data, list):
        # If it's a list of dictionaries, extract keys as headers
        if formatted_data and isinstance(formatted_data[0], dict):
            headers = list(formatted_data[0].keys())
            data = [[item[h] for h in headers] for item in formatted_data]
            display_table(data, headers)
        else:
            # Just display the list as is
            display_table([[i, item] for i, item in enumerate(formatted_data)], ["Index", "Value"])
    else:
        print("Could not format data as table. Raw output:")
        print(formatted_data)
    
    formatted_result = {"raw_input": raw_input, "formatted_data": formatted_data}
    save_data("formatted_activities", formatted_result)
    
    # Step 3: Ask user for categorization logic
    print("\nHow would you like to categorize these activities?")
    print("1. Use default categorization")
    print("2. Provide custom categorization template")
    choice = input("Enter your choice (1 or 2): ")
    
    categorization_logic = ""
    if choice == "2":
        print("\nEnter your categorization template/logic (e.g., 'Meeting: all activities containing 'meet', 'call', 'discussion')")
        print("Enter a blank line to finish:")
        
        template_lines = []
        while True:
            line = input()
            if not line.strip():
                break
            template_lines.append(line)
        
        categorization_logic = "\n".join(template_lines)
    
    # Step 4: Get categorized table from ChatGPT API
    print("\nCategorizing your activities...")
    categorized_data = api.get_categorized_table(raw_input, categorization_logic)
    
    # Display and save categorized data
    print("\n=== Categorized Time Activities ===")
    if isinstance(categorized_data, dict):
        display_table(categorized_data.get('data', []), categorized_data.get('headers', None))
        
        if categorized_data.get('explanation'):
            print("\nCategorization Explanation:")
            print(categorized_data['explanation'])
    else:
        print(categorized_data)
    
    categorized_result = {
        "raw_input": raw_input, 
        "categorization_logic": categorization_logic, 
        "categorized_data": categorized_data
    }
    save_data("categorized_activities", categorized_result)
    
    # Step 5: Get analysis from ChatGPT API
    print("\nAnalyzing your time activities...")
    analysis_data = api.get_analysis(raw_input, categorized_data)
    
    # Display and save analysis
    print("\n=== Time Analysis ===")
    if isinstance(analysis_data, dict):
        if analysis_data.get('tables'):
            for i, table in enumerate(analysis_data['tables']):
                print(f"\nAnalysis Table {i+1}:")
                display_table(table.get('data', []), table.get('headers', None))
        
        if analysis_data.get('insights'):
            print("\nInsights:")
            print(analysis_data['insights'])
    else:
        print(analysis_data)
    
    analysis_result = {
        "raw_input": raw_input,
        "analysis_data": analysis_data
    }
    save_data("activity_analysis", analysis_result)
    
    # Step 6: Allow user to request changes to analysis
    print("\nWould you like to change the way the analysis is performed? (yes/no)")
    analysis_change_response = input().lower()
    
    if analysis_change_response.startswith('y'):
        print("Please describe how you would like the analysis to be changed:")
        analysis_change = input()
        
        # Save analysis change request to chat history
        save_chat_history("user", analysis_change, "analysis_change_request")
        
        print("\nGenerating updated analysis...")
        updated_analysis = api.get_updated_analysis(raw_input, categorized_data, analysis_change)
        
        print("\n=== Updated Time Analysis ===")
        if isinstance(updated_analysis, dict):
            if updated_analysis.get('tables'):
                for i, table in enumerate(updated_analysis['tables']):
                    print(f"\nAnalysis Table {i+1}:")
                    display_table(table.get('data', []), table.get('headers', None))
            
            if updated_analysis.get('insights'):
                print("\nInsights:")
                print(updated_analysis['insights'])
        else:
            print(updated_analysis)
        
        updated_analysis_result = {
            "raw_input": raw_input,
            "analysis_change": analysis_change,
            "updated_analysis": updated_analysis
        }
        save_data("updated_activity_analysis", updated_analysis_result)
    
    print("\nAll data has been saved.")
    print(f"Chat history has been saved to {os.path.join(DATA_DIR, 'chat_history.txt')}")

if __name__ == "__main__":
    main()
