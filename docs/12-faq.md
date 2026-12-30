---
sidebar_position: 12
title: FAQ and troubleshooting
description: Short answers to common questions and a symptom-to-fix table.
keywords: [FAQ, troubleshooting, CORS, offline database, batch limit]
---

import Media from '@site/src/components/Media';

# FAQ and troubleshooting

## Is a key required?

No. There is no key, no sign-up, and no header.

## Is commercial use allowed?

The data is US Government public domain. Review NHTSA terms for formal cases.

## Do browser calls work?

Yes. CORS is open. The header is `Access-Control-Allow-Origin: *`. No proxy is
necessary. The preflight for the batch POST also succeeds.

## Is there an offline database?

Yes. NHTSA publishes standalone vPIC databases on the official API page. Use
them for bulk work without traffic concerns.

## How current is this guide?

The guide is verified against vPIC 4.10. The audit date is 18 December 2026.
The reference site re-verifies weekly in continuous integration.

## Why are so many fields empty?

Data completeness depends on the manufacturer submission. An empty field means
"no data on file". It does not mean the vehicle lacks the feature.

## How many VINs can one batch hold?

50. The 51st produces HTTP 200, `Count: 0`, and "Execution Error".

## Why does my CSV parser fail?

The CSV uses bare carriage-return line endings and an octet-stream content
type. Normalize the line endings, or use a tolerant parser.

## Why did a documented endpoint return 404?

`GetEquipmentPlantCodes` was removed upstream. The official page still lists
it. The reference site tests it weekly and expects the 404.

## Where are the live tests?

The [reference site](https://5neha.github.io/vpic-api-docs/) has an explorer,
a batch console, a dictionary loader, and smoke tests.

![The FAQ accordion expanded](./img/12-faq.png)

*The reference FAQ uses a click-to-expand accordion.*


<Media name="12-faq" kind="gif" caption="Expand all opens every answer." />

## Troubleshooting table

| Symptom | Likely cause | Fix |
|---|---|---|
| XML instead of JSON | `format` missing | Add `?format=json` |
| Success reported, wrong data | Only HTTP status was read | Parse `ErrorCode` |
| `Count: 0`, "Execution Error" | More than 50 VINs | Chunk at 50 |
| CSV parser returns one long row | Bare carriage returns | Normalize line endings |
| `KeyError` on a field name | Casing drift between endpoints | Normalize keys |
| HTTP 404 on a documented route | The route was removed upstream | Check the weekly report |
| HTTP 503 during a build | Transient upstream outage | Back off and re-run. The job resumes |
| Browser blocks the request | Mixed content | Use `https://` |
| A partial VIN gives several matches | Ambiguous pattern | Supply `modelyear`. Read `SuggestedVIN` |
| A number field fails arithmetic | The value is a string | Convert the type first |
| Two models counts differ | Name search is fuzzy | Use the identifier endpoint |
| A description renders as markup | Catalog descriptions contain HTML | Strip or sanitize it |

## Where to go next

- [Endpoint reference](https://5neha.github.io/vpic-api-docs/docs/reference.html)
- [Full data dictionary](https://5neha.github.io/vpic-api-docs/docs/data-dictionary-full.html)
- [Verification report](https://5neha.github.io/vpic-api-docs/reports/endpoint-verification.html)
- [Glossary](./13-glossary.md)
- [Quick reference](./14-quick-reference.md)