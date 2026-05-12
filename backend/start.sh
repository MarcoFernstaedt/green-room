#!/usr/bin/env bash
set -e
DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$DIR"
source .venv/bin/activate 2>/dev/null || true
GREEN_ROOM_DB="${GREEN_ROOM_DB:-briefings.db}"
GREEN_ROOM_CACHE="${GREEN_ROOM_CACHE:-/tmp/green-room-cache}"
export GREEN_ROOM_DB GREEN_ROOM_CACHE
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
