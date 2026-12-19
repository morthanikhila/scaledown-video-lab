
"""
Secure ScaleDown API connectivity and authentication check.

Does not print credentials or invoke inference.
"""

import os
from pathlib import Path

import requests
from dotenv import load_dotenv


REPO_ROOT = Path(__file__).resolve().parents[1]
ENV_PATH = REPO_ROOT / ".env"

BASE_URL = "https://api.scaledown.ai"
MODELS_URL = BASE_URL + "/v1/models"


def main() -> int:

    print("=== SCALEDOWN API AUTHENTICATION CHECK ===")

    if not ENV_PATH.is_file():
        print("Status: .env file not found")
        return 1

    load_dotenv(ENV_PATH)

    api_key = os.getenv(
        "SCALEDOWN_API_KEY", ""
    ).strip()

    if not api_key or api_key == "YOUR_API_KEY_HERE":
        print("Status: API credential not configured")
        return 1

    print("Environment file: FOUND")
    print("API credential: CONFIGURED")
    print("API host:", BASE_URL)
    print("HTTP method: GET")

    try:
        response = requests.get(
            MODELS_URL,
            headers={"x-api-key": api_key},
            timeout=20,
            allow_redirects=False,
        )

    except requests.RequestException as exc:
        print("Connection error:", type(exc).__name__)
        print("Status: FAILED")
        return 1

    print("HTTP status:", response.status_code)

    if response.status_code != 200:
        print("Authentication check: FAILED")
        print("Live extraction: BLOCKED")
        return 1

    print("Authenticated request: PASSED")

    try:
        result = response.json()

    except ValueError:
        print("Response JSON: INVALID")
        return 1

    if not isinstance(result, dict):
        print("Response structure: INVALID")
        return 1

    models = result.get("data")

    if not isinstance(models, list):
        print("Model list: INVALID")
        return 1

    model_ids = {
        model["id"]
        for model in models
        if isinstance(model, dict)
        and isinstance(model.get("id"), str)
    }

    extract_available = "extract" in model_ids
    pinned_available = "extract-1" in model_ids

    print("Response JSON: VALID")
    print("Available model count:", len(model_ids))
    print("Extract model available:", extract_available)
    print("Extract-1 model available:", pinned_available)
    print("Extraction requests: 0")
    print("Credentials printed: No")

    if not extract_available:
        print("Status: EXTRACT MODEL UNAVAILABLE")
        return 1

    print("Status: API AUTHENTICATION CHECK PASSED")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
