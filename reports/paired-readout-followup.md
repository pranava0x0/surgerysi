# PV17 follow-up design

After scoring the [first design](paired-readout-plan.md), both fits recovered every scan direction on the nominal split. Test whether the distance between strips matters when the missing interval exceeds half a light cycle.

Start fresh ring and inlet paths at 35200000 and 35210000 respectively. Keep the original signs and set both half-scans to 1.6 ticks. Use the same nominal light, step, distractor and delivery rules as the initial split. Retain four rows in each strip. Compare rows 4–7 and 48–51 against rows 0–3 and 52–55, counting from zero. Saturate every other row. Only the mask changes within each pair. These gaps span 41 or 49 row times between visible endpoints. The latter exceeds half a period, so the shortest increment should point in the wrong direction.

Use 96 paths per geometry. Repeat both target assignments and the original five methods and metrics. Report within-strip minus across-gap tracking accuracy and across-gap minus within-strip time error under each mask. Use the original paired bootstrap procedure with seed 1718. Show the first path at frame seven. No retuning.
