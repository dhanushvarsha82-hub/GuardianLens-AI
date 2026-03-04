import io
import re
from fastapi import FastAPI, UploadFile, File
from fastapi.middleware.cors import CORSMiddleware
from PIL import Image
import pytesseract
import uvicorn

app = FastAPI()

# Enable CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# If Tesseract is not detected automatically, uncomment and adjust:
# pytesseract.pytesseract.tesseract_cmd = r"C:\Program Files\Tesseract-OCR\tesseract.exe"

BAD_WORDS = ["hate", "abuse", "violence", "kill", "stupid"]

@app.post("/analyze")
async def analyze_image(file: UploadFile = File(...)):
    try:
        image_data = await file.read()
        image = Image.open(io.BytesIO(image_data))

        extracted_text = pytesseract.image_to_string(image).lower()
        words = re.findall(r'\b\w+\b', extracted_text)

        found_words = [word for word in BAD_WORDS if word in words]

        if found_words:
            return {
                "analysis": f"⚠ Warning! Inappropriate words detected: {', '.join(found_words)}",
                "risk_level": "High"
            }
        else:
            return {
                "analysis": "✅ Image is Safe. No inappropriate words detected.",
                "risk_level": "Low"
            }

    except Exception as e:
        return {
            "analysis": f"Error processing image: {str(e)}",
            "risk_level": "Error"
        }


if __name__ == "__main__":
    uvicorn.run(app, host="127.0.0.1", port=8000, reload=True)