# Copilot Translator

Windows system-tray translation app powered by **Microsoft 365 Copilot Chat API** and authenticated via **MSAL**.

---

## Prerequisites

| Requirement | Notes |
|---|---|
| Windows 10 / 11 | System tray support |
| Python 3.11+ | [python.org](https://python.org) |
| M365 Copilot licence | Assigned to the signing-in user |
| Azure AD app registration | See below |

---

## Azure AD App Registration

1. Go to **Azure Portal → Azure Active Directory → App registrations → New registration**.
2. Name: `Copilot Translator` (or any name you like).
3. Supported account types: **Single tenant** (your org) or **Multitenant**.
4. Redirect URI: choose **Public client / native (mobile & desktop)**, value `http://localhost`.
5. After creation, note the **Application (client) ID** and **Directory (tenant) ID**.
6. Go to **API permissions → Add a permission → Microsoft Graph → Delegated**:
   - `CopilotChat.ReadWrite`
   - `User.Read`
7. If your tenant requires admin consent, have an admin grant it.

---

## Setup

```bash
# 1. Clone / download the repo
# 2. Install dependencies
pip install -r requirements.txt

# 3. Create your config
copy config.json.example config.json
# Edit config.json with your client_id and tenant_id

# 4. Run
python main.py
```

A tray icon (blue **T**) appears in the notification area.

---

## Usage

| Action | Effect |
|---|---|
| **Left-click** tray icon | Open translation window |
| Paste text in the left pane | Source text |
| Choose target language | Dropdown in the toolbar |
| **Translate** button or **Ctrl+Enter** | Send to Copilot, result appears on the right |
| **Copy result** | Copies the translation to clipboard |
| **Right-click → Quit** | Exit the app |

---

## Build standalone EXE

```bat
build.bat
```

The executable is created in `dist\CopilotTranslator.exe`. Copy `config.json` next to it before distributing.

---

## How It Works

```
User pastes text
       │
       ▼
 MSAL auth (interactive first time, silent after)
       │
       ▼
 POST /beta/copilot/chats          ← creates a Copilot chat session
 POST /beta/copilot/chats/{id}/messages  ← sends translation prompt
 GET  /beta/copilot/chats/{id}/messages  ← polls until AI responds
       │
       ▼
 Result displayed in the right pane
```

The token is cached in `%USERPROFILE%\.copilot-translator\token_cache.json` so login is required only once per session (or when the token expires).

---

## Troubleshooting

| Symptom | Fix |
|---|---|
| `Authentication failed` | Check `client_id` / `tenant_id` in `config.json` and confirm the app has the required Graph permissions. |
| `401 Unauthorized` from Graph | Ensure the user has an M365 Copilot licence and `CopilotChat.ReadWrite` permission is granted. |
| `TimeoutError` | Copilot didn't respond in 60 s. Check network/VPN and try again. |
| Tray icon not visible | Check the Windows notification area overflow (the ^ arrow in the taskbar). |
