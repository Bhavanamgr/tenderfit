from fastapi import FastAPI

app = FastAPI(title="TenderFit API")


@app.get("/health")
def health_check() -> dict[str, str]:
    return {"status": "ok"}


@app.get("/about")
def about() -> dict[str, str]:
    return {
        "name": "TenderFit",
        "description": "Helps businesses check if they are eligible for a government tender.",
    }