import os
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI, Depends, HTTPException, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, StreamingResponse
from pydantic import BaseModel
from sqlalchemy.orm import Session

from .database import get_db, BriefingCache, make_id
from .research import research_person_and_company
from .synthesis import synthesize_briefing
from .tts import generate_audio

CACHE_DIR = Path(os.environ.get("GREEN_ROOM_CACHE", "/tmp/green-room-cache"))
CACHE_DIR.mkdir(parents=True, exist_ok=True)


class BriefingRequest(BaseModel):
    person_name: str
    company_name: str
    role_hint: str | None = None
    skip_cache: bool = False


class BriefingResponse(BaseModel):
    id: str
    person_name: str
    company_name: str
    briefing_text: str
    audio_url: str | None = None
    sources: str | None = None
    cached: bool = False


@asynccontextmanager
async def lifespan(app: FastAPI):
    CACHE_DIR.mkdir(parents=True, exist_ok=True)
    yield


app = FastAPI(title="The Green Room", version="0.1.0", lifespan=lifespan)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/")
def root():
    return {"status": "ok", "service": "The Green Room"}


@app.post("/briefing", response_model=BriefingResponse)
async def create_briefing(req: BriefingRequest, background_tasks: BackgroundTasks, db: Session = Depends(get_db)):
    briefing_id = make_id(req.person_name, req.company_name, req.role_hint)

    if not req.skip_cache:
        cached = db.query(BriefingCache).filter(BriefingCache.id == briefing_id).first()
        if cached:
            return BriefingResponse(
                id=briefing_id,
                person_name=cached.person_name,
                company_name=cached.company_name,
                briefing_text=cached.briefing_text,
                audio_url=f"/audio/{briefing_id}.mp3" if cached.audio_path else None,
                sources=cached.sources,
                cached=True,
            )

    # Gather intelligence
    research = await research_person_and_company(req.person_name, req.company_name, req.role_hint)

    # Synthesize briefing
    result = await synthesize_briefing(research)
    briefing_text = result["briefing_text"]
    sources = result.get("sources", "")

    # Save to cache (without audio yet)
    db.merge(BriefingCache(
        id=briefing_id,
        person_name=req.person_name,
        company_name=req.company_name,
        role_hint=req.role_hint,
        briefing_text=briefing_text,
        sources=sources,
    ))
    db.commit()

    # Generate audio in background
    background_tasks.add_task(_generate_audio_task, briefing_id, briefing_text)

    return BriefingResponse(
        id=briefing_id,
        person_name=req.person_name,
        company_name=req.company_name,
        briefing_text=briefing_text,
        audio_url=f"/audio/{briefing_id}.mp3",
        sources=sources,
        cached=False,
    )


@app.get("/briefing/{briefing_id}", response_model=BriefingResponse)
def get_briefing(briefing_id: str, db: Session = Depends(get_db)):
    cached = db.query(BriefingCache).filter(BriefingCache.id == briefing_id).first()
    if not cached:
        raise HTTPException(status_code=404, detail="Briefing not found")
    return BriefingResponse(
        id=briefing_id,
        person_name=cached.person_name,
        company_name=cached.company_name,
        briefing_text=cached.briefing_text,
        audio_url=f"/audio/{briefing_id}.mp3" if cached.audio_path else None,
        sources=cached.sources,
        cached=True,
    )


@app.get("/audio/{briefing_id}.mp3")
def get_audio(briefing_id: str, db: Session = Depends(get_db)):
    cached = db.query(BriefingCache).filter(BriefingCache.id == briefing_id).first()
    if not cached:
        raise HTTPException(status_code=404, detail="Briefing not found")

    audio_path = CACHE_DIR / f"{briefing_id}.mp3"
    if audio_path.exists():
        return FileResponse(str(audio_path), media_type="audio/mpeg", filename=f"{briefing_id}.mp3")

    # If audio not ready yet, return 202 Accepted
    raise HTTPException(status_code=202, detail="Audio is still being generated. Retry shortly.")


async def _generate_audio_task(briefing_id: str, text: str):
    try:
        audio_path = await generate_audio(text, briefing_id)
        # Update DB with audio path
        from .database import SessionLocal
        db = SessionLocal()
        try:
            cached = db.query(BriefingCache).filter(BriefingCache.id == briefing_id).first()
            if cached:
                cached.audio_path = audio_path
                db.commit()
        finally:
            db.close()
    except Exception:
        pass
