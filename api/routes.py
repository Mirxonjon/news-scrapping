from fastapi import APIRouter
from scraper.scraper import scrape

router = APIRouter()

@router.get("/scrape")
def run_scraper():
    return scrape()
