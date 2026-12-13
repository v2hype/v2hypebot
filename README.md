<div align="center">

<img src="assets/logo.jpg" alt="V2hype Vpn Logo" width="720" />

# V2hype Vpn

**All-in-one Telegram VPN, VPS, Hosting, Domain & Digital Services Store Bot**

[![Python](https://img.shields.io/badge/Python-3.12%2B-00d4ff?style=for-the-badge&logo=python&logoColor=white)](https://www.python.org/)
[![Docker](https://img.shields.io/badge/Docker-Ready-6c5ce7?style=for-the-badge&logo=docker&logoColor=white)](https://www.docker.com/)
[![Hosting](https://img.shields.io/badge/cPanel%20%2F%20DirectAdmin-Supported-00b894?style=for-the-badge)](docs/CPANEL_HOST_INSTALL.md)
[![Rich UI](https://img.shields.io/badge/Telegram%20Rich%20UI-Bordered%20Tables-0984e3?style=for-the-badge)](README.md)

**[🇬🇧 English](README.md) | [🇮🇷 فارسی](README.fa.md)**

</div>

---

## Overview

**V2hype Vpn** is a modern, modular Telegram store and management bot engineered for VPN providers and digital service sellers. It runs seamlessly on **Linux VPS (Docker)** with PostgreSQL + Redis, or on **cPanel / DirectAdmin shared hosting** using Passenger WSGI, SQLite, and built-in DB-backed FSM/queue storage — with zero terminal required on shared hosts.

---

## Key Features

### Multi-Service Storefront
- **VPN Plans & Accounts:** Automated provisioning, custom plan builder, test accounts, renewals, QR code delivery, gift subscriptions, and multi-panel support (Marzban, PasarGuard, HMPanel, X-UI, NOVA).
- **VPS & Web Hosting:** Location-based VPS catalog, OS selection, hosting plans, renewal & server request workflows (rebuild, reboot, power, issues).
- **Domains:** Live WHOIS availability checks, multi-year pricing tables, nameserver management, and renewals.
- **Reseller Panels:** Automated or manual admin/reseller panel delivery with live usage checks and renewals.
- **Virtual Services:** Categorized digital products (Telegram Premium, AI subscriptions, virtual numbers) with stock management and custom buyer fields.

### Modern Telegram UX & Rich UI
- **Native Bordered & Striped Tables:** Built on Telegram Bot API `InputRichMessage` blocks (`is_bordered=True`, `is_striped=True`, RTL layout) across main menu, account, services, VPN, VPS, host, wallet, referral, virtual services, reseller, support, domain, and bot license screens — with one-tap toggle back to classic mode.
- **Button Loading Animation:** Optional animated loading emoji shown while processing menu taps and commands.
- **Channel Join Welcome (`Only visible to you`):** Sends native ephemeral Telegram welcome messages directly inside sponsor channels using the live channel header.
- **Dynamic Keyboard Modes:** Switchable inline / reply keyboard navigation and custom premium emoji styling.

### Payments, Force-Join & Support
- **Wallet & Gateways:** Balance top-ups via card-to-card receipt review, Zarinpal, NowPayments, and CubePay, plus referral commissions and discount codes.
- **Smart Force-Join Monitor:** Automatic 1-minute channel membership verification with two admin-selectable modes:
  1. Restrict bot usage only until re-joined.
  2. Restrict bot usage **and** automatically suspend active VPN accounts on the panel until re-joined.
- **Support & AI Assistant:** Department-based ticketing with priorities, threaded replies, and instant AI support chat.
- **Channel Post Composer:** Forward posts, videos, or photos directly from other channels and attach custom inline glass buttons.

### Operations, Backups & Dual-Mode Deployment
- **Linux VPS (Docker):** One-line installer with the `V2hypeVpn` management CLI (`status`, `restart`, `logs`, `update`, `backup`, `agent`).
- **Shared Hosting (cPanel / DirectAdmin):** Ready-to-upload package with `passenger_wsgi.py` / `app/wsgi.py`, visual setup wizard, automatic webhook sync (`chat_member` included), and cron job integration.
- **Smart Updater & Migration:** In-bot GitHub updater (public & private repos), encrypted backups, restore, and guided **Host ↔ Linux** migration.

---

## Quick Start

### Option 1 — Linux VPS (Docker)

One-line installer (Ubuntu 22.04 / 24.04 / 26.04):
```bash
bash <(curl -fsSL https://raw.githubusercontent.com/v2hype/v2hypebot/main/install.sh)
```

Or clone manually:
1. Clone this repository on your server:
   ```bash
   git clone https://github.com/v2hype/v2hypebot.git /opt/V2hypeVpn
   cd /opt/V2hypeVpn
   ```
2. Run the interactive installer:
   ```bash
   chmod +x install.sh
   sudo bash install.sh
   ```
3. Manage your bot with the built-in CLI:
   ```bash
   V2hypeVpn status
   V2hypeVpn logs
   V2hypeVpn restart
   V2hypeVpn update
   V2hypeVpn backup
   ```

### Option 2 — Shared Hosting (cPanel / DirectAdmin)

1. Upload the project files to your hosting directory (e.g. `~/V2hypeVpn`).
2. In **Setup Python App** (Python 3.10–3.12):
   - **Application startup file:** `app/wsgi.py`
   - **Application entry point:** `application`
3. Install dependencies from `requirements.txt` and restart the app.
4. Open your domain in the browser to complete the **Setup Wizard** and configure your bot token, admin ID, and webhook automatically.
5. Add a cron job calling your host's background tick endpoint every minute.

For detailed step-by-step instructions, see [docs/CPANEL_HOST_INSTALL.md](docs/CPANEL_HOST_INSTALL.md) and [docs/HOST_INSTALL.md](docs/HOST_INSTALL.md).

---

## Configuration

Create a `.env` file (or use the installer / web setup wizard). Never commit `.env`, database files, or private keys to Git.

| Variable | Description |
| :--- | :--- |
| `BOT_TOKEN` | Telegram Bot API token from `@BotFather` |
| `ADMIN_IDS` | Comma-separated numeric Telegram admin user IDs |
| `SECRET_KEY` | Fernet encryption key for sensitive DB secrets |
| `DB_BACKEND` | `postgres` (Docker/VPS) or `sqlite` (Shared Host) |
| `REDIS_MODE` | `redis` (Docker/VPS) or `db` (Shared Host) |
| `WEBHOOK_BASE_URL` | Public HTTPS domain for webhook mode (optional on VPS) |

---

## Project Structure

```text
V2hypeVpn/
├── app/
│   ├── core/          # Bot client, runtime, DB-backed Redis/FSM
│   ├── db/            # SQLAlchemy models & session helpers
│   ├── handlers/      # User, admin, channel & fallback routers
│   ├── jobs/          # Worker jobs (force-join, expiry, backups, updater)
│   ├── keyboards/     # Inline & reply keyboard builders
│   ├── middlewares/   # Force-join, throttling, button loading animation
│   ├── services/      # Panels, payments, domains, VPS, licenses, updater
│   ├── texts/         # Localized Persian UI texts
│   ├── ui/            # Rich UI native block/table engine & buttons
│   ├── web_host.py    # Webhook & license ASGI host
│   └── wsgi.py        # Passenger WSGI bridge for shared hosting
├── assets/
│   └── logo.jpg       # V2hype Vpn brand banner
├── docs/              # Hosting, migration & release documentation
├── migrations/        # Alembic database migrations
├── scripts/
│   └── V2hypeVpn      # Linux management CLI
├── tests/             # Comprehensive pytest suite
├── web/               # Companion web storefront
├── docker-compose.yml
├── install.sh
├── passenger_wsgi.py
└── requirements.txt
```

---

## Running Tests

```bash
pytest -p no:cacheprovider --tb=short -q
```

---

## Security Notice

- Never commit `.env`, `control/`, `backups/`, `*.db`, `*.key`, or `*.pem` files.
- Rotate any tokens or secrets immediately if accidentally exposed.

<div align="center">

Made for **V2hype Vpn**

</div>
