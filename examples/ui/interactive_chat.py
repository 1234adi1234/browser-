#!/usr/bin/env python3
"""
Interactive CLI Chat for Browser-Use with Gemini Key Rotation

Usage:
  python browser-use/examples/ui/interactive_chat.py

This script provides a seamless, interactive command-line interface that allows
you to converse with Gemini or run browser automation tasks while testing our
automatic round-robin API key rotation.
"""

import os
import sys
import asyncio
from typing import List

# Ensure local repository (browser_use) is accessible
sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from dotenv import load_dotenv
from browser_use import Agent, ChatGoogle

# Load environment keys
load_dotenv()

def print_banner():
	"""Print a beautiful terminal banner."""
	border = "=" * 65
	print("\033[96m" + border + "\033[0m")
	print("\033[92m" + "  🚀 GEMINI INTERACTIVE CHAT & BROWSER-USE CLI TOOL (V3.0)" + "\033[0m")
	print("\033[95m" + "  Seamless Sequential API Key Rotation & Instant Failover Enabled" + "\033[0m")
	print("\033[96m" + border + "\033[0m")
	
	# Detect and show keys status
	keys_found = []
	for i in range(1, 4):
		if os.getenv(f"GEMINI_API_KEY_{i}"):
			keys_found.append(f"Key Slot {i} (Loaded)")
		else:
			keys_found.append(f"Key Slot {i} (Empty)")
	if os.getenv("GEMINI_API_KEY"):
		keys_found.append("Primary Fallback (Loaded)")
		
	print("\033[94m" + "🔑 KEY POOL STATUS:" + "\033[0m")
	for k in keys_found:
		print(f"  - {k}")
	print("\033[96m" + border + "\033[0m")
	print("Type \033[93m'exit'\033[0m or \033[93m'quit'\033[0m to end the session.")
	print("Type \033[93m'/agent <task>'\033[0m to launch a browser automation agent.")
	print("\033[96m" + border + "\033[0m\n")


async def chat_loop():
	"""Run the main interactive chat CLI loop."""
	# Retrieve keys
	keys = [
		os.getenv("GEMINI_API_KEY_1"),
		os.getenv("GEMINI_API_KEY_2"),
		os.getenv("GEMINI_API_KEY_3"),
		os.getenv("GEMINI_API_KEY")
	]
	active_keys = [k for k in keys if k]
	
	if not active_keys:
		print("\033[91m⚠️  WARNING: No Gemini API keys found in your environment!\033[0m")
		print("Please define GEMINI_API_KEY_1, GEMINI_API_KEY_2, etc., in your .env file.\n")
		# We'll use a mock or try to proceed anyway
		fallback_key = "dummy_key_to_prevent_startup_crash"
	else:
		fallback_key = active_keys[0]

	model_name = "gemini-2.5-flash"
	print_banner()
	
	# Instantiate ChatGoogle
	try:
		llm = ChatGoogle(model=model_name, api_key=fallback_key)
	except Exception as e:
		print(f"\033[91mFailed to initialize ChatGoogle:\033[0m {e}")
		return

	while True:
		try:
			user_input = input("\033[92mYou > \033[0m").strip()
		except (KeyboardInterrupt, EOFError):
			print("\n\033[93mGoodbye!\033[0m")
			break

		if not user_input:
			continue

		if user_input.lower() in ["exit", "quit"]:
			print("\033[93mSession terminated. Goodbye!\033[0m")
			break

		# Check if they want to run a browser-use Agent task
		if user_input.startswith("/agent "):
			task = user_input[7:].strip()
			if not task:
				print("\033[91mError: Please specify a task. Example: /agent search for browser-use stars\033[0m")
				continue
				
			print(f"\n\033[95m[Agent] Launching browser-use automation for task:\033[0m '{task}'")
			print("\033[95m[Agent] Running with key rotation ChatGoogle LLM...\033[0m")
			
			try:
				# Run browser-use Agent task
				agent = Agent(
					task=task,
					llm=llm,
					use_vision=True
				)
				result = await agent.run(max_steps=20)
				print(f"\n\033[92m[Agent Result] Completed Successfully:\033[0m\n{result}\n")
			except Exception as e:
				print(f"\n\033[91m[Agent Error] Failed to run browser automation task:\033[0m {e}\n")
			continue

		# Standard chat prompt with key rotation test
		print("\033[94mGemini Proxy (thinking...) \033[0m", end="", flush=True)
		try:
			# Invoke ChatGoogle directly.
			# If a key is rate limited (429), ChatGoogle will print log warnings and rotate to the next key.
			response = await llm.ainvoke(user_input)
			print(f"\r\033[94mGemini Proxy > \033[0m\n{response.content}\n")
		except Exception as e:
			print(f"\r\033[91mError invoking ChatGoogle:\033[0m {e}\n")


if __name__ == "__main__":
	asyncio.run(chat_loop())
