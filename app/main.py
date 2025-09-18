from fastapi import FastAPI, Depends, HTTPException, Request
from fastapi.responses import RedirectResponse
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.rate_limiter import rate_limiter
from app import crud, schemas

app = FastAPI(title="URL Shortener")


@app.post("/shorten", response_model=schemas.URLInfo)
async def shorten(
        url: schemas.URLCreate,
        request: Request,
        db: AsyncSession = Depends(get_db),
        _=Depends(rate_limiter),
):
    db_url = await crud.create_url(db, url)
    return {"code": db_url.code, "target_url": db_url.target_url}


@app.get("/{code}")
async def redirect(code: str, db: AsyncSession = Depends(get_db)):
    db_url = await crud.get_url_by_code_cached(db, code)
    if not db_url:
        raise HTTPException(status_code=404, detail="URL not found")
    return RedirectResponse(db_url.target_url)
