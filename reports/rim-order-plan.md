# Relative depth after shared bias

Exploratory follow-up to the failed shared-shift condition. Freeze the learned selector. Generate 32 fresh layouts per scene from seeds 814000 and 824000. Compare 16 disjoint pairs per layout. For the ring pair the first eight points of each half with points a quarter turn ahead. For the inlets compare corresponding angular positions across the two rims.

Score clear, uniform +3 px shared bias, double band, weak texture and a spatially varying shared bias. The last adds the rounded horizontal distance from column 56 divided by ten, bounded to ±3 px, to the disparity used for projection. Use the original surface for depth and frontmost ordering. Both targets receive the same bias.

Count correct supported strict orders, supported wrong orders (including true ties called ordered), unsupported calls and abstentions. Compare ordering the first-view patch estimates, using both selected estimates, and requiring absolute disparity difference above two pixels with both estimates selected. All rules withhold estimated ties. Two one-pixel errors cannot reverse a gap larger than two under constant additive bias if both matches are supported and within tolerance of the apparent shifts. Neither assumption is guaranteed.

For the margin rule under uniform bias seek at least 25% supported correct orders over all pairs and at most 5% wrong or unsupported among calls, separately per scene. Count no calls as failure. Keep all controls regardless of outcome. These are paired simulations, without physical scale.
