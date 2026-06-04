from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from .database import init_db
from .routers import auth, buses, routes
from .seed import seed_if_empty
from .simulation import start_simulation, stop_simulation


@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()
    seed_if_empty()
    start_simulation(app)
    try:
        yield
    finally:
        stop_simulation(app)


app = FastAPI(title="BusTrack Bharat API", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router)
app.include_router(routes.router)
app.include_router(buses.router)


@app.get("/")
def read_root():
    return {"message": "BusTrack Bharat API is running"}
