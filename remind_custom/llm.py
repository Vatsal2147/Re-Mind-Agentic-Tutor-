import json
import os

from dotenv import load_dotenv
from google import genai

load_dotenv()

DEFAULT_MODEL = os.getenv("GEMINI_MODEL", "gemini-3.1-flash-lite")

class LLM:
    def __init__(self, model = DEFAULT_MODEL, api_key = None):
            self.model = model
            key = api_key or os.getenv("GEMINI_API_KEY")
            self.offline = False if api_key else True
            if not self.offline:
                from google import genai
                self.client = genai.Client(api_key = key)
                
    def chat(self, messages, system = None):
        if self.offline:
            return f"(offline mode) You said: {messages[-1]['content']}"
        from google.genai import types
        contents = []
        for msg in messages:
            if msg["role"] == "user":
                role = "user"
            else:
                role = "model"
            parts = [types.Part.from_text(text = msg['content'])] #created list containing actual message as a Part obejct
            content = types.Content(role = role, parts = parts)
            contents.append(content)
        
            config = types.GenerateContentConfig(system_instruction=system) if system else None  
    
            response = self.client.models.generate_content(model = self.model, contents = contents, config = config)
            return response.text
    def json(self, prompt, fallback):
        if self.offline:
            return fallback
        from google.genai import types
        config = types.GenerateContentConfig(response_mime_type="application/json") 
        try:
            response = self.client.models.generate_content(model = self.model, contents = prompt, config = config)
            return json.loads(response.text)
        except Exception:
            return fallback