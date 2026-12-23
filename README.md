# AnythingLLM to Discord Bot

Use OpenAI, Google Gemini, Ollama, and Groq from one Discord bot. Each command sends your question to one AnythingLLM workspace. You can use `!ask` as a shortcut for your favorite workspace.

**Adding Groq to an existing setup?** Configure Groq in AnythingLLM, set `WORKSPACE_GROQ` to the workspace slug, restart the bot, and try `!groq Explain recursion in one sentence.`

## Commands

| Discord example | Workspace variable | Suggested provider |
| --- | --- | --- |
| `!ask What is a Python list?` | `WORKSPACE_DEFAULT` | Your default |
| `!gpt Review this function: def double(x): return x * 2` | `WORKSPACE_GPT` | OpenAI |
| `!gemini Explain a database index.` | `WORKSPACE_GEMINI` | Google Gemini |
| `!local Write a Python loop.` | `WORKSPACE_OLLAMA` | Ollama |
| `!groq Show me how to reverse a string.` | `WORKSPACE_GROQ` | Groq |

The command selects a workspace. AnythingLLM selects the model. Replies include the model name when available and up to three source titles. The bot splits long replies into chunks of up to 2,000 characters.

## Quick start

### 1. Install the Python dependencies

Download [main.py](main.py) into a new local folder or clone this repository. Open a terminal in the folder containing `main.py`. Use Python 3.10 or newer.

```sh
python -m pip install discord.py requests python-dotenv
```

### 2. Connect Discord

1. Create or select an application in the [Discord Developer Portal](https://discord.com/developers/applications).
2. Open **Bot** and enable **Message Content Intent** under **Privileged Gateway Intents**. Save your changes.
3. Keep the bot token private. Invite the bot to your server with **View Channel** and **Send Messages** permissions in your test channel.

### 3. Configure AnythingLLM

1. Start AnythingLLM. Configure the providers you want to use in [LLM settings](https://docs.anythingllm.com/setup/llm-configuration/overview). Enter cloud provider keys there. For Ollama, make sure AnythingLLM can reach the running Ollama server.
2. Create a workspace for each model you want to select independently. Set its provider and model, then test a question inside the workspace.
3. Create an [AnythingLLM API key](https://docs.anythingllm.com/features/api) with access to your chosen workspaces. One key can serve all five commands.
4. Open `/api/docs` on your AnythingLLM server, for example [localhost:3001/api/docs](http://localhost:3001/api/docs). Click **Authorize**, enter the AnythingLLM key, and run **GET /v1/workspaces**.
5. Find each workspace by name and copy its exact `slug`. A workspace named `Coding Groq` might have the slug `coding-groq-2`. Use the slug returned by the API, including any suffix.

### 4. Set the bot configuration

> [!WARNING]
> Git tracks the repository's `keys.env`. Keep real credentials out of commits, screenshots, and issues. If you cloned the repository, use environment variables or keep your configured copy of the bot outside the clone.

In a private folder, save the following as `keys.env` beside `main.py`. Replace the placeholders and example slugs. If you downloaded the existing template, replace its contents so each setting appears once.

```dotenv
DISCORD_TOKEN=your_discord_bot_token
ANYTHINGLLM_URL=http://localhost:3001
ANYTHINGLLM_API_KEY=your_anythingllm_api_key

WORKSPACE_DEFAULT=coding-gpt
WORKSPACE_GPT=coding-gpt
WORKSPACE_GEMINI=coding-gemini
WORKSPACE_OLLAMA=coding-ollama
WORKSPACE_GROQ=coding-groq
```

This example sends both `!ask` and `!gpt` to the same workspace. Leave unused workspace variables blank. Use the AnythingLLM server address reachable from the bot, without a trailing slash or `/api` suffix.

### 5. Run and verify

```sh
python main.py
```

Check the command-to-workspace mappings printed at startup. Send `!groq Explain recursion in one sentence.` in Discord and check the model shown in the reply. Restart the bot after changing `keys.env`.

## Troubleshooting

| Symptom | What to check |
| --- | --- |
| The bot ignores a command | Use lowercase and a space before your question. Check Message Content Intent and channel permissions. |
| Bot configuration is missing | Check the command's workspace variable and the startup output. Existing environment variables take precedence over `keys.env`. |
| HTTP 403 | Check the AnythingLLM key and its access to the workspace. |
| A different model replies | Compare the startup slug with `GET /v1/workspaces`. Check the workspace's chat and agent model settings. |
| No valid AI response | In the API docs, run `POST /v1/workspace/{slug}/chat` with the body below. Check `error`, `textResponse`, and `metrics.model`. |

The bot prefixes each question with `@agent`. This request reproduces what it sends for `!groq Hello` when you select the Groq workspace slug.

```json
{
  "message": "@agent Hello",
  "mode": "chat"
}
```

If plain `Hello` works but `@agent Hello` fails, check the workspace's agent configuration and model tool support.

## Before sharing the bot

The current bot does not separate chat history by Discord user or restrict commands by role. Start in a private test channel and review the documents and agent tools available to each workspace before inviting others.

[Watch the original project video](https://youtu.be/R4jhLV136LI) · [Report a bug or suggest a feature](https://github.com/CoderBryan2012/ANYTHINGLLM-TO-DISCORD-BOT/issues)
