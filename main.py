import os
import logging
import discord
from discord import app_commands

logging.basicConfig(level=logging.INFO)

TOKEN = os.getenv("DISCORD_TOKEN")
if not TOKEN:
    raise RuntimeError("Set the DISCORD_TOKEN environment variable before starting the bot.")


class PrivateMessageView(discord.ui.View):
    """A persistent button whose response is visible only to its clicker."""

    def __init__(self):
        super().__init__(timeout=None)

    @discord.ui.button(
        label="ดูข้อความส่วนตัว",
        style=discord.ButtonStyle.primary,
        custom_id="private_message_button_v1",
    )
    async def show_private_message(
        self, interaction: discord.Interaction, button: discord.ui.Button
    ):
        await interaction.response.send_message(
            "นี่คือข้อความส่วนตัวของคุณ เห็นได้เฉพาะคุณเท่านั้น",
            ephemeral=True,
        )


class DiscordBot(discord.Client):
    def __init__(self):
        super().__init__(intents=discord.Intents.default())
        self.tree = app_commands.CommandTree(self)

    async def setup_hook(self):
        self.add_view(PrivateMessageView())
        await self.tree.sync()


bot = DiscordBot()


@bot.event
async def on_ready():
    logging.info("Logged in as %s (ID: %s)", bot.user, bot.user.id)


@bot.tree.command(name="ping", description="เช็กว่าบอทยังออนไลน์อยู่ไหม")
async def ping(interaction: discord.Interaction):
    await interaction.response.send_message(f"Pong! {round(bot.latency * 1000)} ms")


@bot.tree.command(name="panel", description="แสดงปุ่มเปิดข้อความส่วนตัว")
async def panel(interaction: discord.Interaction):
    await interaction.response.send_message(
        "กดปุ่มด้านล่างเพื่อดูข้อความที่เห็นได้เฉพาะคุณ",
        view=PrivateMessageView(),
    )


bot.run(TOKEN)
