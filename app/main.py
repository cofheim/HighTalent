from fastapi import FastAPI
import uvicorn

from app.router import router as questions_router

app = FastAPI()

app.include_router(questions_router)

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000, reload=True)
