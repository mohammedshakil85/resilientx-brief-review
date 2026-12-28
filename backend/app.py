import os
import re
from flask import Flask, request, jsonify

app = Flask(__name__)
VAGUE_WORDS = ["asap", "maybe", "later", "fast", "good", "nice", "clean", "etc", "somehow", "flexible"]
REQUIRED_KEYS = [
    "quoted_original",
    "confirmed_requirements",
    "unclear_terms",
    "unclear_wording",
    "missing_decisions",
    "deliverables_checklist",
    "client_questions",
]

def validate_payload(payload):
    if not isinstance(payload, dict):
        return False
    return all(k in payload for k in REQUIRED_KEYS) and isinstance(payload["confirmed_requirements"], list)

def fallback_payload(raw):
    return {
        "quoted_original": raw,
        "confirmed_requirements": [],
        "unclear_terms": [],
        "unclear_wording": [],
        "missing_decisions": ["Budget & hard deadline", "Auth & user roles", "Hosting & QA sign-off"],
        "deliverables_checklist": ["Working brief-review MVP", "Public GitHub repo", "Updated project PDF", "Round 3 upgrade plan"],
        "client_questions": [
            "What is the exact launch date?",
            "Which features are v1 must-haves?",
            "Who is the final approver?",
        ],
        "schema_valid": False,
        "confidence": 0.35,
    }

@app.after_request
def cors(resp):
    resp.headers["Access-Control-Allow-Origin"] = "*"
    resp.headers["Access-Control-Allow-Headers"] = "Content-Type"
    resp.headers["Access-Control-Allow-Methods"] = "GET, POST, OPTIONS"
    return resp

@app.route("/", methods=["GET"])
def health():
    return jsonify({"status": "ok", "service": "resilientx-brief-review"})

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
        confirmed = [
            re.sub(r"\s{2,}", " ", re.sub(r"\b(asap|maybe|later|fast|good|nice|clean|etc)\b", "", p, flags=re.I)).strip(" ,-")[:65]
            for p in parts[:3]
            if p.strip()
        ]
    payload = {
        "quoted_original": raw,
        "confirmed_requirements": confirmed,
        "unclear_terms": terms,
        "unclear_wording": terms,
        "missing_decisions": ["Budget & hard deadline", "Auth & user roles", "Hosting & QA sign-off"],
        "deliverables_checklist": ["Working brief-review MVP", "Public GitHub repo", "Updated project PDF", "Round 3 upgrade plan"],
        "client_questions": [
            "What is the exact launch date?",
            "Which features are v1 must-haves?",
            "Who is the final approver?",
        ],
    }
    if not validate_payload(payload):
        return jsonify(fallback_payload(raw))
    payload["schema_valid"] = True
    payload["confidence"] = 0.9 if confirmed else 0.65
    return jsonify(payload)

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 5000)))
