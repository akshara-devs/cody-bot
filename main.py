import asyncio
import os
import sys

import discord
from discord.ext import commands
from dotenv import load_dotenv

from api.client import close_api_session, create_api_session

load_dotenv()

REQUIRED_ENV = ["TOKEN_BOT", "API_BASE_URL", "INTERNAL_API_KEY"]
TOKEN = os.getenv("TOKEN_BOT")
COGS = [
    "cogs.users",
    "cogs.help",
]

missing = [key for key in REQUIRED_ENV if not os.getenv(key)]
if missing:
    print(f"The required environment variables are not set: {', '.join(missing)}")
    sys.exit(1)


intents = discord.Intents.default()
intents.message_content = True
intents.members = True

bot = commands.Bot(command_prefix="!", intents=intents)

@bot.event
async def on_ready() -> None:
    print(f"Successfully logged in as {bot.user}!")
    print(f"Connected to {len(bot.guilds)} servers")
    try:
        synced = await bot.tree.sync()
        print(f"Successfully synced {len(synced)} slash commands")
    except Exception as e:
        print(f"Failed to sync commands: {e}")

@bot.tree.command(name="ping", description="Check if the bot is online")
async def ping(interaction: discord.Interaction) -> None:
    latency = round(bot.latency * 1000)
    await interaction.response.send_message(
        f"🏓 Pong! Latency: **{latency}ms**", ephemeral=True
    )

async def main() -> None:
    async with bot:
        try:
            print("Preparing to connect to API...")
            await create_api_session()
            print("API client successfully prepared!")

            for cog in COGS:
                await bot.load_extension(cog)
                print(f"Cog '{cog}' successfully loaded")

            await bot.start(TOKEN)
        finally:
            await close_api_session()
            print("Bot shutdown, API connection closed.")


asyncio.run(main())
