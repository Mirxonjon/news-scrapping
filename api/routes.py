from fastapi import APIRouter
from scraper.scraper import scrape , scrape_halal
# from scraper.scraper import scrape_halal

router = APIRouter()

@router.get("/scrape")
def run_scraper():
    return scrape()

@router.post("/halal")
def halal_bulk(data: dict):
    """
    Body:
    {
        "tickers": ["AAPL", "TSLA", "PLTR"]
    }
    """
    tickers = data.get("tickers", [])
    return scrape_halal(tickers)
