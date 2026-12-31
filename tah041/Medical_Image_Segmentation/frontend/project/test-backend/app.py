# TEST BACKEND ONLY: fake mask and measurements, no ML model, no database.
# Replace it with your team's real backend.
import io
import os
from datetime import datetime, timezone

import uvicorn
from fastapi import FastAPI, File, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from PIL import Image, ImageDraw, ImageOps
from pydantic import BaseModel

BASE = os.path.dirname(os.path.abspath(__file__))
FILES = os.path.join(BASE, "files")
os.makedirs(FILES, exist_ok=True)

app = FastAPI()
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5500", "http://127.0.0.1:5500"],
    allow_methods=["*"],
    allow_headers=["*"],
)
app.mount("/files", StaticFiles(directory=FILES), name="files")

images = {}    # image_id -> (file name, size); lost when the server stops
history = []


class PredictRequest(BaseModel):
    image_id: int


@app.post("/upload")
async def upload(file: UploadFile = File(...)):
    data = await file.read()
    if len(data) > 10 * 1024 * 1024:
        raise HTTPException(400, "File is too large (max 10 MB).")
    try:
        img = Image.open(io.BytesIO(data))
        if img.format not in ("PNG", "JPEG"):
            raise ValueError
        img = ImageOps.exif_transpose(img).convert("RGB")
    except Exception:
        raise HTTPException(400, "Only PNG or JPG images are allowed.")

    image_id = len(images) + 1
    name = f"image_{image_id}.png"
    img.save(os.path.join(FILES, name))
    images[image_id] = (name, img.size)
    return {"image_id": image_id}


@app.post("/predict")
def predict(req: PredictRequest):
    if req.image_id not in images:
        raise HTTPException(404, "Image not found. Upload it again.")
    name, (w, h) = images[req.image_id]

    # fake mask: a red oval in the middle, same size as the image
    mask = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    ImageDraw.Draw(mask).ellipse((w * 0.3, h * 0.3, w * 0.7, h * 0.7), fill=(255, 0, 0, 230))
    mask_name = f"mask_{req.image_id}.png"
    mask.save(os.path.join(FILES, mask_name))

    result = {"mask_url": f"/files/{mask_name}", "area": 12.5, "volume": 40.2}
    history.insert(0, {
        "id": len(history) + 1,
        "image_url": f"/files/{name}",
        "created_at": datetime.now(timezone.utc).isoformat(),
        **result,
    })
    return result


@app.get("/history")
def get_history():
    return history


if __name__ == "__main__":
    uvicorn.run(app, host="127.0.0.1", port=8000)
