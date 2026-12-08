import os
import json
import base64
import mimetypes
from pathlib import Path

import requests
from dotenv import load_dotenv

load_dotenv(Path(__file__).resolve().parent / '.env')
BASE = 'https://api.scaledown.xyz'

class ScaleDownError(RuntimeError):
    pass

def _post(path, payload):
    key = os.getenv('SCALEDOWN_API_KEY', '').strip()
    if not key or key == 'YOUR_API_KEY_HERE':
        raise ScaleDownError('Configure SCALEDOWN_API_KEY in .env')
    try:
        response = requests.post(
            BASE + path,
            headers={'x-api-key': key, 'Content-Type': 'application/json'},
            json=payload, timeout=90, allow_redirects=False,
        )
    except requests.RequestException as exc:
        raise ScaleDownError(f'{path}: {type(exc).__name__}') from None
    if not 200 <= response.status_code < 300:
        raise ScaleDownError(f'{path}: HTTP {response.status_code}')
    try:
        result = response.json()
    except ValueError:
        raise ScaleDownError(f'{path}: invalid response JSON') from None
    if not isinstance(result, dict):
        raise ScaleDownError(f'{path}: expected JSON object')
    return result

def _content(raw):
    try:
        choice = raw['choices'][0]
        if choice.get('finish_reason') == 'length':
            raise ScaleDownError('Model output truncated')
        content = choice['message']['content']
        result = json.loads(content) if isinstance(content, str) else content
    except (KeyError, IndexError, TypeError, AttributeError, ValueError):
        raise ScaleDownError('Invalid chat completion content') from None
    if not isinstance(result, dict):
        raise ScaleDownError('Expected content JSON object')
    return result

def classify(text, labels):
    result = _post('/classify', {'text': text, 'labels': labels})
    top = result.get('top_label')
    scores = result.get('scores')
    if (not isinstance(top, str) or top not in {x['name'] for x in labels}
            or not isinstance(scores, dict) or top not in scores):
        raise ScaleDownError('Invalid classification response')
    score = scores[top]
    if type(score) not in (int, float) or not 0 <= score <= 1:
        raise ScaleDownError('Invalid classification score')
    return result

def extract(text, properties, document_path=None):
    body = {
        'model': 'extract',
        'messages': [{'role': 'user', 'content': text}],
        'response_format': {'type': 'json_schema', 'json_schema': {
            'name': 'demo_fields', 'schema': {
                'type': 'object', 'properties': properties}}},
    }
    if document_path is not None:
        path = Path(document_path)
        body['document'] = base64.b64encode(path.read_bytes()).decode('ascii')
        body['document_mime_type'] = mimetypes.guess_type(str(path))[0] or 'application/octet-stream'
    result = _content(_post('/v1/chat/completions', body))
    if not isinstance(result.get('entities'), list) or any(
        not isinstance(e, dict) for e in result['entities']
    ):
        raise ScaleDownError('Invalid entities list')
    return result

def summarize(text, instructions='Create a factual, concise summary.'):
    result = _content(_post('/v1/chat/completions', {
        'model': 'summarize',
        'messages': [{'role': 'system', 'content': instructions},
                     {'role': 'user', 'content': text}],
    }))
    if not isinstance(result.get('summary'), str) or not result['summary'].strip():
        raise ScaleDownError('Missing or empty summary')
    return result

def compress(context, prompt, rate='auto'):
    result = _post('/compress/raw/', {
        'context': context, 'prompt': prompt, 'scaledown': {'rate': rate},
    })
    part = result.get('results')
    if not isinstance(part, dict) or not isinstance(part.get('compressed_prompt'), str):
        raise ScaleDownError('Invalid compression response')
    return result

def all_values(result, field):
    return [e['text'] for e in result['entities']
            if e.get('type') == field and isinstance(e.get('text'), str)
            and e['text'].strip()]

def first_value(result, field):
    values = all_values(result, field)
    return values[0] if len(values) == 1 else None