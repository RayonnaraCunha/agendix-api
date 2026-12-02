from fastapi import FastAPI

app = FastAPI(title="AGENDIX API")

@app.get("/health")
def health():
    return {"status": "ok", "service": "AGENDIX"}
