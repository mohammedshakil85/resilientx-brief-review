import os
import re
from flask import Flask, request, jsonify

app = Flask(__name__)
VAGUE_WORDS = ["asap", "maybe", "later", "fast", "good", "nice", "clean", "etc", "somehow", "flexible"]

@app.after_request
def cors(resp):
    resp.headers["Access-Control-Allow-Origin"] = "*"
    resp.headers["Access-Control-Allow-Headers"] = "Content-Type"
    resp.headers["Access-Control-Allow-Methods"] = "POST, OPTIONS"
    return resp

@app.route("/analyze", methods=["POST", "OPTIONS"])
def analyze():
    if request.method == "OPTIONS":
        return "", 204
    raw = (request.get_json(silent=True) or {}).get("text", "").strip()
    if not raw:
        return jsonify({"error": "Empty brief"}), 400
    parts = [p.strip() for p in re.split(r"\n+|(?<=[.!?])\s+", raw) if p.strip()]
    terms = [w for w in VAGUE_WORDS if re.search(rf"\b{w}\b", raw, re.I)]
    confirmed = []
    low_raw = raw.lower()
    if "landing page" in low_raw:
        confirmed.append("Landing page (v1)")
    if "dashboard" in low_raw:
        confirmed.append("Dashboard (future scope)")
    if "fast" in low_raw or "user" in low_raw:
        confirmed.append("User-focused performance")
    if not confirmed:
        confirmed = [re.sub(r"\s{2,}", " ", re.sub(r"\b(asap|maybe|later|fast|good|nice|clean|etc)\b", "", p, flags=re.I)).strip(" ,-")[:65] for p in parts[:3] if p.strip()]
    return jsonify({
        "quoted_original": raw,
        "confirmed_requirements": confirmed,
        "unclear_terms": terms,
        "unclear_wording": terms,
        "missing_decisions": ["Budget & hard deadline", "Auth & user roles", "Hosting & QA sign-off"],
        "deliverables_checklist": ["Working brief-review MVP", "Public GitHub repo", "Updated project PDF", "Round 3 upgrade plan"],
        "client_questions": [
            "What is the exact launch date?",
            "Which features are v1 must-haves?",
            "Who is the final approver?"
        ]
    })

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 5000)))
