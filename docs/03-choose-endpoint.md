---
sidebar_position: 3
title: Choose the correct endpoint
description: A decision table for every common vPIC task, and the difference between name and identifier searches.
keywords: [endpoints, DecodeVin, DecodeVinValues, WMI, models]
---

import Media from '@site/src/components/Media';

# Choose the correct endpoint

The API has 26 endpoint forms. Most tasks need only one of them.

## Decision table

| Task | Endpoint | Method |
|---|---|---|
| One VIN, all fields in one object | `DecodeVinValues/{vin}` | GET |
| One VIN, variable and value pairs | `DecodeVin/{vin}` | GET |
| One VIN, extra variables, flat | `DecodeVinValuesExtended/{vin}` | GET |
| One VIN, extra variables, pairs | `DecodeVinExtended/{vin}` | GET |
| Many VINs at once | `DecodeVINValuesBatch/` | POST |
| Manufacturer from the first 3 characters | `DecodeWMI/{wmi}` | GET |
| All identifiers for a manufacturer | `GetWMIsForManufacturer/{name}` | GET |
| Manufacturer contact details | `GetManufacturerDetails/{nameOrId}` | GET |
| All makes | `GetAllMakes` | GET |
| Models for a make | `GetModelsForMakeId/{makeId}` | GET |
| Models for a make and year | `GetModelsForMakeIdYear/makeId/{id}/modelyear/{year}` | GET |
| Field meanings | `GetVehicleVariableList` | GET |
| Legal values for a field | `GetVehicleVariableValuesList/{id}` | GET |
| The error code list | `GetVehicleVariableValuesList/143` | GET |

## Flat form or pair form

Choose flat form for application code. Choose pair form for a data dictionary.

Flat form gives direct field access:

```javascript
const record = payload.Results[0];
const year = record.ModelYear;
```

Pair form gives the identifier and the name together:

```json
{
  "Variable": "Error Code",
  "VariableId": 143,
  "Value": "0",
  "ValueId": null
}
```

The same VIN returns 141 pairs in standard form and 145 pairs in extended form.

![The endpoint explorer with a list and one detail pane](./img/03-explorer.png)

*The explorer. Select an endpoint on the left. Set parameters on the right.*


<Media name="03-explorer" kind="gif" caption="Select an endpoint, run it, read the status strip." />

## Standard or extended

Extended decoding adds variables that the standard form omits. For the sample
VIN, the extended pair list holds four more entries.

Use extended form for driver-assistance fields. Use standard form for make,
model, and year.

## Use identifiers, not names

Name searches are fuzzy. Identifier searches are exact. This was measured on
18 December 2026.

| Request | Result |
|---|---|
| `GetModelsForMake/honda` | 362 models |
| `GetModelsForMakeId/474` | 361 models |

The name search matches more records. For precise work, use identifiers.

:::danger One documented endpoint is gone
`GetEquipmentPlantCodes` returns HTTP 404 in every documented form. The official
page still lists it. Do not build on it. The reference site tests this endpoint
weekly and expects the 404.
:::

## A stale official example

The official page shows `GetManufacturerDetails/989`. That identifier returns a
count of zero. Use `988` or a name instead.

## Paging and volume

| Endpoint | Behavior |
|---|---|
| `GetAllManufacturers` | 100 records per page. Add `?page=2` |
| `GetAllMakes` | All 12,488 makes in one response |
| `GetVehicleVariableList` | 145 variables in one response |

Cache the large lists. Do not fetch them on every page view.

## Practice

1. Open the [endpoint explorer](https://5neha.github.io/vpic-api-docs/sections/endpoint-explorer.html).
2. Select "Decode VIN (flat)". Keep the default VIN. Select **Run Live**.
3. Read the status strip. It shows HTTP, milliseconds, Count, and ErrorCode.
4. Switch between **Table** and **JSON**.
5. Select "Get Models for Make ID". Set the identifier to `474`. Run it.
6. Compare the count with "Get Models for Make" using `honda`.

## Next step

Go to [Chapter 4](./04-vin-check-digit.md). Learn the VIN structure.