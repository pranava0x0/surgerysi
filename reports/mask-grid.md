# Pixel sampling changes measured endpoint motion

In five porcine sequences with binary infrared masks, moving the sampling grid changed the measured displacement of the foreground center. At eightfold reduction, taking one pixel per block gave a worst change of 47.59 native pixels. Using foreground counts as weights on a fixed grid gave a maximum change of 0.197 pixels. This comparison tests the label processing step alone.

[Original data](https://zenodo.org/records/20191078) · [Local plan and inspection amendment](mask-grid-plan.md) · [Per-sequence results and input digests](mask-grid.json) · [Reader and scorer](../research/mask_grid.py) · [Replay the separate phantom study](../docs/index.html#imaging/paired)

## What the labels measure

We computed the foreground center of each start and end mask in native coordinates. For each reduced pair we compared its end-minus-start vector with that from the native masks. Distances are Euclidean, in original pixels. A center summarizes all marked regions together. Identity swaps between individual regions can go undetected. No frames between endpoints, model predictions or human images enter this test.

For a reduction by s, the first method counts foreground pixels in each fixed s × s block. It places the count at the block center and calculates a weighted centroid. The second takes one pixel per block using each of the s² possible origins, always pairing the same origin at both ends. Sampling picks different subsets of foreground as the origin changes. We compare the fixed count grid with the median and worst change over sampling origins. These origins are dependent views of each mask. All origins retained some foreground at both ends.

| Session / clip | Prior PE1 pair | 4× count | 4× sample median / max | 8× count | 8× sample median / max |
|---|---|---:|---:|---:|---:|
| 01/03 | Yes | 0.011 | 3.46 / 6.96 | 0.031 | 14.52 / 34.49 |
| 03/04 | No | 0.002 | 1.77 / 3.07 | 0.014 | 2.99 / 7.01 |
| 03/06 | Yes | 0.003 | 0.67 / 1.43 | 0.009 | 2.13 / 6.54 |
| 04/05 | No | 0.056 | 3.88 / 8.91 | 0.197 | 15.90 / 47.59 |
| 07/04 | Yes | 0.007 | 2.06 / 3.31 | 0.049 | 4.34 / 8.64 |

The primary comparison covers four sessions. Independence by animal is unknown. Three pairs also appeared in the [earlier motion study](porcine-endpoint.md). The largest change occurred on 04/05, which that study omitted because the clip exceeded its video budget. We used just the endpoint images.

## The sixth pair

The strict binary check stopped on the end mask of 07/00. Its gray levels were 0, 254 and 255. The other eleven images had levels 0 and 255. After inspecting the levels, we analyzed 07/00 separately. Counting any nonzero pixel gave an eightfold maximum sampling change of 29.01 pixels and a count-grid change of 0.073 pixels. Counting only 255 gave 29.13 and 0.072 pixels. This sensitivity check cannot establish the intended label semantics.

## Source and replay

Schmidt and Karaoglu, [STIRC2025 v1.0.0](https://zenodo.org/records/20191078), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The [challenge paper](https://arxiv.org/html/2607.12939v1#S2) identifies in vivo porcine sessions 01, 03, 04 and 07. See also Schmidt, Mohareri, DiMaio and Salcudean, [Surgical Tattoos in Infrared](https://doi.org/10.1109/TMI.2024.3372828). We transformed left infrared-derived masks into aggregate measurements. No images are redistributed.

With Python 3.12, NumPy, Pillow and curl, run `python3 -B research/mask_grid.py --fetch-masks` to emit JSON. Each complete run uses 111,699 body bytes including the ZIP directory, checked ranges and twelve masks. The first partial run, diagnostic read and verified replay together used less than 1 MB of archive bodies. The [PE1 reader](../research/porcine_endpoint.py) verifies the pinned directory and individual member CRCs. We did not download the full archive. [Offline tests](../research/test_mask_grid.py) check the six previously used mask digests, palette policy, dense-grid arithmetic and empty origins.
