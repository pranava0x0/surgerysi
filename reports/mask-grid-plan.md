# MG1 · Endpoint label sampling

Local design before reading the selected images for this comparison. Using the PE1 range reader and its pinned directory, take both left binary endpoint masks from every sequence in STIRC2025 porcine sessions 01, 03, 04 and 07. Exclude ex vivo sessions, video and other modalities. Use a 1 MB body budget. Verify PNG geometry and binary levels. Report missing foreground explicitly. No fitted parameters. Prior PE1 results for three clips were known. Identify previously unused sequences separately.

For each pair measure the change in the end-minus-start foreground centroid vector when reducing both masks by 4 or 8 in each dimension. Compare block mass at the block center against every fixed decimation origin shared by both endpoints. Return Euclidean change in native pixels. Count empty samples separately. Report each sequence's median and maximum over callable origins and the worst case across sequences. Use labels only. This is not a point identity or tracking accuracy measure.

## Mask inspection amendment

The strict binary check stopped on the last mask of 07/00. A diagnostic read showed levels 0, 254 and 255 there and only 0 and 255 in the other eleven images. This was inspected before reading the grid results. Keep the five strictly binary pairs as the primary analysis. Separately show 07/00 using both nonzero and exact-white foreground. Fail on any other palette. These checks concern foreground membership only.
