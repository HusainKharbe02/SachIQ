import io

from fastapi import FastAPI, File, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from pypdf import PdfReader

app = FastAPI(title="SachIQ")

# Allow the local frontend to call this API during testing.
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


def analyze_offer(text: str):
    text = (text or "").lower()
    score = 0
    flags = []

    if "fee" in text or "pay" in text:
        score += 35
        flags.append("Fee asked")

    if "no interview" in text:
        score += 20
        flags.append("No interview")

    if "whatsapp" in text:
        score += 15
        flags.append("WhatsApp only")

    if "today only" in text or "urgent" in text:
        score += 15
        flags.append("Urgency pressure")

    if "certificate" in text:
        score += 15
        flags.append("Certificate selling signal")

    score = min(score, 100)
    verdict = "Do Not Pay" if score >= 60 else "Careful - Verify First" if score >= 30 else "Looks Safer"
    return {"score": score, "flags": flags, "verdict": verdict}


@app.get("/")
def home():
    return {"message": "SachIQ is running"}


@app.post("/check")
def check_offer(offer: dict):
    return analyze_offer(offer.get("text", ""))


@app.post("/check-file")
async def check_offer_file(file: UploadFile = File(...)):
    filename = file.filename or ""
    lower_name = filename.lower()
    content = await file.read()

    if lower_name.endswith(".txt"):
        text = content.decode("utf-8", errors="ignore")
    elif lower_name.endswith(".pdf"):
        try:
            reader = PdfReader(io.BytesIO(content))
            text = "\n".join(page.extract_text() or "" for page in reader.pages)
        except Exception:
            return {
                "error": "Could not read text from this PDF. Please upload a text-based PDF or paste the offer text instead.",
                "filename": filename,
            }
    else:
        return {
            "error": "Unsupported file type. Please upload a .txt or .pdf offer letter. Image/screenshot checking with OCR is coming soon.",
            "filename": filename,
        }

    if not text.strip():
        return {
            "error": "No readable text was found in this file. If this is a scanned image PDF, OCR support is coming soon — please paste the offer text instead.",
            "filename": filename,
        }

    result = analyze_offer(text)
    result["filename"] = filename
    return result


# In-memory application tracker (resets when the server restarts).
applications = []


@app.post("/applications")
def add_application(application: dict):
    entry = {
        "company": application.get("company", ""),
        "role": application.get("role", ""),
        "status": application.get("status", "Applied"),
        "follow_up_date": application.get("follow_up_date", ""),
    }
    applications.append(entry)
    return entry


@app.get("/applications")
def list_applications():
    return applications


@app.delete("/applications/{index}")
def delete_application(index: int):
    if 0 <= index < len(applications):
        removed = applications.pop(index)
        return {"deleted": removed}
    return {"error": "Application not found"}
