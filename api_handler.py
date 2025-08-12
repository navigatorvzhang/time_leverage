import json
import os
import openai
from config import load_config
from data_handler import save_data, save_chat_history

class ChatGPTAPI:
    def __init__(self):
        config = load_config()
        openai.api_key = config.get('openai_api_key')
        self.model = config.get('model', 'gpt-3.5-turbo')
        self.max_tokens = config.get('max_tokens', 1500)
    
    def _send_request(self, prompt, interaction_type=None):
        """Send a request to ChatGPT API and return the response."""
        # Save user prompt to chat history
        save_chat_history("user", prompt, interaction_type)
        
        try:
            response = openai.ChatCompletion.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": "You are a helpful assistant that processes time tracking data."},
                    {"role": "user", "content": prompt}
                ],
                max_tokens=self.max_tokens,
                temperature=0.1
            )
            content = response.choices[0].message.content.strip()
            
            # Save assistant response to chat history
            save_chat_history("assistant", content, interaction_type)
            return content
            
        except Exception as e:
            error_msg = f"Error making API request: {e}"
            print(error_msg)
            # Save error to chat history
            save_chat_history("system", error_msg, interaction_type)
            return f"Error: {str(e)}"
    
    def _parse_json_response(self, response):
        """Parse JSON response from ChatGPT, handle error if not valid JSON."""
        try:
            return json.loads(response)
        except json.JSONDecodeError:
            print("Warning: Could not parse response as JSON")
            return response
    
    def get_formatted_table(self, raw_input):
        """Request ChatGPT to format the raw time data into a structured table."""
        prompt = f"""
        Please format the following raw time tracking data into a structured table.
        Return the result as a JSON object with 'headers' and 'data' fields, where 'data' is an array of arrays.
        
        Raw time tracking data:
        {raw_input}
        
        Format the data to show time range, duration in minutes, and activity description.
        Calculate the duration between start and end times.
        Return only the JSON response.
        """
        
        response = self._send_request(prompt, "formatting")
        return self._parse_json_response(response)
    
    def get_categorized_table(self, raw_input, categorization_logic=""):
        """Request ChatGPT to categorize the time data."""
        if categorization_logic:
            prompt = f"""
            Please categorize the following time tracking data according to this categorization logic:
            {categorization_logic}
            
            Raw time tracking data:
            {raw_input}
            
            Return the result as a JSON object with:
            - 'headers' (including a 'Category' header)
            - 'data' (array of arrays including the category for each entry)
            - 'explanation' (text explaining how you assigned each category)
            
            Return only the JSON response.
            """
        else:
            prompt = f"""
            Please categorize the following time tracking data into meaningful categories.
            Use common categories like Work, Meetings, Personal, Study, etc. based on the activity descriptions.
            
            Raw time tracking data:
            {raw_input}
            
            Return the result as a JSON object with:
            - 'headers' (including a 'Category' header)
            - 'data' (array of arrays including the category for each entry)
            - 'explanation' (text explaining how you assigned each category)
            
            Return only the JSON response.
            """
        
        response = self._send_request(prompt, "categorization")
        return self._parse_json_response(response)
    
    def get_analysis(self, raw_input, categorized_data):
        """Request ChatGPT to analyze the categorized time data."""
        prompt = f"""
        Please analyze the following categorized time tracking data:
        {json.dumps(categorized_data)}
        
        Provide:
        1. A summary table showing time spent per category (total minutes and percentage)
        2. Any interesting patterns or insights you notice
        
        Return the result as a JSON object with:
        - 'tables': array of objects, each with 'headers' and 'data' fields
        - 'insights': text with your analysis and recommendations
        
        Return only the JSON response.
        """
        
        response = self._send_request(prompt, "analysis")
        return self._parse_json_response(response)
    
    def get_updated_analysis(self, raw_input, categorized_data, analysis_change):
        """Request ChatGPT to provide an updated analysis based on user feedback."""
        prompt = f"""
        Please provide an updated analysis of this time tracking data:
        {json.dumps(categorized_data)}
        
        The user requested the following change to the analysis approach:
        "{analysis_change}"
        
        Provide:
        1. Updated tables reflecting the requested change
        2. Updated insights based on the new analysis
        
        Return the result as a JSON object with:
        - 'tables': array of objects, each with 'headers' and 'data' fields
        - 'insights': text with your analysis and recommendations
        
        Return only the JSON response.
        """
        
        response = self._send_request(prompt, "updated_analysis")
        return self._parse_json_response(response)
