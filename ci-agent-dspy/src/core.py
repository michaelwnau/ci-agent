import os

import dspy
from google import genai
from google.genai import types


class GeminiGenAI(dspy.LM):
    """
    Custom DSPy provider for the latest Google Gen AI SDK (v1.0+).
    """
    def __init__(self, model_name="gemini-2.0-flash", api_key=None, **kwargs):
        super().__init__(model=model_name)
        self.client = genai.Client(api_key=api_key or os.environ.get("GEMINI_API_KEY"))
        self.model_name = model_name
        self.kwargs = kwargs

    def basic_request(self, prompt, **kwargs):
        # Merge default kwargs with request-specific kwargs
        config = self.kwargs.copy()
        config.update(kwargs)
        
        # Maps DSPy parameters to the new SDK's GenerateContentConfig
        generation_config = types.GenerateContentConfig(
            temperature=config.get("temperature", 0.7),
            max_output_tokens=config.get("max_tokens", 2000),
        )

        response = self.client.models.generate_content(
            model=self.model_name,
            contents=prompt,
            config=generation_config
        )
        
        # Return a list of completions (DSPy expects a list)
        return [response.text]

    def __call__(self, prompt, only_completed=True, return_sorted=False, **kwargs):
        # DSPy standard entry point
        return self.basic_request(prompt, **kwargs)
