# The Green Room

Your personal pre-game show. Walk into every meeting, interview, and sales call overprepared.

Paste a name and company. Get a 90-second spoken briefing with recent news, background, and smart questions to ask. Listen on your way to the room.

## Why This Exists

You have an important call in 10 minutes. You should know who you are talking to, what they care about, and what just happened at their company. But researching this takes 30 minutes you do not have. So you walk in cold.

The Green Room fixes that.

## How It Works

1. Enter a person's name and company
2. The app scrapes Wikipedia, recent news, and public signals
3. An LLM synthesizes a tight, spoken-word briefing
4. Edge TTS converts it to audio
5. You listen while you walk to the call

## Example Output

> "You are interviewing with Sarah Chen at Stripe in 10 minutes. She has been VP of Engineering for 4 years, previously at Google for 8. She spoke at a conference last month about accessibility in payments. Stripe's stock is up 12 percent this quarter and they just announced Phoenix expansion. Three people on her team have LinkedIn profiles mentioning QA automation. Ask her about the growth plan there. One red flag: their Glassdoor rating dropped from 4.2 to 3.6 in the last six months. Good luck."

## Stack

- **Backend:** FastAPI, SQLAlchemy (SQLite cache), httpx, BeautifulSoup
- **Frontend:** Next.js (static export), React, TypeScript
- **Intelligence:** Wikipedia API, DuckDuckGo news, Glassdoor signals
- **Synthesis:** Moonshot / kimi-k2-6 (or any OpenAI-compatible API)
- **Voice:** Edge TTS (free, local)

## Quick Start

### Backend

```bash
cd backend
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

# Optional: set Moonshot API key for AI synthesis
export MOONSHOT_API_KEY="your-key"

./start.sh
```

API runs at `http://localhost:8000`

### Frontend

```bash
cd frontend
npm install
npm run dev
```

Web app runs at `http://localhost:3000`

## Environment Variables

| Variable | Default | Description |
|----------|---------|-------------|
| `MOONSHOT_API_KEY` | none | API key for LLM synthesis. Without it, falls back to template-based briefing. |
| `MOONSHOT_BASE_URL` | `https://api.moonshot.cn/v1` | Moonshot API endpoint. |
| `GREEN_ROOM_DB` | `briefings.db` | SQLite cache path. |
| `GREEN_ROOM_CACHE` | `/tmp/green-room-cache` | Audio file cache directory. |

## API Endpoints

- `POST /briefing` — Generate a new briefing (or return cached)
- `GET /briefing/{id}` — Retrieve a cached briefing
- `GET /audio/{id}.mp3` — Download the audio file

## Roadmap

- [ ] LinkedIn profile enrichment
- [ ] Podcast appearance detection
- [ ] Calendar integration (auto-brief before meetings)
- [ ] Email draft generation for follow-ups
- [ ] Mobile app wrapper

## License

MIT
