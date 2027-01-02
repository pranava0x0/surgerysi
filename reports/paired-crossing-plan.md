# PV25 design before scoring

[PV24](paired-attribution.md) coupled tracking and switch timing with a fixed brighter copy. [PV4](paired-order.md) tested unmatched identities with reordered images. Here two marks can exchange sides during a complete gap. Test separate identity tags when motion observations alone are identical in crossing and returning sequences. Score inactive-target false alarms alongside active-target timing hits.

## Motion twins and channels

Use 64 fresh synthetic layouts per geometry from 43100000 for the ring and 43110000 for the inlet. Pair each layout with a crossing and a return. Keep twins together for resampling. Reuse the [motion renderer](../research/paired_readout.py) and signed [row delays](../research/paired_dual.py). At each rendered peak take its column as a moving midpoint. Place two identical detected marks at the same row either side of this midpoint, at offsets 8, 6, 4, 2, hidden, 2, 4, 6 and 8 pixels in successive slots for both cameras. Assume a padded field. Treat detections as inputs. Slot five yields no images or readings. Draw the target's initial side using seed 100 times layout seed plus 73. Supply its identity in both cameras for slots one through four. After the gap it either retains its side or switches. No motion or timestamp differences distinguish twins.

Reuse [PV23](../research/paired_onset.py) source draws, adding eight ticks to the command time. The other source switches 2.5 ticks earlier or later with the [PV24](../research/paired_attribution.py) sign. The ring has direct illumination and the inlet has delayed arrivals. For each layout and twin run both active and neighbor only. Use the same identity choices regardless of activation. The optical samples come only from the selected source, separately from its tag. Always use the full-sequence PV23 joint interval reader with all retained samples including the anchored frames.

## Identity tests

Each visible mark after the gap has three independent tag bits. The target transmits 111 and the neighbor 000. Flip each bit with probability 0.22 using seed 100 times layout seed plus 74, in capture order, left then right, reusing errors across twins and conditions. Compare these controls separately against noisy tags.

- Perfect tags without bit flips. No tags after the gap. Tag glare masking both cameras at slots six and seven. Nonrigid motion using the distorted peak. A shared one-tick timestamp step from slot six with the PV23 sign.
- Invert camera B tags throughout the return. Invert both cameras throughout the return. Inversions complement all three observed bits after noise. Positions and activation signals stay fixed.

## Readers and endpoints

Use a motion baseline predicting from the previous four selected columns and row times with [frozen PV10 weights](paired-arrival.json) and nearest candidate, resolving ties left. For each post-gap exposure compare left and right one-bit counts. Local follows the higher count, breaking ties or missing tags with its own motion prediction. Pooled sums those differences over both cameras and all return slots, using the sign to choose one side for the entire return, withholding all return readings on a tie. Agreement uses the corresponding totals per camera and requires matching nonzero signs. Known uses true identity as a diagnostic. The pooled and agreement rules require the complete return sequence and assume side order stays fixed afterward.

Report retained and correctly assigned post-gap samples out of 1024, all eight correct paths out of 128, active intervals issued, active midpoint hits within 0.5 ticks, and inactive-target false intervals out of 128 per geometry, with counts also split by twin. No credit for withheld calls. Show the first layout for each geometry. Primary paired differences in percentage points compare pooled minus local and agreement minus pooled for noisy hits and false intervals, agreement minus pooled under B inversion for both endpoints, pooled shared inversion minus noisy for both endpoints and pooled clock step minus noisy for hits. Average twins per layout and bootstrap 2000 paired whole-layout draws using seed 2525 and sorted ranks 50 and 1950. No tuning or clinical interpretation.
