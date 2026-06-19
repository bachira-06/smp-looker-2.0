# 🌍 SMP Finder Bot
**Developed by @_bachira1**  
A Discord bot to find, list, and manage Minecraft SMPs — with a built-in partnered SMP system.

---

## ⚙️ Setup

### 1. Install dependencies
```bash
pip install -r requirements.txt
```

### 2. Add your Bot Token
Open `bot.py` and replace the token on line 11:
```python
BOT_TOKEN = "YOUR_BOT_TOKEN_HERE"
```

> Get a token at https://discord.com/developers/applications  
> Enable **Message Content Intent** under Bot → Privileged Gateway Intents

### 3. Invite your bot
Use this OAuth2 URL (replace `YOUR_CLIENT_ID`):
```
https://discord.com/api/oauth2/authorize?client_id=YOUR_CLIENT_ID&permissions=2147483648&scope=bot+applications.commands
```
Required permission: **Send Messages** + **Use Slash Commands**

### 4. Run the bot
```bash
python bot.py
```

---

## 📋 Commands

### 🔍 Finder (Everyone)
| Command | Description |
|---|---|
| `/find <description>` | Find an SMP using natural language |
| `/list` | List all registered SMPs |
| `/info <name>` | Full details on a specific SMP |
| `/search <keyword>` | Search by tag, type, region, or version |
| `/partners` | View all partnered SMPs |
| `/help` | Show all commands |

### 🛠️ Admin Only
| Command | Description |
|---|---|
| `/smp add` | Register a new SMP (opens a form) |
| `/smp remove <name>` | Remove an SMP |
| `/smp edit <name>` | Edit an SMP (opens a form) |
| `/partner add <name>` | Give partner status to an SMP |
| `/partner remove <name>` | Remove partner status |

---

## 📂 Data Storage
All SMP data is stored in `data.json` automatically. No database needed.

### SMP Fields
```json
{
  "name":        "SMP Name",
  "ip":          "play.example.net",
  "version":     "1.20.4",
  "region":      "NA / EU / ASIA",
  "description": "Short description",
  "type":        "SMP / Anarchy / Hardcore SMP / Vanilla SMP",
  "tags":        ["pvp", "survival", "whitelist"],
  "discord":     "discord.gg/example",
  "website":     "https://example.net",
  "banner":      "https://image-url.png",
  "color":       "#5865F2",
  "partner":     false
}
```

---

## 📝 Notes
- Only users with **Administrator** permission can use admin commands.
- Partnered SMPs show a 🤝 badge in listings and appear in `/partners`.
- `/find` uses keyword scoring — the more matching words, the higher the rank.
- `data.json` is created automatically if it doesn't exist.

---

*Made with ❤️ by @_bachira1*
