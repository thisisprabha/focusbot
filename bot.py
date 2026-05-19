"""FocusBot — Discord progress tracking bot."""
import asyncio
import json
from datetime import datetime, timedelta

import discord
from discord import app_commands
from discord.ext import tasks

from config import DISCORD_TOKEN, DISCORD_GUILD_ID, FOCUS_DURATION_MIN
from storage import init_db, set_user, start_focus, end_focus, is_in_focus, get_recent_commits

intents = discord.Intents.default()
intents.message_content = True
intents.members = True

bot = discord.Client(intents=intents)
tree = app_commands.CommandTree(bot)

MY_GUILD = discord.Object(id=int(DISCORD_GUILD_ID)) if DISCORD_GUILD_ID else None


@bot.event
async def on_ready():
    await init_db()
    if MY_GUILD:
        tree.copy_global_to(guild=MY_GUILD)
        await tree.sync(guild=MY_GUILD)
        print(f"Synced commands to guild {DISCORD_GUILD_ID}")
    else:
        await tree.sync()
        print("Synced commands globally")
    print(f"Logged in as {bot.user} (ID: {bot.user.id})")


@bot.event
async def on_message(message: discord.Message):
    if message.author.bot:
        return
    if await is_in_focus(str(message.author.id)):
        # Optional: DM user that they got pinged while in focus
        if message.mentions and bot.user not in message.mentions:
            dm = (
                f"🔕 **Focus mode on** — you were pinged in {message.channel.mention}\n"
                f"*Message:* {message.content[:100]}{'…' if len(message.content) > 100 else ''}"
            )
            try:
                await message.author.send(dm)
            except discord.Forbidden:
                pass
    await bot.process_commands(message)


# ── Slash Commands ──

@tree.command(name="focus", description="Enter focus mode. Blocks pings for a set duration.")
@app_commands.describe(minutes="Focus duration in minutes (default: 25)")
async def focus_cmd(interaction: discord.Interaction, minutes: int = FOCUS_DURATION_MIN):
    discord_id = str(interaction.user.id)
    await set_user(discord_id)
    until = await start_focus(discord_id, minutes)
    local_until = until + timedelta(hours=5, minutes=30)  # IST
    embed = discord.Embed(
        title="🔇 Focus Mode Activated",
        description=f"Pings suppressed for **{minutes} min**\nUntil <t:{int(until.timestamp())}:T>",
        color=discord.Color.green(),
    )
    embed.set_footer(text=f"IST: {local_until.strftime('%H:%M')}")
    await interaction.response.send_message(embed=embed)


@tree.command(name="unfocus", description="End focus mode early.")
async def unfocus_cmd(interaction: discord.Interaction):
    discord_id = str(interaction.user.id)
    if not await is_in_focus(discord_id):
        await interaction.response.send_message("You're not in focus mode.", ephemeral=True)
        return
    await end_focus(discord_id)
    await interaction.response.send_message("✅ Focus mode ended. You're back online.")


@tree.command(name="status", description="Show what you've been working on (from GitHub activity).")
async def status_cmd(interaction: discord.Interaction):
    await interaction.response.defer(thinking=True)
    commits = await get_recent_commits(hours=24)
    if not commits:
        await interaction.followup.send("No GitHub activity in the last 24 hours. Push some code 💀")
        return

    embed = discord.Embed(
        title="📊 Last 24 Hours — GitHub Activity",
        color=discord.Color.blurple(),
        timestamp=datetime.utcnow(),
    )
    repos = {}
    for c in commits[:10]:
        repo = c["repo_name"]
        payload = json.loads(c["payload"])
        event_type = c["event_type"]
        if repo not in repos:
            repos[repo] = []
        if event_type == "push":
            commit_msg = payload.get("commits", [{}])[0].get("message", "Unknown commit")[:60]
            repos[repo].append(f"📝 `{commit_msg}`")
        elif event_type == "pull_request":
            pr_action = payload.get("action", "update")
            pr_title = payload.get("pull_request", {}).get("title", "PR")[:60]
            repos[repo].append(f"🔀 {pr_action.title()}: `{pr_title}`")

    for repo, items in list(repos.items())[:5]:
        embed.add_field(name=repo, value="\n".join(items[:3]), inline=False)

    await interaction.followup.send(embed=embed)


@tree.command(name="summary", description="Generate a daily work summary.")
async def summary_cmd(interaction: discord.Interaction):
    await interaction.response.defer(thinking=True)
    commits = await get_recent_commits(hours=24)
    if not commits:
        await interaction.followup.send("No activity to summarize. Go make something 🔥")
        return

    lines = [f"## Daily Summary — {datetime.now().strftime('%b %d')}", ""]
    repos = {}
    for c in commits:
        repo = c["repo_name"]
        payload = json.loads(c["payload"])
        event_type = c["event_type"]
        if repo not in repos:
            repos[repo] = {"commits": 0, "prs": 0, "messages": []}
        if event_type == "push":
            repos[repo]["commits"] += len(payload.get("commits", []))
            msg = payload.get("commits", [{}])[0].get("message", "")
            if msg:
                repos[repo]["messages"].append(msg)
        elif event_type == "pull_request":
            repos[repo]["prs"] += 1

    for repo, data in repos.items():
        lines.append(f"**{repo}**")
        lines.append(f"- {data['commits']} commits, {data['prs']} PRs")
        if data["messages"]:
            lines.append(f"- Latest: `{data['messages'][0][:50]}`")
        lines.append("")

    summary = "\n".join(lines)
    fname = f"summary_{datetime.now().strftime('%Y%m%d')}.md"
    await interaction.followup.send(
        content=summary[:1900] + ("…" if len(summary) > 1900 else ""),
        file=discord.File(fp=__import__("io").BytesIO(summary.encode()), filename=fname),
    )


@tree.command(name="linkgithub", description="Link your GitHub username to FocusBot.")
@app_commands.describe(username="Your GitHub username (no @)")
async def linkgithub_cmd(interaction: discord.Interaction, username: str):
    await set_user(str(interaction.user.id), github_username=username)
    await interaction.response.send_message(f"🔗 GitHub linked: `{username}`")


# ── Background Tasks ──

@tasks.loop(minutes=1)
async def expire_focus():
    """Auto-expire focus sessions that hit their timer."""
    # This is handled lazily in is_in_focus(), but we could clean up here.
    pass


# ── Entrypoint ──

if __name__ == "__main__":
    bot.run(DISCORD_TOKEN)
