from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from routers.projects import router as projects_router
from routers.edit import router as edit_router

app = FastAPI(title="NapkinEdit", version="0.1.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(projects_router)
app.include_router(edit_router)


@app.get("/health")
async def health():
    return {"status": "ok", "version": "0.1.0"}
