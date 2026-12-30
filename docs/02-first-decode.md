---
sidebar_position: 2
title: First decode in 60 seconds
description: Make one successful vPIC request, read the response, and avoid three common mistakes.
keywords: [VIN decode, curl, JSON, ErrorCode, format]
---

# First decode in 60 seconds

## Before you start

You need a terminal or a browser. You need no account and no key.

## Step 1: Send one request

Run this command in a terminal.

```bash
curl "https://vpic.nhtsa.dot.gov/api/vehicles/DecodeVinValues/1HGCM82633A004352?format=json"
```

The request uses GET. It has no body and no headers.

## Step 2: Read the envelope

Every JSON response uses the same wrapper. The example below is shortened. The
real response holds 154 fields inside `Results`.

```json
{
  "Count": 1,
  "Message": "Results returned successfully...",
  "Results": [
    {
      "VIN": "1HGCM82633A004352",
      "Make": "HONDA",
      "Model": "Accord",
      "ModelYear": "2003",
      "BodyClass": "Coupe",
      "Doors": "2",
      "ErrorCode": "0",
      "ErrorText": ""
    }
  ]
}
```

| Part | Meaning |
|---|---|
| `Count` | The number of result records |
| `Message` | A human-readable status. The wording varies by endpoint |
| `SearchCriteria` | What the server searched for |
| `Results` | An array. Flat decoding returns one object |

:::tip Every value is a string
`Doors` is `"2"`, not `2`. `ModelYear` is `"2003"`, not `2003`. Convert the type
in your own code before you do arithmetic.
:::

## Step 3: Try it in the browser

Open this address:
[DecodeVinValues example](https://vpic.nhtsa.dot.gov/api/vehicles/DecodeVinValues/1HGCM82633A004352?format=json)

The browser shows the JSON directly. No tool is necessary.

![The JSON response in a browser](./img/02-first-decode.png)

*The same request in a browser. The envelope and the first fields are visible.*

## Step 4: Check the error code

`ErrorCode` is `"0"`. The decode is clean. The check digit is correct.

A non-zero code does not always mean a failure. Chapter 7 explains all 15 codes.

## Three rules that prevent most first-day failures

1. Always send `format=json`. The server default is XML.
2. Read `ErrorCode`, not only the HTTP status. Errors arrive with HTTP 200.
3. An empty string means "no data". It does not mean "feature absent".

## Common first-day problems

| Symptom | Cause | Fix |
|---|---|---|
| The response is XML | The `format` parameter is missing | Add `?format=json` |
| The client reports success, but the data is wrong | The client read only HTTP 200 | Read `ErrorCode` |
| Many fields are empty | The manufacturer supplied no data | Show "no data", not "not equipped" |
| The browser blocks the call | The page used `http://` | Use `https://` only |
| A number field fails arithmetic | The value is a string | Convert the type first |

## A minimal client

This JavaScript function decodes one VIN and reports the outcome.

```javascript
const BASE = "https://vpic.nhtsa.dot.gov/api/vehicles";

async function decodeVin(vin) {
  const url = BASE + "/DecodeVinValues/" + encodeURIComponent(vin) + "?format=json";
  const started = performance.now();
  const response = await fetch(url);
  const payload = await response.json();
  const record = payload.Results[0];
  const codes = String(record.ErrorCode || "0").split(",");
  return {
    ms: Math.round(performance.now() - started),
    http: response.status,
    clean: codes.length === 1 && codes[0] === "0",
    codes: codes,
    make: record.Make,
    model: record.Model,
    year: record.ModelYear
  };
}
```

## Practice

1. Run the curl command.
2. Find `Count`, `Message`, and `Results`.
3. Find `ErrorCode`. Confirm it is `"0"`.
4. Remove `?format=json`. Run the command again. Observe the XML.
5. Open the [endpoint explorer](https://5neha.github.io/vpic-api-docs/sections/endpoint-explorer.html) and repeat the call there.

## Next step

Go to [Chapter 3](./03-choose-endpoint.md). Choose the correct endpoint.