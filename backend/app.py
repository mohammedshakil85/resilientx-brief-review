import os
from flask import Flask, request, jsonify

app = Flask(__name__)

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
    lines = [x.strip() for x in raw.replace("\r", "").split("\n") if x.strip()]
    return jsonify({
        "quoted_original": raw,
        "confirmed_requirements": lines[:2],
        "unclear_wording": [x for x in lines if any(w in x.lower() for w in ["asap", "nice", "good", "maybe", "fast", "clean"])],
        "missing_decisions": ["Budget and timeline", "Target audience and auth scope", "Hosting and acceptance criteria"],
        "deliverables_checklist": ["Working brief-review app", "GitHub repository", "Updated project PDF", "Round 3 upgrade plan"],
        "client_questions": [
            "What is the hard deadline and launch scope?",
            "Which parts are must-have for v1 vs later?",
            "Who approves the final brief?"
        ]
    })

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 5000)))
