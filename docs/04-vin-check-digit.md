---
sidebar_position: 4
title: VIN structure and the check digit
description: The 17 VIN positions, the transliteration table, and the modulo 11 calculation with a worked example.
keywords: [VIN, check digit, WMI, VDS, ISO 3779, 49 CFR 565]
---

import Media from '@site/src/components/Media';

# VIN structure and the check digit

A VIN has 17 characters. The letters I, O, and Q are not legal in any position.

## The positions

| Position | Name | Meaning |
|---|---|---|
| 1–3 | WMI | World Manufacturer Identifier |
| 4–8 | VDS | Vehicle Descriptor Section |
| 9 | Check digit | A calculated control character |
| 10 | Model year | A year code |
| 11 | Plant | The assembly plant code |
| 12–17 | Serial | The production serial number |

Positions 10 to 17 form the Vehicle Identifier Section (VIS).

## Why the check digit matters

The check digit finds typing errors. Validate it before you call the API. This
saves a request and gives a better error message.

## The calculation

Follow these steps in order.

1. Transliterate each letter to a digit. Use the table below.
2. Multiply each of the 17 values by its position weight.
3. Add the 17 products.
4. Divide the sum by 11. Keep the remainder.
5. If the remainder is 10, the check digit is `X`. Otherwise it is the remainder.
6. Compare the result with position 9.

## Transliteration table

| Letter | Value | Letter | Value | Letter | Value |
|---|---|---|---|---|---|
| A | 1 | J | 1 | S | 2 |
| B | 2 | K | 2 | T | 3 |
| C | 3 | L | 3 | U | 4 |
| D | 4 | M | 4 | V | 5 |
| E | 5 | N | 5 | W | 6 |
| F | 6 | P | 7 | X | 7 |
| G | 7 | R | 9 | Y | 8 |
| H | 8 | | | Z | 9 |

Digits keep their own value. I, O, and Q have no value.

## The weights

```text
8 7 6 5 4 3 2 10 0 9 8 7 6 5 4 3 2
```

Position 9 has weight 0. The check digit does not weight itself.

## Worked example

The VIN is `1HGCM82633A004352`.

1. Position 9 holds `3`.
2. The weighted sum divides by 11 with remainder 3.
3. The computed check digit is `3`.
4. The computed value equals position 9. The VIN is valid.

Now change position 9 to `4`. The VIN becomes `1HGCM82643A004352`. The API
returns `ErrorCode 1`. The vehicle still decodes.

![The check digit validator showing a valid result](./img/04-check-digit.png)

*The validator runs the calculation in the browser.*


<Media name="04-check-digit" kind="gif" caption="The validator computes position 9 in the browser." />

## A complete validator

```javascript
const TRANSLIT = {
  A: 1, B: 2, C: 3, D: 4, E: 5, F: 6, G: 7, H: 8,
  J: 1, K: 2, L: 3, M: 4, N: 5, P: 7, R: 9,
  S: 2, T: 3, U: 4, V: 5, W: 6, X: 7, Y: 8, Z: 9
};
const WEIGHTS = [8, 7, 6, 5, 4, 3, 2, 10, 0, 9, 8, 7, 6, 5, 4, 3, 2];

function checkDigit(vin) {
  const value = String(vin).toUpperCase().trim();
  if (!/^[A-HJ-NPR-Z0-9]{17}$/.test(value)) {
    return { valid: false, reason: "length or illegal character" };
  }
  let sum = 0;
  for (let i = 0; i < 17; i += 1) {
    const char = value[i];
    const digit = /[0-9]/.test(char) ? Number(char) : TRANSLIT[char];
    sum += digit * WEIGHTS[i];
  }
  const remainder = sum % 11;
  const expected = remainder === 10 ? "X" : String(remainder);
  return { valid: expected === value[8], expected: expected, actual: value[8] };
}
```

:::warning Do not reject on code 1 alone
The check digit is a North American requirement. Many European and Asian VINs
do not satisfy it. For these VINs, `ErrorCode 1` is information, not a failure.
Reject the input on `ErrorCode 400`, which means an illegal character.
:::

## Two different failures

| Input problem | `ErrorCode` | Correct response |
|---|---|---|
| Position 9 is wrong | `1` | Accept. Warn the user |
| The VIN contains `I`, `O`, or `Q` | `400` | Reject. Ask for the VIN again |
| Both problems together | `1,400` | Reject. Fix the illegal character first |

## Practice

1. Open the [check digit validator](https://5neha.github.io/vpic-api-docs/sections/vin-check-digit.html).
2. Enter a known VIN. Select **Validate Check Digit**.
3. Change position 9. Validate again.
4. Replace one character with the letter `O`. Observe the illegal-character message.

## Next step

Go to [Chapter 5](./05-partial-vins.md). Decode a partial VIN.