"""
The key difference from your Zoe team: this uses agno_client.run_agent_stream() (for a single Agent) instead of run_team_stream(). 
The user_id="bestg4u@gmail.com" is passed on every call, so memory persists correctly across all Discord sessions.
"""


import os
import asyncio
import discord
from dotenv import load_dotenv
from agno.client import AgentOSClient
# from agno.run.response import RunContentEvent, RunCompletedEvent
from agno.run.agent import RunContentEvent, RunCompletedEvent

load_dotenv()
# Loading discord bot token
import os
from dotenv import load_dotenv
load_dotenv()
DISCORD_CHARLIE_BOT_TOKEN = os.getenv("DISCORD_CHARLIE_BOT_TOKEN")
AGENT_ID = "charlie-agent"
USER_ID = "bestg4u@gmail.com"

intents = discord.Intents.default()
intents.message_content = True
bot = discord.Client(intents=intents)

agno_client = AgentOSClient(base_url="http://localhost:7018")


@bot.event
async def on_ready():
    print(f"Charlie bot connected as {bot.user}")


@bot.event
async def on_message(message):
    if message.author.bot:
        return

    async with message.channel.typing():
        response_text = ""
        async for event in agno_client.run_agent_stream(
            agent_id=AGENT_ID,
            message=message.content,
            user_id=USER_ID,  # <-- Always your user_id, memory works!
        ):
            if isinstance(event, RunContentEvent):
                response_text += event.content

    # Discord has a 2000 char limit — chunk if needed
    for i in range(0, len(response_text), 2000):
        await message.channel.send(response_text[i : i + 2000])


bot.run(DISCORD_CHARLIE_BOT_TOKEN)