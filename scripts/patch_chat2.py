import re

with open('browser-use/browser_use/llm/google/chat.py', 'r') as f:
    content = f.read()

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
			
		# Always recreate client if we are rotating keys to ensure the new key is used
		self._client = genai.Client(**client_params)
		return self._client"""

# Find the get_client method using regex
pattern = re.compile(r'\tdef get_client\(self\) -> genai\.Client:.*?\t\treturn self\._client', re.DOTALL)
content = pattern.sub(new_get_client, content)

with open('browser-use/browser_use/llm/google/chat.py', 'w') as f:
    f.write(content)

