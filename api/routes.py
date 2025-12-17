from typing import List
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field
from scraper.scraper import scrape, scrape_halal
from utils.logger import logger

router = APIRouter()


class HalalRequest(BaseModel):
    tickers: List[str] = Field(default_factory=list)


@router.get("/scrape", summary="Long-running scrape operation")
def run_scraper():
    logger.info("/scrape invoked (long-running)")
    return scrape()


@router.post("/halal")
def halal_bulk(req: HalalRequest):
    if not req.tickers:
        raise HTTPException(status_code=400, detail="tickers must be a non-empty list")
    return scrape_halal(req.tickers)
