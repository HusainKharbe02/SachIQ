from fastapi import FastAPI

app = FastAPI(title="SachIQ")

@app.get("/")
def home():
    return {"message": "SachIQ is running"}

@app.post("/check")
def check_offer(offer: dict):
    text = offer.get("text", "").lower()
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
