# Miribeth Bristol prototype

This folder contains the renter-facing demo, an exploratory ward analysis, and the proposed promotion roadmap for the Bristol pilot.

## Run the demos

Open each HTML file in a browser. For local HTTP access, run this command in this folder and open http://localhost:8000/website/:

```sh
python -m http.server 8000
```

| File | What it contains |
| --- | --- |
| [website/index.html](website/index.html) | Rental search for 24 illustrative homes, filters, satellite map, saved homes, and the HomeStep example and calculator. Photos and satellite imagery use online sources. Demo profiles and saved homes use browser storage. |
| [analysis/index.html](analysis/index.html) | Preliminary ward scores, adjustable weights, CSV export, and a ward map that accepts Bristol City Council's GeoJSON. |
| [campaign/promotion-roadmap.html](campaign/promotion-roadmap.html) | Proposed promotion channels, audience segments, campaign messages, and conversion measures. |

## Reproduce the preliminary ranking

Open the analysis dashboard, leave the purchase-price weight at 55% and the private-renter-share weight at 45%, then use the CSV export. For the map, use the dashboard's link to the Bristol ward boundaries and load the downloaded GeoJSON. The dashboard recalculates rankings from embedded aggregate data. The source notes and scoring formula are in the dashboard.

The analysis uses historical median sale prices and Census 2021 private-renting household counts. Four wards lack a verified price in the snapshot and are excluded from scoring. Renter counts describe all private-renting households. Deposit-saving intent and the proposed campaign segments still need validation. The demo listings, prices, and availability are illustrative.

## Team submission files

Add your team's raw-data pipeline and its run instructions, source and licence register, final ranked areas and renter segments, finished campaign assets with AI tool and prompt notes, and three-minute pitch slides alongside this folder in the repository.

