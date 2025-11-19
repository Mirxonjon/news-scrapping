from fastapi import FastAPI
from api.routes import router

app = FastAPI(title="Scraping API")
app.include_router(router)
