"""
SMP Finder Bot
Developed by @_bachira1
"""

import discord
from discord.ext import commands
from discord import app_commands
import json
import os
import re
from datetime import datetime


BOT_TOKEN = "BOT_TOKEN"   # Replace with your bot token
DEVELOPER  = "@_bachira1"
DATA_FILE  = "data.json"

# ─── Data helpers ─────────────────────────────────────────────────────────────
def load_data() -> dict:
    if os.path.exists(DATA_FILE):
        with open(DATA_FILE, "r") as f:
            return json.load(f)
    return {"smps": [], "partners": []}


def save_data(data: dict) -> None:
    with open(DATA_FILE, "w") as f:
        json.dump(data, f, indent=2)


# ─── Bot setup ────────────────────────────────────────────────────────────────
intents = discord.Intents.default()
intents.message_content = True

bot = commands.Bot(command_prefix="!", intents=intents)


# ══════════════════════════════════════════════════════════════════════════════
#  EVENTS
# ══════════════════════════════════════════════════════════════════════════════

@bot.event
async def on_ready():
    await bot.tree.sync()
    await bot.change_presence(
        activity=discord.Activity(
            type=discord.ActivityType.watching,
            name="for SMPs 🌍 | /help"
        )
    )
    print(f"✅  Logged in as {bot.user}  |  Developed by {DEVELOPER}")


# ══════════════════════════════════════════════════════════════════════════════
#  HELPER: Build SMP embed
# ══════════════════════════════════════════════════════════════════════════════

def smp_embed(smp: dict, title_prefix: str = "") -> discord.Embed:
    colour = discord.Colour.from_str(smp.get("color", "#5865F2"))
    embed = discord.Embed(
        title=f"{title_prefix}{smp['name']}",
        description=smp.get("description", "No description provided."),
        colour=colour,
        timestamp=datetime.utcnow(),
    )
    embed.add_field(name="🌐 IP",      value=f"`{smp.get('ip', 'N/A')}`",           inline=True)
    embed.add_field(name="📦 Version", value=smp.get("version", "N/A"),              inline=True)
    embed.add_field(name="🎮 Type",    value=smp.get("type", "SMP"),                 inline=True)
    embed.add_field(name="🌍 Region",  value=smp.get("region", "N/A"),               inline=True)
    embed.add_field(name="👥 Max Players", value=str(smp.get("max_players", "N/A")), inline=True)
    embed.add_field(name="🔗 Discord", value=smp.get("discord", "N/A"),              inline=True)

    tags = smp.get("tags", [])
    if tags:
        embed.add_field(name="🏷️ Tags", value=" • ".join(tags), inline=False)

    if smp.get("website"):
        embed.add_field(name="🔗 Website", value=smp["website"], inline=False)

    embed.set_footer(text=f"SMP Finder • Developed by {DEVELOPER}")
    if smp.get("banner"):
        embed.set_image(url=smp["banner"])
    return embed


# ══════════════════════════════════════════════════════════════════════════════
#  SLASH COMMANDS — SMP FINDER
# ══════════════════════════════════════════════════════════════════════════════

@bot.tree.command(name="help", description="Show all SMP Finder commands")
async def help_cmd(interaction: discord.Interaction):
    embed = discord.Embed(
        title="🌍 SMP Finder — Help",
        description=f"Find the perfect SMP for you!\n**Developed by** {DEVELOPER}",
        colour=discord.Colour.blurple(),
    )
    embed.add_field(
        name="🔍 Finder",
        value=(
            "`/find` — Find an SMP by description/keywords\n"
            "`/list` — List all registered SMPs\n"
            "`/info <name>` — Get info on a specific SMP\n"
            "`/search <keyword>` — Search SMPs by tag or type"
        ),
        inline=False,
    )
    embed.add_field(
        name="🤝 Partners",
        value=(
            "`/partners` — View all partnered SMPs\n"
            "`/partner add` — *(Admin)* Add a partnered SMP\n"
            "`/partner remove` — *(Admin)* Remove a partnered SMP"
        ),
        inline=False,
    )
    embed.add_field(
        name="🛠️ Admin",
        value=(
            "`/smp add` — *(Admin)* Register a new SMP\n"
            "`/smp remove` — *(Admin)* Remove an SMP\n"
            "`/smp edit` — *(Admin)* Edit an existing SMP"
        ),
        inline=False,
    )
    embed.set_footer(text=f"SMP Finder • Developed by {DEVELOPER}")
    await interaction.response.send_message(embed=embed)


# ─── /find ─────────────────────────────────────────────────────────────────

@bot.tree.command(name="find", description="Find an SMP based on your description or keywords")
@app_commands.describe(description="Describe what kind of SMP you're looking for")
async def find_smp(interaction: discord.Interaction, description: str):
    await interaction.response.defer()
    data  = load_data()
    smps  = data.get("smps", [])
    query = description.lower()

    scores: list[tuple[int, dict]] = []
    for smp in smps:
        score = 0
        searchable = " ".join([
            smp.get("name", ""),
            smp.get("description", ""),
            smp.get("type", ""),
            smp.get("region", ""),
            smp.get("version", ""),
            " ".join(smp.get("tags", [])),
        ]).lower()

        for word in re.split(r"\W+", query):
            if word and word in searchable:
                score += (3 if word in smp.get("name", "").lower() else 1)

        if score > 0:
            scores.append((score, smp))

    scores.sort(key=lambda x: x[0], reverse=True)
    top = scores[:3]

    if not top:
        await interaction.followup.send(
            embed=discord.Embed(
                title="😔 No SMPs Found",
                description="No SMPs matched your description. Try different keywords!\nAdmins can add SMPs with `/smp add`.",
                colour=discord.Colour.red(),
            )
        )
        return

    embed = discord.Embed(
        title=f"🔍 SMP Finder Results",
        description=f"Showing top **{len(top)}** result(s) for: *{description}*",
        colour=discord.Colour.blurple(),
        timestamp=datetime.utcnow(),
    )
    for score, smp in top:
        tags = " • ".join(smp.get("tags", [])) or "None"
        embed.add_field(
            name=f"🌍 {smp['name']}",
            value=(
                f"{smp.get('description', 'No description')[:100]}…\n"
                f"**IP:** `{smp.get('ip','N/A')}` | **Version:** {smp.get('version','N/A')} | **Region:** {smp.get('region','N/A')}\n"
                f"**Tags:** {tags}\n"
                f"Use `/info {smp['name']}` for full details"
            ),
            inline=False,
        )
    embed.set_footer(text=f"SMP Finder • Developed by {DEVELOPER}")
    await interaction.followup.send(embed=embed)


# ─── /list ────────────────────────────────────────────────────────────────

@bot.tree.command(name="list", description="List all registered SMPs")
async def list_smps(interaction: discord.Interaction):
    data = load_data()
    smps = data.get("smps", [])
    if not smps:
        await interaction.response.send_message(
            embed=discord.Embed(title="📋 SMP List", description="No SMPs registered yet. Admins can add them with `/smp add`.", colour=discord.Colour.orange())
        )
        return

    embed = discord.Embed(
        title="📋 All Registered SMPs",
        description=f"**{len(smps)}** SMP(s) found",
        colour=discord.Colour.blurple(),
        timestamp=datetime.utcnow(),
    )
    for smp in smps:
        partner_badge = "🤝 " if smp.get("partner") else ""
        embed.add_field(
            name=f"{partner_badge}{smp['name']}",
            value=f"{smp.get('description','')[:80]}…\n**IP:** `{smp.get('ip','N/A')}` | **Type:** {smp.get('type','SMP')}",
            inline=False,
        )
    embed.set_footer(text=f"SMP Finder • Developed by {DEVELOPER}")
    await interaction.response.send_message(embed=embed)


# ─── /info ────────────────────────────────────────────────────────────────

@bot.tree.command(name="info", description="Get detailed info about a specific SMP")
@app_commands.describe(name="Name of the SMP")
async def info_smp(interaction: discord.Interaction, name: str):
    data = load_data()
    smp  = next((s for s in data["smps"] if s["name"].lower() == name.lower()), None)
    if not smp:
        await interaction.response.send_message(
            embed=discord.Embed(title="❌ Not Found", description=f"No SMP named **{name}** found.", colour=discord.Colour.red()),
            ephemeral=True,
        )
        return
    prefix = "🤝 " if smp.get("partner") else ""
    await interaction.response.send_message(embed=smp_embed(smp, prefix))


# ─── /search ──────────────────────────────────────────────────────────────

@bot.tree.command(name="search", description="Search SMPs by tag, type, or region")
@app_commands.describe(keyword="Tag, type, or region to search for")
async def search_smp(interaction: discord.Interaction, keyword: str):
    data    = load_data()
    keyword = keyword.lower()
    results = [
        s for s in data["smps"]
        if keyword in s.get("type", "").lower()
        or keyword in s.get("region", "").lower()
        or any(keyword in t.lower() for t in s.get("tags", []))
        or keyword in s.get("version", "").lower()
    ]

    if not results:
        await interaction.response.send_message(
            embed=discord.Embed(title="🔍 No Results", description=f"No SMPs found for `{keyword}`.", colour=discord.Colour.orange()),
            ephemeral=True,
        )
        return

    embed = discord.Embed(
        title=f"🔍 Search: {keyword}",
        description=f"**{len(results)}** result(s) found",
        colour=discord.Colour.green(),
        timestamp=datetime.utcnow(),
    )
    for smp in results[:10]:
        embed.add_field(
            name=f"🌍 {smp['name']}",
            value=f"**IP:** `{smp.get('ip','N/A')}` | **Type:** {smp.get('type','SMP')} | **Region:** {smp.get('region','N/A')}",
            inline=False,
        )
    embed.set_footer(text=f"SMP Finder • Developed by {DEVELOPER}")
    await interaction.response.send_message(embed=embed)


# ══════════════════════════════════════════════════════════════════════════════
#  SLASH COMMANDS — PARTNERS
# ══════════════════════════════════════════════════════════════════════════════

@bot.tree.command(name="partners", description="View all partnered SMPs")
async def view_partners(interaction: discord.Interaction):
    data     = load_data()
    partners = [s for s in data.get("smps", []) if s.get("partner")]

    if not partners:
        await interaction.response.send_message(
            embed=discord.Embed(title="🤝 Partnered SMPs", description="No partnered SMPs yet.", colour=discord.Colour.gold()),
        )
        return

    embed = discord.Embed(
        title="🤝 Partnered SMPs",
        description=f"We're proud to partner with **{len(partners)}** SMP(s)!",
        colour=discord.Colour.gold(),
        timestamp=datetime.utcnow(),
    )
    for smp in partners:
        embed.add_field(
            name=f"⭐ {smp['name']}",
            value=(
                f"{smp.get('description','')[:100]}\n"
                f"**IP:** `{smp.get('ip','N/A')}` | **Discord:** {smp.get('discord','N/A')}"
            ),
            inline=False,
        )
    embed.set_footer(text=f"SMP Finder • Developed by {DEVELOPER}")
    await interaction.response.send_message(embed=embed)


# ─── Partner group ────────────────────────────────────────────────────────

partner_group = app_commands.Group(name="partner", description="Manage partnered SMPs (Admin only)")


@partner_group.command(name="add", description="Mark an existing SMP as a partner (Admin only)")
@app_commands.describe(name="Name of the SMP to mark as partner")
@app_commands.checks.has_permissions(administrator=True)
async def partner_add(interaction: discord.Interaction, name: str):
    data = load_data()
    smp  = next((s for s in data["smps"] if s["name"].lower() == name.lower()), None)
    if not smp:
        await interaction.response.send_message(f"❌ SMP **{name}** not found. Add it first with `/smp add`.", ephemeral=True)
        return
    if smp.get("partner"):
        await interaction.response.send_message(f"⚠️ **{smp['name']}** is already a partner.", ephemeral=True)
        return
    smp["partner"] = True
    save_data(data)
    await interaction.response.send_message(
        embed=discord.Embed(title="✅ Partner Added", description=f"**{smp['name']}** is now a partnered SMP! 🤝", colour=discord.Colour.gold())
    )


@partner_group.command(name="remove", description="Remove partner status from an SMP (Admin only)")
@app_commands.describe(name="Name of the SMP to un-partner")
@app_commands.checks.has_permissions(administrator=True)
async def partner_remove(interaction: discord.Interaction, name: str):
    data = load_data()
    smp  = next((s for s in data["smps"] if s["name"].lower() == name.lower()), None)
    if not smp or not smp.get("partner"):
        await interaction.response.send_message(f"❌ **{name}** is not a current partner.", ephemeral=True)
        return
    smp["partner"] = False
    save_data(data)
    await interaction.response.send_message(
        embed=discord.Embed(title="✅ Partner Removed", description=f"**{smp['name']}** is no longer a partner.", colour=discord.Colour.red())
    )


bot.tree.add_command(partner_group)


# ══════════════════════════════════════════════════════════════════════════════
#  SLASH COMMANDS — ADMIN / SMP MANAGEMENT (Modal-based)
# ══════════════════════════════════════════════════════════════════════════════

class AddSMPModal(discord.ui.Modal, title="➕ Add New SMP"):
    smp_name    = discord.ui.TextInput(label="SMP Name",        placeholder="e.g. LifeSteal SMP",   max_length=60)
    smp_ip      = discord.ui.TextInput(label="Server IP",       placeholder="e.g. play.example.net", max_length=100)
    smp_version = discord.ui.TextInput(label="Version",         placeholder="e.g. 1.20.4",            max_length=20)
    smp_region  = discord.ui.TextInput(label="Region",          placeholder="e.g. NA / EU / ASIA",    max_length=30)
    smp_desc    = discord.ui.TextInput(label="Description",     placeholder="Short description of the SMP…", style=discord.TextStyle.paragraph, max_length=300)

    async def on_submit(self, interaction: discord.Interaction):
        data = load_data()
        if any(s["name"].lower() == self.smp_name.value.lower() for s in data["smps"]):
            await interaction.response.send_message(f"❌ An SMP named **{self.smp_name.value}** already exists.", ephemeral=True)
            return

        new_smp = {
            "name":        self.smp_name.value,
            "ip":          self.smp_ip.value,
            "version":     self.smp_version.value,
            "region":      self.smp_region.value,
            "description": self.smp_desc.value,
            "type":        "SMP",
            "tags":        [],
            "discord":     "N/A",
            "website":     "",
            "banner":      "",
            "color":       "#5865F2",
            "partner":     False,
            "added_by":    str(interaction.user),
            "added_at":    datetime.utcnow().isoformat(),
        }
        data["smps"].append(new_smp)
        save_data(data)

        embed = discord.Embed(
            title="✅ SMP Added Successfully!",
            description=f"**{new_smp['name']}** has been registered.",
            colour=discord.Colour.green(),
        )
        embed.add_field(name="IP",      value=f"`{new_smp['ip']}`",  inline=True)
        embed.add_field(name="Version", value=new_smp["version"],     inline=True)
        embed.add_field(name="Region",  value=new_smp["region"],      inline=True)
        embed.set_footer(text=f"Added by {interaction.user} • SMP Finder by {DEVELOPER}")
        await interaction.response.send_message(embed=embed)


class EditSMPModal(discord.ui.Modal, title="✏️ Edit SMP"):
    new_ip      = discord.ui.TextInput(label="New IP (leave blank to keep)",          required=False, max_length=100)
    new_version = discord.ui.TextInput(label="New Version (leave blank to keep)",     required=False, max_length=20)
    new_region  = discord.ui.TextInput(label="New Region (leave blank to keep)",      required=False, max_length=30)
    new_desc    = discord.ui.TextInput(label="New Description (leave blank to keep)", required=False, style=discord.TextStyle.paragraph, max_length=300)
    new_tags    = discord.ui.TextInput(label="Tags (comma-separated, blank to keep)", required=False, max_length=200)

    def __init__(self, smp: dict):
        super().__init__()
        self.smp = smp

    async def on_submit(self, interaction: discord.Interaction):
        data = load_data()
        target = next((s for s in data["smps"] if s["name"].lower() == self.smp["name"].lower()), None)
        if not target:
            await interaction.response.send_message("❌ SMP not found.", ephemeral=True)
            return

        if self.new_ip.value:      target["ip"]          = self.new_ip.value
        if self.new_version.value: target["version"]     = self.new_version.value
        if self.new_region.value:  target["region"]      = self.new_region.value
        if self.new_desc.value:    target["description"] = self.new_desc.value
        if self.new_tags.value:    target["tags"]        = [t.strip() for t in self.new_tags.value.split(",")]

        save_data(data)
        await interaction.response.send_message(
            embed=discord.Embed(title="✅ SMP Updated", description=f"**{target['name']}** has been updated.", colour=discord.Colour.green()),
        )


smp_group = app_commands.Group(name="smp", description="Manage SMPs (Admin only)")


@smp_group.command(name="add", description="Register a new SMP (Admin only)")
@app_commands.checks.has_permissions(administrator=True)
async def smp_add(interaction: discord.Interaction):
    await interaction.response.send_modal(AddSMPModal())


@smp_group.command(name="remove", description="Remove a registered SMP (Admin only)")
@app_commands.describe(name="Name of the SMP to remove")
@app_commands.checks.has_permissions(administrator=True)
async def smp_remove(interaction: discord.Interaction, name: str):
    data = load_data()
    before = len(data["smps"])
    data["smps"] = [s for s in data["smps"] if s["name"].lower() != name.lower()]
    if len(data["smps"]) == before:
        await interaction.response.send_message(f"❌ No SMP named **{name}** found.", ephemeral=True)
        return
    save_data(data)
    await interaction.response.send_message(
        embed=discord.Embed(title="🗑️ SMP Removed", description=f"**{name}** has been removed.", colour=discord.Colour.red())
    )


@smp_group.command(name="edit", description="Edit an existing SMP (Admin only)")
@app_commands.describe(name="Name of the SMP to edit")
@app_commands.checks.has_permissions(administrator=True)
async def smp_edit(interaction: discord.Interaction, name: str):
    data = load_data()
    smp  = next((s for s in data["smps"] if s["name"].lower() == name.lower()), None)
    if not smp:
        await interaction.response.send_message(f"❌ No SMP named **{name}** found.", ephemeral=True)
        return
    await interaction.response.send_modal(EditSMPModal(smp))


bot.tree.add_command(smp_group)


# ── Error handler ─────────────────────────────────────────────────────────────

@bot.tree.error
async def on_app_command_error(interaction: discord.Interaction, error: app_commands.AppCommandError):
    if isinstance(error, app_commands.MissingPermissions):
        await interaction.response.send_message("🚫 You need **Administrator** permission to use this command.", ephemeral=True)
    else:
        await interaction.response.send_message(f"⚠️ An error occurred: `{error}`", ephemeral=True)


# ══════════════════════════════════════════════════════════════════════════════
#  RUN
# ══════════════════════════════════════════════════════════════════════════════

if __name__ == "__main__":
    bot.run(BOT_TOKEN)
