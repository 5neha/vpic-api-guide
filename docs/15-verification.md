---
sidebar_position: 15
title: Verification and changelog
description: How the facts in this guide were measured, and how they stay current.
---

# Verification and changelog

## How the facts were measured

The guide does not restate the official page. Every claim comes from a live
request.

| Step | Action |
|---|---|
| 1 | Send more than 60 requests to the live service at a slow pace |
| 2 | Record status, latency, count, and error code for each request |
| 3 | Test the documented failure paths, not only the happy path |
| 4 | Pull the error code list from variable 143 |
| 5 | Join the catalog, the pair identifiers, and the flat fields |
| 6 | Probe the rate behavior in stages, and stop at the first refusal |

![The published verification report](./img/15-verification.png)

*Thirty-five checks, each with status, latency, count, and error code.*

## Version stamp

| Item | Value |
|---|---|
| Upstream version | vPIC 4.10 |
| Upstream code change | 17 October 2026 |
| Audit date | 18 December 2026 |

## What stays current automatically

The reference site runs 35 checks every week in CI. It publishes the report and
updates the badge. One check expects HTTP 404 on a removed endpoint. If that
endpoint returns, the run fails and the docs are corrected.

The live sections need no refresh. They call the API on every click.

## What needs a manual refresh

The dictionary snapshot, the OpenAPI file, and this guide refresh each month, or
when NHTSA publishes release notes.

## Changelog

| Date | Change |
|---|---|
| 2026-12-18 | First publication. Twelve chapters and three appendices |
| 2026-12-18 | Verified against vPIC 4.10 |

## Report a change

Open an issue in the [guide repository](https://github.com/5neha/vpic-api-guide).
Include the request, the response, and the date.