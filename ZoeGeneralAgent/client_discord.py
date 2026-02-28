import os
import discord
from dotenv import load_dotenv
from agno.client import AgentOSClient
from agno.run.team import RunContentEvent, RunCompletedEvent

load_dotenv()

DISCORD_TOKEN = os.getenv("DISCORD_ZOE_BOT_TOKEN")
TEAM_ID = "zoe-team"
USER_ID = "bestg4u@gmail.com"

intents = discord.Intents.default()
intents.message_content = True
bot = discord.Client(intents=intents)

agno_client = AgentOSClient(base_url="http://localhost:7777")


@bot.event
async def on_ready():
    print(f"Zoe bot connected as {bot.user}")


@bot.event
async def on_message(message):
    if message.author.bot:
        return

    async with message.channel.typing():
        response_text = ""
        async for event in agno_client.run_team_stream(
            team_id=TEAM_ID,
            message=message.content,
            user_id=USER_ID,  # <-- Memory always tied to you
        ):
            if isinstance(event, RunContentEvent):
                response_text += event.content

    # Discord 2000 char limit — chunk if needed
    if not response_text:
        response_text = "I couldn't generate a response. Please try again."

    for i in range(0, len(response_text), 2000):
        await message.channel.send(response_text[i : i + 2000])


bot.run(DISCORD_TOKEN)