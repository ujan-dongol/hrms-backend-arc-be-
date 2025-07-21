from fastapi import FastAPI

app = FastAPI(
    version="1.0.0",
    title="arc-be",
    description="ARC Backend Application",
)


@app.get("/health")
def read_health():
    return {"status": "healthy"}
