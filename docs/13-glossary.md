---
sidebar_position: 13
title: Glossary
description: The terms used in this guide and in the vPIC API responses.
---

# Glossary

| Term | Meaning |
|---|---|
| VIN | Vehicle Identification Number. 17 characters. The letters I, O, and Q are illegal |
| WMI | World Manufacturer Identifier. VIN positions 1 to 3 |
| VDS | Vehicle Descriptor Section. VIN positions 4 to 8 |
| VIS | Vehicle Identifier Section. VIN positions 10 to 17 |
| Check digit | VIN position 9. A weighted modulo 11 control character |
| vPIC | Vehicle Product Information Catalog. The NHTSA database behind the API |
| 565 submittal | A manufacturer data submission under 49 CFR Part 565 |
| Glider | A chassis and cab without a certified powertrain. Not a motor vehicle. Error code 9 |
| Flat form | One object with 154 named fields. Endpoint `DecodeVinValues` |
| Pair form | A list of variable and value pairs with identifiers. Endpoint `DecodeVin` |
| Lookup variable | A variable with a fixed list of legal values. 81 of the 145 catalog variables |
| SuggestedVIN | The corrected VIN proposed by the API. The `!` character marks the corrected position |
| Execution Error | The batch overflow signature. HTTP 200 with a count of zero |
| Envelope | The response wrapper. It holds `Count`, `Message`, and `Results` |
| CORS | Cross-Origin Resource Sharing. It lets a browser call the API directly |
| CI | Continuous integration. The weekly job that re-verifies the reference site |

![The glossary table on the reference site](./img/13-glossary.png)

*Every term used in the guide, defined in one table.*

## Related pages

- [Quick reference](./14-quick-reference.md) collects the rules on one page.
- [Verification page](./15-verification.md) explains how the facts were measured.