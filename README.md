# Telegram AI Color Prediction Ecosystem

Complete step-by-step setup and operations guide for a multi-channel Telegram prediction automation system.

---

## 1) What this project does

This project provides:

- FastAPI backend (`/api/v1/*`)
- Admin dashboard (`/admin`)
- Multi-channel Telegram automation worker
- Independent channel session scheduler loops
- Channel-specific templates, links, sticker packs, confidence/probability settings
- PostgreSQL schema + Alembic migration
- Docker + Nginx + systemd deployment options

---

## 2) Prerequisites

Before starting, make sure you have:

- Python `3.12+`
- PostgreSQL `14+` (or Docker Postgres)
- Redis `7+` (optional but recommended for scaling)
- Telegram bot token(s) from [@BotFather](https://t.me/BotFather)
- Admin rights for Telegram channels where bot will post

---

## 3) Ready-to-use IDs and passwords

Use these exact defaults if you want quick setup with same credentials:

- Admin username: `admin`
- Admin password: `ChangeStrongPass123!`
- Database name: `prediction_bot`
- Database user: `postgres`
- Database password: `postgres`
- API base URL (local): `http://localhost:8000`
- API prefix: `/api/v1`
- Default timezone: `Asia/Kolkata`

Predefined sample IDs you can reuse in API examples:

- Bot ID: `1`
- Channel A ID: `1`
- Channel B ID: `2`

Recommended `.env` values for same credentials:

```env
APP_NAME=Yaarwin AI Ecosystem
ENVIRONMENT=production
API_PREFIX=/api/v1
SECRET_KEY=change_me_super_secret_key
ACCESS_TOKEN_EXPIRE_MINUTES=1440
DATABASE_URL=postgresql+psycopg://postgres:postgres@localhost:5432/prediction_bot
REDIS_URL=redis://localhost:6379/0
USE_REDIS=false
DEFAULT_TIMEZONE=Asia/Kolkata
ADMIN_DEFAULT_USERNAME=admin
ADMIN_DEFAULT_PASSWORD=ChangeStrongPass123!
LOG_LEVEL=INFO
RATE_LIMIT=120/minute
```

---

## 4) Project structure

```text
app/
  api/routes/              # API endpoints
  bot/                     # telegram runtime + channel task manager worker
  scheduler/               # async channel session scheduler
  prediction_engine/       # weighted-random + confidence logic
  engagement_engine/       # engagement message simulation
  media_engine/            # sticker/media rotation logic
  database/                # db session and engine
  models/                  # SQLAlchemy models
  schemas/                 # request/response schemas
  services/                # orchestration helpers
  admin_panel/templates/   # admin web UI templates
  core/                    # config/security/logging
deploy/
  nginx.conf
  prediction-api.service
  prediction-worker.service
alembic/
scripts/start.sh
```

---

## 5) Environment setup (step-by-step)

### Step 1: Create environment file

```bash
cp .env.example .env
```

### Step 2: Edit `.env`

Minimum required keys:

- `SECRET_KEY` (strong random string)
- `DATABASE_URL`
- `ADMIN_DEFAULT_USERNAME`
- `ADMIN_DEFAULT_PASSWORD`
- `DEFAULT_TIMEZONE`

Example:

```env
SECRET_KEY=change_to_long_random_key
DATABASE_URL=postgresql+psycopg://postgres:postgres@localhost:5432/prediction_bot
ADMIN_DEFAULT_USERNAME=admin
ADMIN_DEFAULT_PASSWORD=StrongPassword123!
DEFAULT_TIMEZONE=Asia/Kolkata
```

---

## 6) Local run (without Docker)

### Step 1: Create venv

```bash
python3 -m venv .venv
source .venv/bin/activate
```

### Step 2: Install dependencies

```bash
pip install -r requirements.txt
```

### Step 3: Run migration

```bash
alembic upgrade head
```

### Step 4: Start API

```bash
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```

### Step 5: Start worker (new terminal)

```bash
source .venv/bin/activate
python -m app.bot.worker
```

### Step 6: Verify

- API docs: `http://localhost:8000/docs`
- Health check: `http://localhost:8000/health`
- Admin panel: `http://localhost:8000/admin`

---

## 7) Docker run (recommended quick start)

### Step 1: Prepare env

```bash
cp .env.example .env
```

### Step 2: Build + start stack

```bash
docker compose up --build -d
```

### Step 3: Check containers

```bash
docker compose ps
```

### Step 4: Open

- `http://localhost:8000/docs`
- `http://localhost:8000/admin`

---

## 8) First-time channel onboarding (important)

Follow these steps for each channel.

### Step 1: Create bot record

Insert a row in `bots` table with:

- `name`
- `token`
- `is_active=true`

Use this sample for direct use:

- `id`: `1`
- `name`: `PrimaryBot`
- `token`: `YOUR_BOTFATHER_TOKEN`
- `is_active`: `true`

### Step 2: Add channel

`POST /api/v1/channels`

```json
{
  "bot_id": 1,
  "title": "Channel A",
  "telegram_chat_id": "-1001234567890",
  "timezone": "Asia/Kolkata"
}
```

For second channel:

```json
{
  "bot_id": 1,
  "title": "Channel B",
  "telegram_chat_id": "-1001234567891",
  "timezone": "Asia/Kolkata"
}
```

### Step 3: Add channel sessions

`POST /api/v1/channels/sessions`

```json
{
  "channel_id": 1,
  "start_time": "10:00",
  "end_time": "10:15",
  "session_duration_minutes": 15
}
```

Repeat for all desired session windows (example 5/day).

Channel B sample:

```json
{
  "channel_id": 2,
  "start_time": "13:00",
  "end_time": "13:15",
  "session_duration_minutes": 15
}
```

### Step 4: Add affiliate links

`POST /api/v1/channels/{channel_id}/affiliate-links?register_link=...&vip_link=...`

### Step 5: Add channel settings (prediction/confidence behavior)

`POST /api/v1/channels/settings`

Use keys like:

- `red_weight`, `green_weight`, `violet_weight`
- `min_interval_seconds`, `max_interval_seconds`
- `min_confidence`, `max_confidence`
- `rare_high_chance`
- `win_rate`
- `engagement_chance`

### Step 6: Add templates

`POST /api/v1/channels/{channel_id}/templates?name=...&body_html=...`

Supported placeholders:

- `{period}`
- `{prediction}`
- `{bet}`
- `{confidence}`
- `{next_signal}`

### Step 7: Add channel sticker pack

`POST /api/v1/channels/{channel_id}/stickers`

Query/body fields:

- `category` (`PRE_SIGNAL`, `WIN`, `LOSS`, `SESSION`, etc.)
- `media_type` (`sticker`, `gif`, `image`)
- `file_id_or_path`

### Step 8: Enable/disable channel any time

`PATCH /api/v1/channels/{channel_id}` with:

```json
{ "is_active": false }
```

The worker task manager stops that channel loop automatically.

---

## 9) Multi-channel scheduler behavior

How it works:

1. Worker polls active channels every 15 seconds.
2. For each active channel, creates an independent async scheduler task.
3. Each scheduler tracks that channel timezone + session windows only.
4. At window start:
   - sends session start message
   - runs prediction loop using channel-specific interval/settings
5. During session:
   - sends prediction + inline buttons
   - applies channel template/sticker/engagement logic
   - writes channel-specific analytics
6. At window end:
   - sends session close message
   - exits loop until next window

This design supports 2 channels now and scales cleanly to 10+ channels with proper VPS sizing.

---

## 10) Independent per-channel configuration matrix

Each channel can have separate:

- Bot assignment (`bot_id`)
- Session timings (`channel_sessions`)
- Timezone (`channels.timezone`)
- Prediction intervals (`channel_settings`)
- Probability weights (`channel_settings`)
- Confidence behavior (`channel_settings`)
- Engagement frequency (`channel_settings`)
- Register/VIP links (`channel_affiliate_links`)
- Message templates (`channel_templates`)
- Sticker packs (`channel_stickers`)
- Analytics rows (`channel_analytics`)

---

## 11) API endpoints (current)

### Authentication

- `POST /api/v1/auth/login`

Login payload (use same id/pass):

```json
{
  "username": "admin",
  "password": "ChangeStrongPass123!"
}
```

### Channels

- `GET /api/v1/channels`
- `POST /api/v1/channels`
- `PATCH /api/v1/channels/{channel_id}`
- `DELETE /api/v1/channels/{channel_id}`
- `POST /api/v1/channels/sessions`
- `GET /api/v1/channels/{channel_id}/sessions`
- `POST /api/v1/channels/settings`
- `POST /api/v1/channels/{channel_id}/affiliate-links`
- `POST /api/v1/channels/{channel_id}/templates`
- `POST /api/v1/channels/{channel_id}/stickers`

### Predictions/analytics

- `POST /api/v1/predictions/force`
- `GET /api/v1/predictions/analytics`

### Operations/settings

- `GET /api/v1/settings`
- `GET /api/v1/ops/sessions`
- `GET /api/v1/ops/templates`
- `GET /api/v1/ops/stickers`
- `GET /api/v1/ops/affiliate-links`
- `GET /api/v1/ops/engagement`
- `GET /api/v1/ops/logs`

---

## 12) Production deploy on Ubuntu 24.04 (systemd + nginx + SSL)

### Step 1: Install packages

```bash
sudo apt update
sudo apt install -y python3.12 python3.12-venv nginx postgresql redis-server certbot python3-certbot-nginx
```

### Step 2: Prepare postgres

Create DB/user and update `DATABASE_URL` accordingly.

### Step 3: Place project

```bash
sudo mkdir -p /opt/prediction-bot
sudo chown -R $USER:$USER /opt/prediction-bot
```

Copy project files into `/opt/prediction-bot`.

### Step 4: Setup virtualenv

```bash
cd /opt/prediction-bot
python3.12 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

### Step 5: Configure `.env`

```bash
cp .env.example .env
```

Fill all production values.

### Step 6: Run migration

```bash
source .venv/bin/activate
alembic upgrade head
```

### Step 7: Install services

```bash
sudo cp deploy/prediction-api.service /etc/systemd/system/
sudo cp deploy/prediction-worker.service /etc/systemd/system/
sudo systemctl daemon-reload
sudo systemctl enable --now prediction-api prediction-worker
```

### Step 8: Configure nginx

Copy `deploy/nginx.conf` to `/etc/nginx/sites-available/prediction-bot` and set:

- `server_name your-domain.com;`
- upstream to `127.0.0.1:8000` if running host network

Enable and reload:

```bash
sudo ln -s /etc/nginx/sites-available/prediction-bot /etc/nginx/sites-enabled/prediction-bot
sudo nginx -t
sudo systemctl reload nginx
```

### Step 9: Enable SSL

```bash
sudo certbot --nginx -d your-domain.com
```

### Step 10: Verify services

```bash
systemctl status prediction-api
systemctl status prediction-worker
curl http://127.0.0.1:8000/health
```

---

## 13) Monitoring and operations

Useful commands:

```bash
journalctl -u prediction-api -f
journalctl -u prediction-worker -f
```

Routine checks:

- API health endpoint
- Worker service status
- Channel active/inactive states
- Logs from `/api/v1/ops/logs`
- Daily channel analytics from `/api/v1/predictions/analytics`

---

## 14) Security checklist

- Change `SECRET_KEY` immediately
- Use strong admin password
- Restrict server ports to `22,80,443`
- Keep DB private (no public 5432)
- Rotate Telegram tokens if leaked
- Use HTTPS only in production

---

## 15) Troubleshooting

### Worker not sending messages

- Check bot token in `bots` table
- Confirm bot is admin in channel
- Verify `telegram_chat_id` format (`-100...`)
- Verify channel `is_active=true`
- Check worker logs: `journalctl -u prediction-worker -f`

### No sessions running

- Ensure channel has `channel_sessions` rows
- Validate channel timezone
- Verify current time falls into configured windows

### API starts but admin login fails

- Confirm `ADMIN_DEFAULT_USERNAME`/`ADMIN_DEFAULT_PASSWORD`
- Recreate admin user row if needed

### DB migration issues

- Verify `DATABASE_URL`
- Ensure target DB exists and credentials are valid
- Re-run: `alembic upgrade head`

---

## 16) Notes

This repository is a production-ready foundation.  
You can extend it with:

- full React admin frontend
- Redis queue/retry pipelines
- richer analytics exports
- webhook/click attribution tracking
- advanced Telegram floodwait backoff and retry policies
