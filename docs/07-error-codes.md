---
sidebar_position: 7
title: Read error codes
description: Parse the comma-joined ErrorCode string and triage all 15 official codes.
keywords: [ErrorCode, error handling, HTTP 200, triage]
---

import Media from '@site/src/components/Media';

# Read error codes

`ErrorCode` is a string, not a number. Several codes can arrive together.
Errors arrive with HTTP 200.

## Parse the string

Split the value on commas.

```javascript
const codes = String(result.ErrorCode || "0").split(",");
const clean = codes.length === 1 && codes[0] === "0";
```

A VIN with a bad check digit and an illegal letter returns `"1,400"`. An integer
parse loses the second code.

## Real examples

| Input VIN | `ErrorCode` | Reading |
|---|---|---|
| `1HGCM82633A004352` | `0` | Clean decode |
| `1HGCM82643A004352` | `1` | Check digit does not calculate |
| `1HGCM82633A00435O` | `1,400` | Bad check digit and an illegal letter |
| `1HGCM826` | `6,11` | Incomplete VIN and a bad year character |
| `5UXWX7C5*BA` with year | `6` | Incomplete VIN, expected |

![The error code table loaded from the live API](./img/07-error-codes.png)

*The list comes from variable 143. It is loaded live.*


<Media name="07-error-codes" kind="gif" caption="The list loads live from variable 143." />

## Triage table

| Code | Official meaning (short) | Action |
|---|---|---|
| 0 | Clean decode, check digit correct | Trust the result |
| 1 | Check digit does not calculate properly | Usually a non-US VIN. Still usable |
| 2 | VIN corrected, error in one position | Read `SuggestedVIN` |
| 3 | VIN corrected, check digit assumed correct | Read `SuggestedVIN` |
| 4 | One position corrected, several matches | Read `SuggestedVIN`. Do not treat as positive ID |
| 5 | Errors in several positions | Ask for the VIN again |
| 6 | Incomplete VIN | Supply `modelyear` |
| 7 | Manufacturer not registered for US sale | Regulatory context, not a parse failure |
| 8 | No detailed data available | Show "no data" |
| 9 | Glider warning | Regulatory context |
| 10 | Off-road vehicle warning | Regulatory context |
| 11 | Invalid model year character at position 10 | Check position 10 |
| 12 | Supplied year does not match position 10 | Compare the two years |
| 14 | Some characters not decodable | Read `ErrorText` |
| 400 | Invalid characters present | Fix the input first |

The exact official wording of all 15 codes is in the
[error codes section](https://5neha.github.io/vpic-api-docs/sections/error-codes.html).

## The authoritative source

Variable 143 holds the error code list. Load it directly.

```bash
curl "https://vpic.nhtsa.dot.gov/api/vehicles/GetVehicleVariableValuesList/143?format=json"
```

The response holds 15 entries. Each entry pairs a code with its official text.

## Companion fields

Read these fields together with the code.

| Field | Purpose |
|---|---|
| `ErrorText` | A human-readable explanation |
| `AdditionalErrorText` | Extra context |
| `PossibleValues` | Candidate values for an ambiguous position |
| `SuggestedVIN` | The corrected VIN. `!` marks the corrected position |

## A triage function

```javascript
function triage(record) {
  const codes = String(record.ErrorCode || "0").split(",");
  if (codes.includes("400")) return { action: "reject", reason: "illegal character" };
  if (codes.includes("5")) return { action: "ask-again", reason: "multiple errors" };
  if (codes.includes("4")) return { action: "review", reason: "ambiguous correction" };
  if (codes.includes("6")) return { action: "accept-partial", reason: "incomplete VIN" };
  if (codes.includes("1")) return { action: "accept", reason: "check digit mismatch" };
  return { action: "accept", reason: "clean" };
}
```

:::warning HTTP 200 is not success
The API returns HTTP 200 for application-level errors. Treat the status code as
transport information only. The decision belongs to `ErrorCode`.
:::

## Order of checks

Check the codes in this order. The first match wins.

1. `400` — the input is illegal. Nothing else matters.
2. `5` — too many errors to trust.
3. `4` — a correction needs review.
4. `6` — the VIN is incomplete but usable.
5. `1` — a check digit mismatch, usually acceptable.
6. `0` — clean.

## Practice

1. Open the [error codes section](https://5neha.github.io/vpic-api-docs/sections/error-codes.html).
2. Select **Load Error Codes (Live)**.
3. Compare the loaded list with the triage table above.
4. Decode `1HGCM82633A00435O` in the explorer. Observe two codes.

## Next step

Go to [Chapter 8](./08-data-dictionary.md). Build a data dictionary.