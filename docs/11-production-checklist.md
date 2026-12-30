---
sidebar_position: 11
title: Production checklist
description: The sign-off list before a vPIC integration ships, with the reason for each item.
keywords: [production, checklist, quality, OpenAPI, Swagger]
---

import Media from '@site/src/components/Media';

# Production checklist

Use this list before release. Each item maps to a verified behavior.

## Request layer

- [ ] Every call sends `format=json`. The default is XML.
- [ ] Every call uses `https://`. Mixed content blocks `http://`.
- [ ] The client sends a descriptive `User-Agent`.
- [ ] Batch lists are chunked at 50 VINs.
- [ ] The batch path keeps its trailing slash.

## Response layer

- [ ] `ErrorCode` is parsed as a list, not an integer.
- [ ] The code list is shown to the user or logged.
- [ ] Empty fields render as "no data", never "not equipped".
- [ ] The client accepts `application/json` and `text/json`.
- [ ] The CSV reader tolerates bare carriage returns.
- [ ] Numeric strings are converted before arithmetic.

## Validation layer

- [ ] The check digit is validated before the call.
- [ ] `ErrorCode 1` alone does not reject a non-US VIN.
- [ ] `ErrorCode 400` rejects the input.
- [ ] Partial decodes are not treated as positive identification.
- [ ] `SuggestedVIN` corrections are reviewed, not auto-accepted.

## Operations layer

- [ ] Catalogs are cached with the plan in chapter 9.
- [ ] Transport errors and 5xx use backoff with jitter.
- [ ] `Retry-After` is honored.
- [ ] The batch overflow signature raises a client alert.
- [ ] HTTP 404 on a known route raises an upstream alert.
- [ ] Traffic stays below the measured ceiling with a margin.
- [ ] Long jobs resume from saved files.

![Swagger UI in dark mode with readable schemas](./img/11-swagger.png)

*The OpenAPI description, rendered and testable.*

## The machine-readable contract

The reference site publishes an OpenAPI 3.1 description. It covers 26 endpoint
forms, the batch POST body, and the error-code string pattern.

- [OpenAPI file](https://5neha.github.io/vpic-api-docs/openapi/vpic.yaml)
- [Swagger UI](https://5neha.github.io/vpic-api-docs/sections/swagger-ui.html)

Import the file into Postman, Insomnia, or a code generator.

## Sign-off

| Area | Owner | Status |
|---|---|---|
| Request layer | | |
| Response layer | | |
| Validation layer | | |
| Operations layer | | |

## Where each item comes from

Every item traces to a measured behavior in the
[HTTP errors and quirks section](https://5neha.github.io/vpic-api-docs/sections/http-errors-quirks.html).

<div className="vin-callout">
  <p><strong>Rule of thumb.</strong> If a behavior is not in the verification report, treat it as unverified. Test it before you depend on it.</p>
</div>

## Next step

Go to [Chapter 12](./12-faq.md). Read the FAQ and the troubleshooting table.