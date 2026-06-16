import os
import json
import requests
from flask import Flask, request, jsonify, send_from_directory

app = Flask(__name__, static_folder='static')

HF_KEY = os.environ.get("HF_KEY", "")

STYLE_MAP = {
    "cinematic": "cinematic composition, shallow depth of field, filmic color grading",
    "product": "clean studio product photography, sharp focus, minimal background",
    "ugc": "candid handheld phone footage, authentic UGC feel, natural framing",
    "editorial": "high-fashion editorial photography, bold composition, magazine quality",
    "anime": "stylized anime illustration, vibrant cel-shaded rendering",
}
LIGHTING_MAP = {
    "natural": "soft natural daylight",
    "studio": "even studio softbox lighting, no harsh shadows",
    "golden": "warm golden hour sunlight, long soft shadows",
    "neon": "moody neon-lit night scene, vibrant color reflections",
    "dramatic": "dramatic high-contrast lighting with deep shadows",
}
MOTION_MAP = {
    "static": "locked-off static camera",
    "pan": "slow lateral camera pan",
    "zoom": "slow push-in zoom toward the subject",
    "orbit": "smooth orbiting camera movement around the subject",
    "handheld": "subtle handheld camera movement",
}

def build_prompt(brief):
    style = STYLE_MAP.get(brief.get("style"), "")
    lighting = LIGHTING_MAP.get(brief.get("lighting"), "")
    motion = MOTION_MAP.get(brief.get("motion"), "")
    prompt = f"{brief.get('subject', '')}. {style}, {lighting}. "
    if brief.get("media_type") == "video" and motion:
        prompt += f"{motion}. "
    prompt += f"Aspect ratio {brief.get('aspect_ratio', '1:1')}."
    if brief.get("notes"):
        prompt += f" {brief.get('notes')}."
    return prompt.strip()

@app.route("/")
def index():
    return send_from_directory("static", "index.html")

@app.route("/api/generate", methods=["POST"])
def generate():
    brief = request.json
    prompt = build_prompt(brief)

    headers = {
        "Authorization": f"Bearer {HF_KEY}",
        "Content-Type": "application/json"
    }

    if brief.get("media_type") == "video":
        payload = {
            "model": "higgsfield/dop/image-to-video",
            "prompt": prompt,
            "aspect_ratio": brief.get("aspect_ratio", "9:16"),
        }
        endpoint = "https://api.higgsfield.ai/v1/video/generate"
    else:
        payload = {
            "model": "bytedance/seedream/v4/text-to-image",
            "prompt": prompt,
            "aspect_ratio": brief.get("aspect_ratio", "1:1"),
        }
        endpoint = "https://api.higgsfield.ai/v1/image/generate"

    try:
        resp = requests.post(endpoint, headers=headers, json=payload, timeout=120)
        resp.raise_for_status()
        data = resp.json()
        return jsonify({"prompt": prompt, "result": data})
    except Exception as e:
        return jsonify({"error": str(e), "prompt": prompt}), 500

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port)
