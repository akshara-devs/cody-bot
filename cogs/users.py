import asyncio

import aiohttp
import discord
from discord import app_commands
from discord.ext import commands

from utils.embeds import error_embed, success_embed
from api.users import create_user

class Users(commands.Cog):
    def __init__(self, bot: commands.Bot) -> None:
        self.bot = bot

    @app_commands.command(name="register", description="Register a new user")
    async def register(self, interaction: discord.Interaction) -> None:
        await interaction.response.defer(ephemeral=True)

        try:
            user = await asyncio.wait_for(
                create_user(str(interaction.user.id)),
                timeout=10,
            )
        except asyncio.TimeoutError:
            print("Timeout Error")
            embed = error_embed(
                title="Gagal Mendaftar",
                description="Server terlalu lama merespons. Silakan coba lagi.",
            )
            await interaction.followup.send(embed=embed, ephemeral=True)
            return
        except aiohttp.ClientResponseError as exc:
            print(exc.status, exc.message)
            if exc.status == 409:
                embed = error_embed(
                    title="User Sudah Terdaftar",
                    description="User sudah terdaftar di CODY Bot sebelumnya."
                )
                await interaction.followup.send(embed=embed, ephemeral=True)
                return

            embed = error_embed(
                title="Gagal Mendaftar",
                description="Terjadi kesalahan saat mendaftar, silahkan coba lagi."
            )
            await interaction.followup.send(embed=embed, ephemeral=True)
            return
        except Exception as exc:
            print(f"Unexpected register error: {exc}")
            embed = error_embed(
                title="Gagal Mendaftar",
                description="Terjadi kesalahan saat mendaftar, silahkan coba lagi."
            )
            await interaction.followup.send(embed=embed, ephemeral=True)
            return

        if user is None:
            print("Register failed: API returned no data (likely 404 endpoint).")
            embed = error_embed(
                title="Gagal Mendaftar",
                description="Terjadi kesalahan saat mendaftar, silahkan coba lagi."
            )
            await interaction.followup.send(embed=embed, ephemeral=True)
            return

        embed = success_embed(
            title="Berhasil Mendaftar",
            description=(
                "Kamu berhasil mendaftar di CODY Bot! 🎉\n\n"
                "Selamat datang! Untuk memulai, gunakan `/help` 👉 agar kamu bisa "
                "lihat semua fitur yang tersedia."
            )
        )
        await interaction.followup.send(embed=embed, ephemeral=True)

async def setup(bot: commands.Bot) -> None:
    await bot.add_cog(Users(bot))
