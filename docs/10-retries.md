---
sidebar_position: 10
title: Retries and failure modes
description: What to retry, what never to retry, and a backoff function that survives a transient 503.
keywords: [retry, backoff, 503, Retry-After, resumable]
---

import Media from '@site/src/components/Media';

# Retries and failure modes

Not every failure deserves a retry. A retry of a correct answer wastes a
request and changes nothing.

## Retry these

| Condition | Retry |
|---|---|
| Connection timeout or reset | Yes |
| HTTP 500, 502, 503, 504 | Yes |
| HTTP 429 | Yes. Honor `Retry-After` |

## Do not retry these

| Condition | Why |
|---|---|
| HTTP 200 with a non-zero `ErrorCode` | The answer is correct. It will not change |
| The batch overflow signature | The chunk size is wrong. Fix the client |
| HTTP 404 on a known route | The route changed. Alert, do not retry |

## The backoff rule

Use exponential backoff with a small random delay. Start at 2 seconds. Use a
maximum of 6 attempts for a build job and 3 attempts for a live request.

## A retry function that survives a 503

The dictionary builder hit a transient upstream 503. This policy fixed it.

```python
import random
import time

import requests

RETRYABLE = {429, 500, 502, 503, 504}


def get_json(url, attempts=6, session=None):
    client = session or requests
    last = None
    for index in range(attempts):
        try:
            response = client.get(url, timeout=30)
            if response.status_code in RETRYABLE:
                header = response.headers.get("Retry-After")
                delay = float(header) if header and header.isdigit() else (2 ** index) + random.uniform(0, 1)
                last = "HTTP " + str(response.status_code)
                time.sleep(min(delay, 60))
                continue
            response.raise_for_status()
            return response.json()
        except requests.RequestException as error:
            last = str(error)
            time.sleep((2 ** index) + random.uniform(0, 1))
    raise RuntimeError("upstream unavailable: " + str(last))
```

## Make long jobs resumable

A build job that fetches 81 lookup lists can fail in the middle. Save each file
as it arrives. Skip files that already exist on the next run.

```python
import json
from pathlib import Path

BASE = "https://vpic.nhtsa.dot.gov/api/vehicles"


def fetch_lookup(variable_id, out_dir, refresh=False):
    target = Path(out_dir) / (str(variable_id) + ".json")
    if target.exists() and not refresh:
        return json.loads(target.read_text(encoding="utf-8"))
    payload = get_json(BASE + "/GetVehicleVariableValuesList/" + str(variable_id) + "?format=json")
    target.write_text(json.dumps(payload, indent=2), encoding="utf-8")
    return payload
```

![The smoke test results after a full run](./img/10-smoke.png)

*Twelve live checks. The last one expects HTTP 404 on a removed endpoint.*


<Media name="10-smoke" kind="webm" caption="Twelve live checks. The last one expects HTTP 404." />

## The expected-404 canary

One documented endpoint no longer exists. The verification job expects HTTP 404
for it. If the endpoint returns, the job fails and the documentation is
corrected.

This turns a silent upstream change into a visible signal.

## Other defenses

- Normalize CSV line endings. The CSV uses bare carriage returns.
- Accept both `application/json` and `text/json`.
- Never pattern-match the `Message` string for success.
- Alert on HTTP 404 for a route that worked before.
- Cap the total retry time. Do not loop forever.

## Failure decision table

| Signal | Classification | Action |
|---|---|---|
| Timeout | Transport | Retry with backoff |
| HTTP 503 | Upstream | Retry with backoff |
| HTTP 429 | Traffic control | Honor `Retry-After`, then retry |
| HTTP 404 | Contract change | Alert and stop |
| HTTP 200, `Count: 0`, "Execution Error" | Client defect | Fix the chunk size |
| HTTP 200, `ErrorCode: "400"` | Bad input | Reject the VIN |

## Practice

1. Open the [smoke tests](https://5neha.github.io/vpic-api-docs/sections/smoke-tests.html).
2. Select **Run All Smoke Tests**.
3. Read the last row. It expects HTTP 404.
4. Read the [verification report](https://5neha.github.io/vpic-api-docs/reports/endpoint-verification.html).

## Next step

Go to [Chapter 11](./11-production-checklist.md). Run the production checklist.