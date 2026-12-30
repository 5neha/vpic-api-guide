---
sidebar_position: 14
title: Quick reference
description: The base address, the rules, the endpoint table, and the limits on one page.
---

import Media from '@site/src/components/Media';

# Quick reference

Print this page. It holds the facts needed for daily work.

![The endpoint reference filtered to batch rows](./img/14-quick-reference.png)

*The reference page filters as you type. Here it shows the batch endpoints.*

<Media name="14-quick-reference" kind="gif" caption="The reference table filters as you type." />

## Base address

`https://vpic.nhtsa.dot.gov/api/vehicles`

## Four rules

1. Always send `format=json`. The default is XML.
2. Read `ErrorCode`, not only the HTTP status.
3. An empty field means "no data", not "feature absent".
4. A batch holds a maximum of 50 VINs.

## Endpoints

| Task | Endpoint |
|---|---|
| Decode one VIN, flat | `DecodeVinValues/{vin}` |
| Decode one VIN, pairs | `DecodeVin/{vin}` |
| Decode with extra variables | `DecodeVinValuesExtended/{vin}` |
| Decode many VINs | `DecodeVINValuesBatch/` (POST) |
| Decode a WMI | `DecodeWMI/{wmi}` |
| Models for a make | `GetModelsForMakeId/{makeId}` |
| Variable catalog | `GetVehicleVariableList` |
| Legal values for a variable | `GetVehicleVariableValuesList/{id}` |
| Error code list | `GetVehicleVariableValuesList/143` |

## Batch body

`data=VIN1;VIN2,YYYY;VIN3&format=json`

## Error triage

| Code | Action |
|---|---|
| 0 | Trust the result |
| 1 | Usually a non-US VIN. Still usable |
| 4 | Read `SuggestedVIN` |
| 6 | Supply `modelyear` |
| 400 | Fix the input. An illegal character is present |

## Limits

| Item | Value |
|---|---|
| VINs per batch | 50 |
| Manufacturers per page | 100 |
| Catalog variables | 145 |
| Flat-decode fields | 154 |
| Lookup variables | 81 |
| Error codes | 15 |
| Published rate limit | None. See the measured probe |

## Live tools

- [Endpoint explorer](https://5neha.github.io/vpic-api-docs/sections/endpoint-explorer.html)
- [Batch console](https://5neha.github.io/vpic-api-docs/sections/batch-decode.html)
- [Data dictionary](https://5neha.github.io/vpic-api-docs/sections/data-dictionary.html)
- [Smoke tests](https://5neha.github.io/vpic-api-docs/sections/smoke-tests.html)