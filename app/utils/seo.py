import json
import re


def slugify(value):
    value = re.sub(r"[^a-zA-Z0-9\s-]", "", value).strip().lower()
    return re.sub(r"[\s-]+", "-", value)


def schema_org(kind, data):
    payload = {"@context": "https://schema.org", "@type": kind}
    payload.update(data)
    return json.dumps(payload, separators=(",", ":"))
