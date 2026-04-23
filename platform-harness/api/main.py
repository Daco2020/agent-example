"""FastAPI entrypoint. Day 1: 골격만. Day 3에 /generate 라우트 연결."""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI(title="Platform Harness", version="0.1.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/health")
def health() -> dict:
    return {"status": "ok"}


# TODO Day 3: from api.routes.generate import router as generate_router
# TODO Day 3: app.include_router(generate_router)
