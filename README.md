# BGMI ScoreBot

A Discord AI agent bot that reads BGMI match result screenshots and automatically updates team points on a Google Spreadsheet.

Upload 3-4 screenshots of a match, and the bot extracts the data, matches it to team rosters, calculates points, and updates the leaderboard. When it is unsure about a value, it tries to fix it by itself, and if that fails, it asks an admin to verify.

![status](https://img.shields.io/badge/status-in%20development-yellow)
![python](https://img.shields.io/badge/python-3.11%2B-blue)
![license](https://img.shields.io/badge/license-MIT-green)

---

## Table of Contents

- [Features](#features)
- [How It Works](#how-it-works)
- [Tech Stack](#tech-stack)
- [Project Structure](#project-structure)
- [Getting Started](#getting-started)
- [Configuration](#configuration)
- [Usage](#usage)
- [Shared JSON Format](#shared-json-format)
- [Testing](#testing)
- [Roadmap](#roadmap)
- [Contributing](#contributing)
- [License](#license)

---

## Features

- **Vision extraction:** reads team names, player names, kills, and placement from screenshots.
- **Multi-screenshot merge:** combines 3-4 screenshots of one match into a single result without duplicates.
- **Roster matching:** fuzzy-matches messy names to official team rosters.
- **Deterministic points:** validation and points calculation use plain code (no LLM), so results are repeatable.
- **Autonomous recovery agent:** crops, re-reads, and compares uncertain values before giving up.
- **Human verification:** admins approve, edit, or reject flagged results inside Discord.
- **Google Sheets output:** per-match points and a live leaderboard, with duplicate protection.
- **LangGraph pipeline:** every step is a graph node with conditional routing.

---

## How It Works

```
Discord upload (3-4 screenshots)
        |
        v
  [Extract] --> [Merge] --> [Roster Match] --> [Validate + Points]
                                                     |
                          valid -------------------> [Save to Google Sheets]
                                                     |
                          invalid / low confidence   |
                                  v                  |
                         [Recovery Agent] ---fixed---+
                                  |
                              not fixed
                                  v
                       [Human Verification in Discord]
                                  |
                              approved
                                  v
                       [Save to Google Sheets]
```

---

## Tech Stack

| Area | Tool |
|---|---|
| Bot framework | `discord.py` |
| Vision model | Vision-capable LLM (configurable) |
| Agent orchestration | LangGraph |
| Data models | Pydantic |
| Name matching | RapidFuzz |
| Spreadsheet | Google Sheets API (`gspread`) |
| Testing and linting | `pytest`, `ruff` |

---

## Project Structure

```
bgmi-scorebot/
├── bot/                  # Discord commands, embeds, buttons
├── vision/               # Extraction and screenshot merging
├── logic/                # Roster matching, validation, points
├── agent/                # Recovery tools and recovery agent
├── graph/                # LangGraph state, nodes, routing
├── integrations/         # Google Sheets and leaderboard
├── config/
│   └── points.json       # Placement and kill points
├── data/
│   ├── rosters.json
│   └── dummy_errors.json
├── dataset/              # Screenshots with ground-truth answers
├── tests/
├── docs/
├── .env.example
├── requirements.txt
├── CONTRIBUTING.md
└── README.md
```

---

## Getting Started

### Prerequisites

- Python 3.11 or newer
- A Discord bot token ([Discord Developer Portal](https://discord.com/developers/applications))
- A Google Cloud service account with the Sheets API enabled
- An API key for the vision model you choose

### Installation

```bash
git clone https://github.com/YOUR-USERNAME/bgmi-scorebot.git
cd bgmi-scorebot
python -m venv .venv
```

Activate the virtual environment:

```bash
# Windows (PowerShell)
.venv\Scripts\Activate.ps1

# macOS / Linux
source .venv/bin/activate
```

Install dependencies:

```bash
pip install -r requirements.txt
```

### Google Sheets Setup

1. Create a service account in Google Cloud and download its JSON key.
2. Save the key as `credentials/service_account.json` (this folder is git-ignored).
3. Create a Google Sheet and **share it with the service account email** (Editor access).
4. Copy the sheet ID from the sheet URL into `.env`.

---

## Configuration

Copy `.env.example` to `.env` and fill in the values:

```env
DISCORD_TOKEN=your_discord_bot_token
ADMIN_ROLE_ID=your_admin_role_id
VISION_API_KEY=your_vision_model_key
GOOGLE_SHEET_ID=your_sheet_id
GOOGLE_CREDENTIALS_PATH=credentials/service_account.json
MAX_RECOVERY_RETRIES=3
MATCH_THRESHOLD=85
```

**Never commit `.env` or the credentials file.**

Edit the points system in `config/points.json` (no code changes needed):

```json
{
  "placement_points": { "1": 15, "2": 12, "3": 10, "4": 8, "5": 6 },
  "kill_points": 1
}
```

---

## Usage

Start the bot:

```bash
python -m bot.main
```

In Discord:

1. Upload 3-4 screenshots of one match in the results channel.
2. Run the command: `/submit_match`
3. The bot extracts, validates, and calculates points.
4. If everything is valid, the sheet updates automatically.
5. If something is uncertain, admins see a verification message with **Approve**, **Edit**, and **Reject** buttons.

---

## Shared JSON Format

All modules read and write the same match structure (see `docs/schema.md` for the full schema):

```json
{
  "schema_version": "1.0",
  "match_id": "2026-12-16-m1",
  "teams": [
    {
      "name": "Team Alpha",
      "rank": 1,
      "players": [
        { "name": "PlayerOne", "kills": 5, "confidence": 0.97 },
        { "name": "PlayerTwo", "kills": 3, "confidence": 0.92 }
      ],
      "points": 23
    }
  ],
  "conflicts": [],
  "needs_human_review": false
}
```

---

## Testing

```bash
pytest
ruff check .
```

The `dataset/` folder holds real screenshots with verified answers, used to measure extraction accuracy:

```bash
python -m vision.evaluate
```

---

## Roadmap

- [ ] **Phase 1, Vision:** extraction, multi-screenshot merge, unseen-match testing
- [ ] **Phase 2, Logic:** rosters, roster matching, validation and points, edge-case tests
- [ ] **Phase 3, Agent:** dataset, recovery tools, autonomous recovery agent
- [ ] **Phase 4, Integration:** shared JSON, Google Sheets and leaderboard, human verification, LangGraph routing

Progress is tracked on the project board and in [Issues](../../issues).

---

## Contributing

Contributions are welcome. Please read [CONTRIBUTING.md](CONTRIBUTING.md) before opening a pull request.

---

## License

This project is licensed under the MIT License. See the `LICENSE` file for details.
