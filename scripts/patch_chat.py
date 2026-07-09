import re

with open('browser-use/browser_use/llm/google/chat.py', 'r') as f:
    content = f.read()

# Add rotation logic
rotation_code = """
import os

# Global state for API key rotation
_gemini_keys = []
_current_gemini_key_index = 0

def _get_available_gemini_keys():
    global _gemini_keys
    if not _gemini_keys:
        keys = [
            os.environ.get('GEMINI_API_KEY_1'),
            os.environ.get('GEMINI_API_KEY_2'),
            os.environ.get('GEMINI_API_KEY_3'),
            os.environ.get('GEMINI_API_KEY'),
        ]
        _gemini_keys = [k for k in keys if k]
    return _gemini_keys

def _rotate_gemini_key():
    global _current_gemini_key_index
    keys = _get_available_gemini_keys()
    if keys:
        _current_gemini_key_index = (_current_gemini_key_index + 1) % len(keys)
        return keys[_current_gemini_key_index]
    return None

def _get_current_gemini_key():
    keys = _get_available_gemini_keys()
    if keys:
        return keys[_current_gemini_key_index]
    return None
"""

content = content.replace("import time", "import time\n" + rotation_code)

new_get_client = """	def get_client(self) -> genai.Client:
		\"\"\"
		Returns a genai.Client instance.

		Returns:
			genai.Client: An instance of the Google genai client.
		\"\"\"
		client_params = self._get_client_params()
		
		# Override api_key with rotating key if available
		rotating_key = _get_current_gemini_key()
		if rotating_key:
			client_params['api_key'] = rotating_key
			
		# Return a fresh client if rotating keys are used, otherwise cache it
		if rotating_key and len(_get_available_gemini_keys()) > 1:
			return genai.Client(**client_params)
			
		if self._client is not None:
			return self._client
			
		self._client = genai.Client(**client_params)
		return self._client"""

pattern = re.compile(r'\tdef get_client\(self\) -> genai\.Client:.*?\t\treturn self\._client', re.DOTALL)
content = pattern.sub(new_get_client, content)

# Add rotation trigger in ainvoke retry
orig_retry = "if e.status_code in self.retryable_status_codes and attempt < self.max_retries - 1:"
new_retry = """if e.status_code in self.retryable_status_codes and attempt < self.max_retries - 1:
					# Rotate API key on failure
					if e.status_code in [429, 503, 500]:
						new_key = _rotate_gemini_key()
						self.logger.warning(f"Rotating Gemini API key. Next key index: {_current_gemini_key_index}")"""

content = content.replace(orig_retry, new_retry)

with open('browser-use/browser_use/llm/google/chat.py', 'w') as f:
    f.write(content)

