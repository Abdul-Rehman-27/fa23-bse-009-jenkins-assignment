"""Local report receiver - run on the host machine (outside Docker)."""
import json
import os
from datetime import datetime
from flask import Flask, request, jsonify

app = Flask(__name__)
SAVE_DIR = "received_reports"
os.makedirs(SAVE_DIR, exist_ok=True)


@app.route("/report", methods=["POST"])
def receive_report():
    data = request.get_json(force=True)
    name = f"report_build_{data.get('build_number', 'x')}_{datetime.now():%Y%m%d_%H%M%S}.json"
    with open(os.path.join(SAVE_DIR, name), "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)
    print(f"[RECEIVED] build #{data.get('build_number')} -> {data.get('overall_result')} "
          f"(passed={data.get('passed')}, failed={data.get('failed')})")
    return jsonify({"status": "received", "file": name}), 200


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5001)
