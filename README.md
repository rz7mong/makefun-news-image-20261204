# Friday 4 December 2026 — The Day in Full

[![news-image-20261204](https://make.fun/badge/news-image-20261204.svg)](https://make.fun/bounty/news-image-20261204)
[![rank](https://make.fun/badge/news-image-20261204/rz7mong/makefun-news-image-20261204/rank.svg)](https://make.fun/bounty/news-image-20261204)
[![reward](https://make.fun/badge/news-image-20261204/rz7mong/makefun-news-image-20261204/reward.svg)](https://make.fun/bounty/news-image-20261204)

A single 1024×1024 newspaper-style image covering **Friday 4 December
2026** (UTC), built after the full day ended: **34 verified stories**
(3 leads + 12 smalls + 19 ALSO), 6 real results as stats, a world map
with verified on-land pins, a five-moment timeline, and a DATE CHECK
box with an explicit claim and a "Not yet" section.

Every story is tagged **R** (reported by 2+ independent outlets) or
**C** (one source so far); the legend is in the masthead. Non-outcome
stories (previews, schedules, forecasts): **0 of 34**.

## Headlines

- **Jobs shock: payrolls fall 6,000.** US nonfarm payrolls fell 6,000
  in November against +90,000 expected; unemployment eased to 4.0%.
- **Duterte takes the stand.** Vice President Sara Duterte testified
  at her Senate impeachment trial in Manila.
- **F-16 down near Hormuz; pilot saved by drone boat.** A US F-16 went
  down near the Strait of Hormuz; the pilot was rescued by a US
  unmanned vessel, then by Air Force combat rescue.

## How it is built

- `gen_image.py` — draws `entry.png` with PIL from the story data in
  the same file. Run it twice: both runs are byte-identical.
- `land_data.py` — coastline polygons (Natural Earth 110m land,
  simplified to 0.5°), used for the map and for the on-land pin check.
- `assets/lead1.png`, `assets/lead2.png`, `assets/lead3.png` —
  flat-vector lead illustrations, drawn with PIL shapes, no text.
- `main.py` — stdlib only: copies the pre-rendered `entry.png` to
  `/output/entry.png`. It imports neither PIL nor any sibling module.

## Reproduce

```sh
python3 gen_image.py   # writes entry.png (1024x1024, <= 1 MiB)
python3 main.py        # copies entry.png to /output/entry.png
```

## License

MIT — see [LICENSE](LICENSE).
