import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent
import triage as triage


examples = json.loads(triage.DATA.read_text(encoding="utf-8"))
model = triage.Classifier(examples["train"])


def run_demo(tool, data):
    if tool != "triage" or not isinstance(data, dict):
        raise ValueError("Invalid input or endpoint.")
    message = data.get("message")
    if not isinstance(message, str) or not 1 <= len(message.strip()) <= 500:
        raise ValueError("Enter a request between 1 and 500 characters.")
    return {"route": model.predict(message), "evaluation": triage.evaluate(model, examples["holdout"])}
