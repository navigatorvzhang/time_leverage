import os
import json
import datetime
from openai import OpenAI
import sys

class TimeTrackingApp:
    def __init__(self):
        self.client = OpenAI(api_key=os.getenv('OPENAI_API_KEY'))
        self.chat_history = []
        self.session_id = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
        self.ensure_directories()
    
    def ensure_directories(self):
        """Create necessary directories if they don't exist"""
        os.makedirs('data', exist_ok=True)
        os.makedirs('chat_history', exist_ok=True)
    
    def save_chat_history(self, user_input, ai_response):
        """Save chat interaction to history file"""
        timestamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        chat_entry = f"[{timestamp}] USER: {user_input}\n[{timestamp}] AI: {ai_response}\n\n"
        
        history_file = f"chat_history/session_{self.session_id}.txt"
        with open(history_file, 'a', encoding='utf-8') as f:
            f.write(chat_entry)
    
    def save_to_file(self, content, filename):
        """Save content to a file in the data directory"""
        filepath = f"data/{filename}"
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(content)
        print(f"Data saved to {filepath}")
    
    def call_chatgpt(self, prompt):
        """Make API call to ChatGPT"""
        try:
            response = self.client.chat.completions.create(
                model="gpt-4o",
                messages=[{"role": "user", "content": prompt}],
                temperature=0.7
            )
            return response.choices[0].message.content
        except Exception as e:
            print(f"Error calling ChatGPT API: {e}")
            return None
    
    def get_multiline_input(self, prompt_text):
        """Get multiline input from user"""
        print(prompt_text)
        print("(Enter a blank line to finish)")
        lines = []
        while True:
            line = input()
            if line.strip().upper() == '':
                break
            lines.append(line)
        return '\n'.join(lines)
    
    def format_raw_data(self, raw_data):
        """Step 1: Format raw time data into structured table"""
        prompt = f"""
        You are a time tracking assistant. Please convert the following raw time data into a clean, structured table format.
        
        Raw data:
        {raw_data}
        
        Please format this into a readable table with columns like: Time/Duration, Activity, Description
        Make it clear and well-organized. Use markdown table format.
        """
        
        response = self.call_chatgpt(prompt)
        if response:
            self.save_chat_history(f"Format raw data: {raw_data[:100]}...", response)
            print("\n=== FORMATTED TABLE ===")
            print(response)
            self.save_to_file(response, f"formatted_table_{self.session_id}.txt")
            return response
        return None
    
    def categorize_activities(self, formatted_data, categorization_logic=None):
        """Step 2: Categorize activities with user-defined logic"""
        if not categorization_logic:
            print("\nHow would you like to categorize your activities?")
            print("1. Let AI auto-categorize")
            print("2. Provide your own categorization template")
            choice = input("Choose (1 or 2): ").strip()
            
            if choice == "2":
                categorization_logic = self.get_multiline_input("\nEnter your categorization template/logic:")
            else:
                categorization_logic = "Auto-categorize based on common productivity categories"
        
        prompt = f"""
        Please categorize the following formatted time tracking data based on this logic: {categorization_logic}
        
        Formatted data:
        {formatted_data}
        
        Add a "Category" column to the table and assign appropriate categories. 
        Then explain your categorization logic and reasoning.
        Use markdown table format.
        """
        
        response = self.call_chatgpt(prompt)
        if response:
            self.save_chat_history(f"Categorize with logic: {categorization_logic}", response)
            print("\n=== CATEGORIZED TABLE ===")
            print(response)
            self.save_to_file(response, f"categorized_table_{self.session_id}.txt")
            return response
        return None
    
    def analyze_data(self, categorized_data):
        """Step 3: Analyze and aggregate the categorized data"""
        prompt = f"""
        Please analyze the following categorized time tracking data and provide insights:
        
        Data:
        {categorized_data}
        
        Provide:
        1. Aggregated time spent by category
        2. Key insights and patterns
        3. Recommendations for time optimization
        4. Summary statistics
        
        Present in a clear, structured format.
        """
        
        response = self.call_chatgpt(prompt)
        if response:
            self.save_chat_history("Analyze categorized data", response)
            print("\n=== ANALYSIS RESULTS ===")
            print(response)
            self.save_to_file(response, f"analysis_{self.session_id}.txt")
            return response
        return None
    
    def refine_analysis(self, analysis_data):
        """Optional: Refine analysis based on user feedback"""
        while True:
            change_request = input("\nWould you like to change how the analysis is done? (y/n): ").strip().lower()
            if change_request != 'y':
                break
            
            changes = self.get_multiline_input("\nDescribe how you'd like the analysis to be changed:")
            
            prompt = f"""
            Please modify this analysis based on the user's request:
            
            Original analysis:
            {analysis_data}
            
            User's change request:
            {changes}
            
            Provide the updated analysis.
            """
            
            response = self.call_chatgpt(prompt)
            if response:
                self.save_chat_history(f"Refine analysis: {changes}", response)
                print("\n=== REFINED ANALYSIS ===")
                print(response)
                self.save_to_file(response, f"refined_analysis_{self.session_id}.txt")
                analysis_data = response
    
    def run(self):
        """Main application loop"""
        print("=== Time Tracking Analysis App ===")
        print(f"Session ID: {self.session_id}")
        
        # Step 1: Get raw data and format
        raw_data = self.get_multiline_input("\nEnter your raw time tracking data:")
        if not raw_data.strip():
            print("No data provided. Exiting.")
            return
        
        formatted_data = self.format_raw_data(raw_data)
        if not formatted_data:
            print("Failed to format data. Exiting.")
            return
        
        # Step 2: Categorize activities
        categorized_data = self.categorize_activities(formatted_data)
        if not categorized_data:
            print("Failed to categorize data. Exiting.")
            return
        
        # Step 3: Analyze data
        analysis_data = self.analyze_data(categorized_data)
        if not analysis_data:
            print("Failed to analyze data. Exiting.")
            return
        
        # Step 4: Optional refinement
        self.refine_analysis(analysis_data)
        
        print(f"\nSession complete! All files saved with session ID: {self.session_id}")

if __name__ == "__main__":
    # Check for API key
    if not os.getenv('OPENAI_API_KEY'):
        print("Please set your OPENAI_API_KEY environment variable")
        sys.exit(1)
    
    app = TimeTrackingApp()
    app.run()
