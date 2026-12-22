
from contextlib import asynccontextmanager
from fastapi import FastAPI
from app.database import engine,Base
from app import models
from slowapi import  _rate_limit_exceeded_handler
from slowapi.errors import RateLimitExceeded
from app.ratelimiting import limiter
from app.routes.vehicle import vechile_router
from app.routes.user import user_router
from app.routes.auth import auth_router
from app import models
from prometheus_fastapi_instrumentator import Instrumentator

@asynccontextmanager
async def lifespan(app: FastAPI):
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    yield


    



app = FastAPI(lifespan=lifespan)

Instrumentator().instrument(app).expose(app)

app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)

app.include_router(auth_router)
app.include_router(user_router)
app.include_router(vechile_router)

@app.get("/")
async def health():
        return {"health" : "Good" , "message": "Deployed by ArgoCD"}
