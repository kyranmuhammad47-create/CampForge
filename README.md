# CampForge

**Build your gaming community in minutes.**

CampForge is a Python-based Discord server builder for gaming and development communities.

## Features
- Automated categories, text channels, voice lobbies and colored roles
- Role-based channel locks and private staff, developer and beta areas
- Rules acceptance button and Survivor role
- Welcome messages and join/leave logs
- Private support tickets and moderation slash commands
- Updates existing managed channels without deleting their messages

## Getting started

Use Python 3.10 or newer. Test on an empty server before using on an existing community.

1. Create a Discord server and an application at https://discord.com/developers/applications.
2. Enable Server Members Intent in the Bot settings.
3. Invite the bot with the bot and applications.commands scopes. For initial setup it needs permissions to manage channels, roles and server settings, send/read messages and manage messages. Place its role above the roles it manages. Administrator can simplify setup on a dedicated test server but is broad; remove it when no longer needed.
4. Enable Discord Developer Mode and copy your server ID.
5. Clone or download this repository and open a terminal in its folder.

### macOS / Linux

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
export SSL_CERT_FILE="$(python -m certifi)"
python -u discord-upgrade.py
```

### Windows (PowerShell)

```powershell
py -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -u discord-upgrade.py
```

Enter your server ID and private bot token when prompted. Never publish your token. Reset it immediately if exposed.

## Commands

| Command | Purpose |
| --- | --- |
| /ticket | Open a private support ticket |
| /close | Close and delete a ticket |
| /purge | Remove recent messages (moderators only) |

Keep the process running for welcome messages, verification and slash commands. Assign staff roles manually. Third-party bots require separate authorization.

## Important limitations

This is an early version, not a production security audit. The script replaces permission overwrites on managed categories and channels, so review existing access before running it. Existing members may need to verify again. Discord administrators bypass channel locks. The template uses survival-horror gaming terminology; customize the messages and role names for your community. Windows and Linux have not been independently tested.

If setup fails, inspect the terminal output, verify bot permissions and role hierarchy, and restart after correcting the issue. For SSL errors on macOS use the certifi command above; do not disable certificate verification.

## Contributing

Report bugs and suggest improvements through GitHub Issues. Do not include tokens or private server information in reports.

CampForge is an independent project and is not affiliated with Discord or Roblox.
