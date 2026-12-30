---
sidebar_position: 9
title: Rate limits and caching
description: The measured rate behavior, the probe method, and a caching plan.
keywords: [rate limit, caching, probe, etiquette, User-Agent]
---

# Rate limits and caching

NHTSA publishes no rate numbers. The official page describes traffic control in
one sentence. The responses carry no rate-limit headers.

Therefore the limits must be measured. A measured limit is an observation, not
a contract.

## The probe method

The reference site runs a staged probe. The probe is polite and single-pass.

| Setting | Value |
|---|---|
| Stages | 1, 2, 4, 8, 12 requests per second |
| Requests per stage | 10 |
| Cooldown between stages | 20 seconds |
| Hard ceiling | 12 requests per second |
| Stop condition | The first 403, 429, or 503 |
| Total requests | 50 or fewer |

The probe honors `Retry-After` when the header is present. It writes a dated
report.

![The rate limit section with the measured stage table](./img/09-rate-limits.png)

*The published probe result, with its date.*

## Preliminary observation

On 18 December 2026, a burst of 10 requests at about 5 requests per second
returned all HTTP 200. The median latency was about 300 ms. No throttling
header appeared.

Read the current measured value in the
[rate limits section](https://5neha.github.io/vpic-api-docs/sections/rate-limits.html).

:::warning Observed, not contractual
A federal service owes no stability guarantee. Keep a margin below any measured
ceiling. Re-probe after upstream release notes, not on a fixed timer.
:::

## Client etiquette

- Batch instead of looping. One POST of 50 VINs replaces 50 GETs.
- Cache catalogs. They change rarely.
- Keep interactive traffic under about 5 requests per second per client.
- Send a descriptive `User-Agent`.
- Pause between bulk requests. A 300 ms pause is a reasonable start.

## Caching plan

| Data | Suggested refresh | Reason |
|---|---|---|
| Variable catalog | Monthly | Changes with upstream releases |
| Lookup value lists | Monthly | Rarely change |
| Makes and models | Weekly | New models appear |
| Manufacturer list | Weekly | Registrations change |
| A single VIN decode | 24 hours or longer | The VIN does not change |
| Error code list | Monthly | Stable |

## A simple cache layer

```javascript
const cache = new Map();

async function cachedJson(url, ttlMs) {
  const hit = cache.get(url);
  const now = Date.now();
  if (hit && now - hit.at < ttlMs) return hit.value;
  const response = await fetch(url);
  const value = await response.json();
  cache.set(url, { at: now, value: value });
  return value;
}
```

## Reduce the request count first

| Task | Naive | Better |
|---|---|---|
| Decode 500 VINs | 500 GETs | 10 batch POSTs |
| Show model names | One call per page view | One cached catalog |
| Explain a field | One call per field | One cached dictionary |

## Identify your client

Set a `User-Agent` that names the project. It helps the operator understand
traffic, and it helps you during an incident.

```python
session.headers["User-Agent"] = "vpic-guide-example/1.0"
```

## Next step

Go to [Chapter 10](./10-retries.md). Handle failures correctly.