import logging
import os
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
        label="ดูโปรไฟล์ Discord",
        style=discord.ButtonStyle.primary,
        custom_id="private_message_button_v1",
    )
    async def show_private_message(
        self, interaction: discord.Interaction, _: discord.ui.Button
    ):
        user = interaction.user
        embed = discord.Embed(
            title="รายละเอียดบัญชี Discord ของคุณ",
            color=discord.Color.blurple(),
        )
        embed.set_thumbnail(url=user.display_avatar.url)
        embed.add_field(name="ชื่อผู้ใช้", value=f"`{user.name}`", inline=True)
        embed.add_field(name="ชื่อที่แสดง", value=user.display_name, inline=True)
        embed.add_field(name="User ID", value=f"`{user.id}`", inline=False)
        embed.add_field(
            name="สร้างบัญชีเมื่อ",
            value=f"<t:{int(user.created_at.timestamp())}:F>",
            inline=False,
        )
        embed.add_field(
            name="ลิงก์รูปโปรไฟล์",
            value=f"[เปิดรูปโปรไฟล์]({user.display_avatar.url})",
            inline=False,
        )

        if isinstance(user, discord.Member):
            embed.add_field(name="เซิร์ฟเวอร์", value=user.guild.name, inline=True)
            if user.nick:
                embed.add_field(name="ชื่อเล่นในเซิร์ฟเวอร์", value=user.nick, inline=True)
            if user.joined_at:
                embed.add_field(
                    name="เข้าร่วมเซิร์ฟเวอร์เมื่อ",
                    value=f"<t:{int(user.joined_at.timestamp())}:F>",
                    inline=False,
                )

            roles = [role.mention for role in user.roles if not role.is_default()]
            role_text = ", ".join(roles) if roles else "ไม่มีบทบาทเพิ่มเติม"
            if len(role_text) > 1024:
                role_text = role_text[:1020] + "..."
            embed.add_field(name="ยศในเซิร์ฟเวอร์", value=role_text, inline=False)

        await interaction.response.send_message(
            embed=embed,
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
    if bot.user:
        logging.info("Logged in as %s (ID: %s)", bot.user, bot.user.id)


@bot.tree.command(name="ping", description="เช็กว่าบอทยังออนไลน์อยู่ไหม")
async def ping(interaction: discord.Interaction):
    await interaction.response.send_message(f"Ping! {round(bot.latency * 1000)} ms")


@bot.tree.command(name="ดูบัญชีของฉัน", description="ดูโปรไฟล์ Discord")
async def panel(interaction: discord.Interaction):
    await interaction.response.send_message(
        "กดปุ่มด้านล่างเพื่อดูข้อมูลบัญชีของคุณ:",
        view=PrivateMessageView(),
    )


bot.run(TOKEN)
