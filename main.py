import discord
import requests
import os
from pathlib import Path
from dotenv import load_dotenv

import socket
socket.AF_INET = socket.AF_INET  # Force IPv4
# --- Configuration ---
# Explicitly point to your custom filename
env_path = Path(__file__).parent / "keys.env"
load_dotenv(dotenv_path=env_path)

# Load environment variables
DISCORD_TOKEN = os.getenv("DISCORD_TOKEN")
ANYTHINGLLM_URL = os.getenv("ANYTHINGLLM_URL", "http://localhost:3001")
ANYTHINGLLM_API_KEY = os.getenv("ANYTHINGLLM_API_KEY")
WORKSPACES = {
    "!ask": os.getenv("WORKSPACE_DEFAULT"),
    "!gpt": os.getenv("WORKSPACE_GPT"),
    "!gemini": os.getenv("WORKSPACE_GEMINI"),
    "!local": os.getenv("WORKSPACE_OLLAMA"),
    "!groq": os.getenv("WORKSPACE_GROQ"),
}


# Initialize Discord Client
intents = discord.Intents.default()
intents.message_content = True  # Required to read message content
client = discord.Client(intents=intents)

@client.event
async def on_ready():
    print(f"✅ Logged in as {client.user}")
    print("🤖 Available AI workspaces:")

    for command, workspace in WORKSPACES.items():
        if workspace:
            print(f"   {command} -> {workspace}")
        else:
            print(f"   {command} -> Not configured")


import asyncio

@client.event
async def on_message(message):

    if message.author == client.user:
        return

    command, _, user_query = message.content.partition(" ")

    # Check whether the command exists
    if command not in WORKSPACES:
        return

    if not user_query.strip():
        await message.channel.send(
            f"Please provide a question. Usage: `{command} <question>`"
        )
        return

    workspace = WORKSPACES[command]

    if not workspace or not ANYTHINGLLM_API_KEY:
        await message.channel.send(
            "Bot configuration is missing."
        )
        return

    api_endpoint = (
        f"{ANYTHINGLLM_URL}/api/v1/workspace/"
        f"{workspace}/chat"
    )

    headers = {
        "Authorization": f"Bearer {ANYTHINGLLM_API_KEY}",
        "Content-Type": "application/json"
    }

    payload = {
        "message": f"@agent {user_query}",
        "mode": "chat"
    }

    async with message.channel.typing():
        try:
            response = await asyncio.to_thread(
                requests.post,
                api_endpoint,
                headers=headers,
                json=payload,
                timeout=500
            )

            if response.status_code != 200:
                print("API Error:", response.text)

                await message.channel.send(
                    f"AnythingLLM error: {response.status_code}"
                )
                return

            data = response.json()

            ai_response = data.get("textResponse")
            sources = data.get("sources") or []
            metrics = data.get("metrics") or {}

            if data.get("error") or not ai_response:
                print("API Error:", data.get("error"))
                await message.channel.send("❌ No valid AI response.")
                return

            final_output = ai_response

            if sources:
                source_list = "\n".join(
                    f"• {s.get('title', 'Source')}"
                    for s in sources[:3]
                )
                final_output += f"\n\n📚 Sources:\n{source_list}"

            # Display the actual model used
            model = metrics.get("model", "Unknown")
            final_output += f"\n\n🤖 Model: {model}"

            for i in range(0, len(final_output), 2000):
                await message.channel.send(final_output[i:i + 2000])

            return

        except requests.RequestException as e:
            await message.channel.send(
                "Unable to connect to AnythingLLM."
            )
            print(e)


# Start the Bot
if __name__ == "__main__":
    if not DISCORD_TOKEN:
        print("❌ Error: Missing DISCORD_TOKEN in keys.env file.")
        print("Please ensure your 'keys.env' file contains: DISCORD_TOKEN=your_actual_token")
    elif not ANYTHINGLLM_API_KEY:
        print("❌ Error: Missing ANYTHINGLLM_API_KEY in keys.env file.")
    else:
        print("🚀 Starting bot...")
        try:
            # FIXED: Use the variable from .env, NOT the hardcoded string
            client.run(DISCORD_TOKEN)
        except discord.errors.LoginFailure:
            print("❌ Login Failed: The token in keys.env is invalid or expired.")
            print("Please check your Discord Developer Portal and update keys.env.")
        except Exception as e:
            print(f"❌ An unexpected error occurred: {e}")
