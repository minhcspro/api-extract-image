from fastapi import FastAPI, Form
from app.detector import detect_and_extract

app = FastAPI()

@app.post("/extract-info/")
async def extract_info(
    openai_key: str = Form(...),
    image_url: str = Form(...)
):
    result = await detect_and_extract(image_url, openai_key)
    return result
