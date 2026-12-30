---
sidebar_position: 8
title: The data dictionary workflow
description: Reconcile the catalog, the pair identifiers, and the flat fields into one dictionary.
keywords: [data dictionary, variables, lookup, normalization]
---

import Media from '@site/src/components/Media';

# The data dictionary workflow

The API describes its own fields in three places. The three views do not match.

## The three views

| View | Source | Count |
|---|---|---|
| Catalog | `GetVehicleVariableList` | 145 variables |
| Pair identifiers | `DecodeVin` | 141 pairs for the sample VIN |
| Flat fields | `DecodeVinValues` | 154 fields |

The catalog alone is incomplete. Meta-fields such as Suggested VIN and Error
Text use identifiers that the catalog numbering only partly explains.

## The naming problem

Flat keys drop spaces. The catalog keeps them.

| Catalog name | Flat key |
|---|---|
| Model Year | `ModelYear` |
| Make ID | `MakeID` |
| Error Text | `ErrorText` |
| Suggested VIN | `SuggestedVIN` |

A direct join on the raw name fails. Normalize the name first.

## Reconciliation steps

Follow these steps in order.

1. Fetch `GetVehicleVariableList`. Store the catalog.
2. Fetch a pair-form decode for one sample VIN. Store the identifiers.
3. Fetch a flat decode for the same VIN. Store the field names.
4. Normalize every name. Remove non-alphanumeric characters. Lowercase the result.
5. Join the three views on the normalized name.
6. Record fields that appear in only one view. Mark the source.
7. Write the joined result to JSON and CSV.

The normalization rule in Python:

```python
import re


def norm(name):
    return re.sub(r"[^a-z0-9]", "", str(name).lower())
```

![The data dictionary loaded live with a filter](./img/08-dictionary.png)

*The live loader. The count badge shows the current catalog size.*


<Media name="08-dictionary" kind="webm" caption="Load the catalog, then filter it to battery variables." />

## Lookup values

81 of the 145 variables are lookups. A lookup has a fixed list of legal values.

Follow these steps to collect them.

1. Filter the catalog on `DataType` equal to `lookup`.
2. For each variable, call `GetVehicleVariableValuesList/{id}`.
3. Save each list to its own file.
4. Pause between calls. A 0.7 second pause is polite.
5. Cache the files. Lookup lists change rarely.

```bash
curl "https://vpic.nhtsa.dot.gov/api/vehicles/GetVehicleVariableValuesList/2?format=json"
```

:::tip Casing differs between the two lists
The catalog uses `ID`. The value list uses `Id`. Normalize the keys before you
join them.
:::

## Data types

| Type | Meaning |
|---|---|
| `string` | Text |
| `int` | Whole number, returned as a string |
| `decimal` | Fractional number, returned as a string |
| `lookup` | A value from a fixed list |

## Empty value semantics

| Value | Meaning |
|---|---|
| `""` | No data on file |
| `"Not Applicable"` | Explicitly not applicable |
| `null` | The field is absent in this response form |

Never render an empty field as "not equipped".

## Descriptions contain HTML

Catalog descriptions include markup such as paragraph tags. Strip the tags
before display, or sanitize the HTML. Never inject the raw string into a page.

```python
def strip_html(text):
    return re.sub(r"<[^>]+>", "", str(text or "")).strip()
```

## Ready-made artifacts

The reference site publishes the joined dictionary:
[CSV](https://5neha.github.io/vpic-api-docs/data/variables.csv) and
[JSON](https://5neha.github.io/vpic-api-docs/data/variables.json).

The full generated table is at the
[data dictionary page](https://5neha.github.io/vpic-api-docs/docs/data-dictionary-full.html).

## Practice

1. Open the [data dictionary section](https://5neha.github.io/vpic-api-docs/sections/data-dictionary.html).
2. Select **Load Variables (Live)**. Read the count badge.
3. Filter on `battery`. Observe the lookup variables.
4. Download the CSV. Compare the column names with the flat decode.

## Next step

Go to [Chapter 9](./09-rate-limits.md). Learn the rate behavior.