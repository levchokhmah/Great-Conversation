"""
AI Backend abstraction layer for the Historical Debate Simulator.
Supports both Cloud AI (Google Gemini) and Local AI (Ollama).
"""

import requests
import json
import google.generativeai as genai


class CloudAI:
    """Google Gemini Cloud AI backend."""

    def __init__(self, api_key: str, model_name: str = "gemini-3-flash-preview"):
        genai.configure(api_key=api_key)
        self.model = genai.GenerativeModel(model_name)
        self.name = f"☁️ Gemini ({model_name})"

    def generate(self, prompt: str, stream: bool = True):
        """Generate a response from the cloud model.
        
        Args:
            prompt: The full prompt to send.
            stream: Whether to stream the response chunk by chunk.
            
        Yields:
            Text chunks as they arrive.
        """
        if stream:
            response = self.model.generate_content(prompt, stream=True)
            for chunk in response:
                if chunk.text:
                    yield chunk.text
        else:
            response = self.model.generate_content(prompt)
            yield response.text


class LocalAI:
    """Ollama Local AI backend."""

    def __init__(self, model_name: str = "gemma3:1b", base_url: str = "http://localhost:11434"):
        self.model_name = model_name
        self.base_url = base_url
        self.name = f"🖥️ Ollama ({model_name})"

    def generate(self, prompt: str, stream: bool = True):
        """Generate a response from the local Ollama model.
        
        Args:
            prompt: The full prompt to send.
            stream: Whether to stream the response chunk by chunk.
            
        Yields:
            Text chunks as they arrive.
        """
        url = f"{self.base_url}/api/generate"
        payload = {
            "model": self.model_name,
            "prompt": prompt,
            "stream": stream,
            "options": {
                "temperature": 0.8,
                "top_p": 0.9,
                "num_predict": 300,  # limit output length for 1B models
            }
        }

        if stream:
            with requests.post(url, json=payload, stream=True, timeout=120) as resp:
                resp.raise_for_status()
                for line in resp.iter_lines():
                    if line:
                        data = json.loads(line)
                        if "response" in data and data["response"]:
                            yield data["response"]
                        if data.get("done", False):
                            break
        else:
            resp = requests.post(url, json=payload, timeout=120)
            resp.raise_for_status()
            data = resp.json()
            yield data.get("response", "")

    def check_connection(self) -> tuple[bool, str]:
        """Check if Ollama is running and the model is available.
        
        Returns:
            (success: bool, message: str)
        """
        try:
            resp = requests.get(f"{self.base_url}/api/tags", timeout=5)
            resp.raise_for_status()
            models = resp.json().get("models", [])
            model_names = [m["name"] for m in models]
            
            if self.model_name in model_names:
                return True, f"✅ Connected — {self.model_name} ready"
            
            # Try partial match (e.g., "gemma3:1b" matches "gemma3:1b")
            for name in model_names:
                if self.model_name in name or name in self.model_name:
                    return True, f"✅ Connected — {name} ready"
            
            available = ", ".join(model_names) if model_names else "none"
            return False, f"⚠️ Model '{self.model_name}' not found. Available: {available}"
        except requests.ConnectionError:
            return False, "❌ Ollama is not running. Start it with: `ollama serve`"
        except Exception as e:
            return False, f"❌ Connection error: {e}"


def get_available_models(base_url: str = "http://localhost:11434") -> list[str]:
    """Get list of models installed in Ollama.
    
    Returns:
        List of model name strings, or empty list if Ollama is not reachable.
    """
    try:
        resp = requests.get(f"{base_url}/api/tags", timeout=5)
        resp.raise_for_status()
        models = resp.json().get("models", [])
        return [m["name"] for m in models]
    except Exception:
        return []
