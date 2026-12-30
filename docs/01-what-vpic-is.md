---
slug: /
sidebar_position: 1
title: What vPIC is
description: What the NHTSA vPIC Vehicle API does, what it does not do, and where to test it.
keywords: [NHTSA, vPIC, VIN, vehicle API, free API]
---

# What vPIC is

The Vehicle Product Information Catalog (vPIC) is a database. The National
Highway Traffic Safety Administration (NHTSA) runs it. Manufacturers submit
vehicle data to it under 49 CFR Part 565. The API reads that database.

The API decodes a Vehicle Identification Number (VIN). It returns vehicle data.
The data includes make, model, model year, body class, engine, and assembly
plant. It also includes safety equipment, when the manufacturer supplied it.

<div className="vin-metrics">
  <div className="vin-metric"><b>145</b><span>Catalog variables</span></div>
  <div className="vin-metric"><b>154</b><span>Flat-decode fields</span></div>
  <div className="vin-metric"><b>15</b><span>Error codes</span></div>
  <div className="vin-metric"><b>50</b><span>VINs per batch</span></div>
</div>

![The documentation hub with sixteen section cards](./img/01-hub.png)

*The reference site. Each card opens one section with live tests.*

## What the API costs

The API is free. It needs no key. It needs no sign-up. It needs no special
header. There is no published quota.

## What vPIC is not

| It is not | Use instead |
|---|---|
| A recall database | The separate NHTSA Recalls API |
| A price or valuation service | A commercial valuation product |
| A guarantee of complete data | Nothing. Accept the gaps and label them |
| A real-time production tracker | Manufacturer submissions, which lag |

:::warning Empty does not mean absent
An empty field means "no data on file". It does not mean "feature absent".
NHTSA states this in the response message itself. Render empty values honestly.
:::

## Two response shapes

The API returns the same vehicle in two shapes. Choose the shape before you
write code.

| Shape | Endpoint | Result |
|---|---|---|
| Flat | `DecodeVinValues` | One object with 154 named fields |
| Pair | `DecodeVin` | A list of variable and value pairs with identifiers |

Flat form suits application code. Pair form suits a data dictionary.

## The base address

Every endpoint starts with this address:

`https://vpic.nhtsa.dot.gov/api/vehicles`

Always add `?format=json`. The default format is XML.

## Authentication and browser access

There is no authentication. Cross-Origin Resource Sharing (CORS) is open. The
response carries `Access-Control-Allow-Origin: *`. A browser can call the API
directly. No proxy is necessary.

Use `https://` only. The `http://` address redirects, and a secure page blocks
the insecure request before the redirect happens.

## Where to test

The official one-page reference is at
[vpic.nhtsa.dot.gov/api](https://vpic.nhtsa.dot.gov/api/).

The verified reference with live tests is at the
[API documentation site](https://5neha.github.io/vpic-api-docs/).

## Version stamp

| Item | Value |
|---|---|
| Upstream version | vPIC 4.10 |
| Upstream code change | 17 October 2026 |
| Audit date | 18 December 2026 |

Every number in this guide comes from a live request on the audit date.

## How to read this guide

Chapters 1 to 5 teach the basics. Chapters 6 to 10 teach production patterns.
Chapters 11 to 15 are checklists and reference material.

Each chapter ends with a link to the next one. Each chapter links to a live
tool on the reference site.

## Next step

Go to [Chapter 2](./02-first-decode.md). Make the first call.