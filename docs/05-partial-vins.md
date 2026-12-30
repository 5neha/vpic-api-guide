---
sidebar_position: 5
title: Partial VINs and model year
description: Decode an incomplete VIN with a pattern and the modelyear parameter, and read SuggestedVIN.
keywords: [partial VIN, modelyear, SuggestedVIN, ErrorCode 6]
---

# Partial VINs and model year

A full VIN is not always available. The API accepts a partial pattern.

## The pattern syntax

Use an asterisk for unknown characters. Keep the known characters in place.

Example pattern: `5UXWX7C5*BA`

The asterisk stands for unknown positions. Keep the known characters in their
correct positions.

## Step 1: Send the request with a year

Supply the model year. The year resolves ambiguity.

```bash
curl "https://vpic.nhtsa.dot.gov/api/vehicles/DecodeVinValues/5UXWX7C5*BA?format=json&modelyear=2011"
```

The response identifies a 2011 BMW X3.

![A partial VIN decoded with a model year](./img/05-partial-vin.png)

*A partial pattern returns usable data with ErrorCode 6.*

## Step 2: Read the error code

`ErrorCode 6` means "Incomplete VIN". This is expected. It is not a failure.

| Code | Meaning for a partial VIN | Action |
|---|---|---|
| 6 | Incomplete VIN | Accept the data. Note the gap |
| 4 | One position corrected, several matches | Read `SuggestedVIN` |
| 11 | Invalid model year character at position 10 | Check position 10 |
| 12 | Supplied year does not match position 10 | Compare the two years |

## Step 3: Read SuggestedVIN

When the API corrects a position, it fills `SuggestedVIN`. An exclamation mark
marks the corrected position.

Follow these steps.

1. Read `ErrorCode`. Look for code 4.
2. Read `SuggestedVIN`.
3. Find the `!` character.
4. Compare that position with the input.
5. Decide whether to accept the correction.

## Step 4: Read the companion fields

| Field | Purpose |
|---|---|
| `ErrorText` | A human-readable explanation |
| `AdditionalErrorText` | Extra context about the decode |
| `PossibleValues` | Candidate values for an ambiguous position |

## Two different model year parameters

The API uses the name twice. The meanings differ.

| Location | Purpose |
|---|---|
| `?modelyear=2011` on a decode | Helps decode a partial VIN |
| `/modelyear/2015` in a model catalog path | Filters the model list |

Do not confuse them.

:::danger A partial decode is not an identification
A partial VIN can match more than one vehicle. Code 4 reports multiple matches.
Do not treat a partial decode as a positive identification of one vehicle.
:::

## A safe partial-decode flow

```javascript
async function decodePartial(pattern, year) {
  const url = "https://vpic.nhtsa.dot.gov/api/vehicles/DecodeVinValues/" +
    encodeURIComponent(pattern) + "?format=json&modelyear=" + year;
  const payload = await (await fetch(url)).json();
  const record = payload.Results[0];
  const codes = String(record.ErrorCode || "0").split(",");
  return {
    incomplete: codes.includes("6"),
    ambiguous: codes.includes("4"),
    suggested: record.SuggestedVIN || null,
    possible: record.PossibleValues || null,
    record: record
  };
}
```

## When to use a partial decode

| Situation | Suitable |
|---|---|
| A damaged VIN plate with two unreadable characters | Yes, with the year |
| A user typed 15 of 17 characters | Yes, with a warning |
| A legal identification of one vehicle | No |
| An insurance or title record | No |

## Practice

1. Open the [endpoint explorer](https://5neha.github.io/vpic-api-docs/sections/endpoint-explorer.html).
2. Select "Decode VIN (flat)".
3. Set the VIN to `5UXWX7C5*BA`. Set `modelyear` to `2011`.
4. Run it. Read `ErrorCode` and `ModelYear`.
5. Remove the year. Run it again. Compare the result.

## Next step

Go to [Chapter 6](./06-batch-pipelines.md). Decode many VINs at once.