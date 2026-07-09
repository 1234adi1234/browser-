with open('browser-use/.env.example', 'r') as f:
    content = f.read()

gemini_env = """
# --- Gemini Multiple Key Support ---
# You can provide up to 3 Gemini API keys.
# The tool will automatically load balance and rotate across these keys
# if a rate limit (429) or backend error occurs.
GEMINI_API_KEY_1=your_gemini_api_key_1
GEMINI_API_KEY_2=your_gemini_api_key_2
GEMINI_API_KEY_3=your_gemini_api_key_3
GEMINI_API_KEY=your_gemini_api_key_fallback

# Model Configuration (optional - use if you want to use other LLM providers)"""

content = content.replace("# Model Configuration (optional - use if you want to use other LLM providers)", gemini_env)

with open('browser-use/.env.example', 'w') as f:
    f.write(content)
