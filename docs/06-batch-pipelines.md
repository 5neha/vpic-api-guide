---
sidebar_position: 6
title: Batch pipelines
description: The batch endpoint, the body format, the 50-VIN limit, and a safe chunking pattern.
keywords: [batch, DecodeVINValuesBatch, 50 VIN limit, Execution Error]
---

import Media from '@site/src/components/Media';

# Batch pipelines

The batch endpoint decodes many VINs in one request. It is the only POST
endpoint in the API.

## The request

The endpoint is `DecodeVINValuesBatch/`. The body is form-encoded. Keep the
trailing slash.

```bash
curl -X POST "https://vpic.nhtsa.dot.gov/api/vehicles/DecodeVINValuesBatch/" \
  -d "data=5UXWX7C5*BA,2011;1HGCM82633A004352&format=json"
```

## Body format

| Field | Rule |
|---|---|
| `data` | VINs separated by a semicolon |
| Model year | Optional. Add after a comma: `VIN,YYYY` |
| `format` | `json`, `csv`, or `xml` |

The response holds one flat object per submitted VIN. The order matches the
input order.

![The batch console with three VINs and a result](./img/06-batch.png)

*The console splits large lists automatically.*


<Media name="06-batch" kind="webm" caption="Run Batch sends three VINs and returns three records." />

## The 50-VIN limit

The maximum is 50 VINs per request. The 51st VIN causes a silent failure.

The overflow response is:

| Field | Value |
|---|---|
| HTTP status | 200 |
| `Count` | 0 |
| `Message` | `Execution Error` |

The API gives no other explanation. Detect this signature in the client.

:::danger Silent failure
The overflow response looks like a success at the HTTP layer. A client that
checks only the status code accepts an empty result set. Always check `Count`
and `Message` together.
:::

## Safe pattern

Follow these steps in order.

1. Split the input list into groups of 50.
2. Send one POST per group.
3. Pause briefly between groups. A 300 ms pause is polite.
4. Check each response for the overflow signature.
5. Log the signature as a client defect. Do not retry it.
6. Join the results in input order.

## A production chunker

```python
import time

import requests

URL = "https://vpic.nhtsa.dot.gov/api/vehicles/DecodeVINValuesBatch/"
LIMIT = 50


def decode_many(vins, pause=0.3):
    results = []
    for start in range(0, len(vins), LIMIT):
        chunk = vins[start:start + LIMIT]
        response = requests.post(
            URL,
            data={"data": ";".join(chunk), "format": "json"},
            timeout=30,
        )
        response.raise_for_status()
        payload = response.json()
        if payload.get("Count") == 0 and "Execution Error" in str(payload.get("Message")):
            raise ValueError("batch overflow: chunk size must be 50 or less")
        results.extend(payload["Results"])
        time.sleep(pause)
    return results
```

## Choosing the output format

| Format | Use | Caution |
|---|---|---|
| `json` | Application code | The default is XML, so set it explicitly |
| `csv` | Spreadsheets | Bare carriage-return line endings |
| `xml` | Legacy pipelines | Verbose |

The CSV content type is `application/octet-stream`. Normalize the line endings
before parsing.

```javascript
const normalized = csvText.replace(/\r\n/g, "\n").replace(/\r/g, "\n");
```

## Throughput comparison

| Approach | Requests for 500 VINs |
|---|---|
| One GET per VIN | 500 |
| Batch of 50 | 10 |

Batching reduces the request count by a factor of 50. It also reduces the risk
of traffic control.

## Troubleshooting

| Symptom | Cause | Fix |
|---|---|---|
| `Count: 0`, "Execution Error" | More than 50 VINs | Reduce the chunk size |
| A CSV parser returns one row | Bare carriage returns | Normalize line endings first |
| Results in the wrong order | Parallel requests joined badly | Keep input order when joining |
| HTTP 404 | The trailing slash is missing | Use `DecodeVINValuesBatch/` |
| A browser preflight fails | A custom content type | Use form encoding, not JSON |

## Practice

1. Open the [batch console](https://5neha.github.io/vpic-api-docs/sections/batch-decode.html).
2. Keep the three sample VINs. Select **Run Batch**.
3. Read the per-chunk status strip.
4. Switch the format to `csv`. Run it again.
5. Paste 60 VINs. Observe the automatic split into two requests.

## Next step

Go to [Chapter 7](./07-error-codes.md). Read the error codes.