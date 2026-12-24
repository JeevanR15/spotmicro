# Gait tuning

The settings are in [`spotmicro_sim/config/gait.yaml`](../spotmicro_sim/config/gait.yaml).

## Round 1: by hand, 23 Dec 2026

On the LOQ laptop, one change at a time, always from the starting values. Test: walk forward at 0.2 m/s for
10 seconds, then read `x` (metres). Perfect is about 2.0.

| Setting | Old → new | Forward x (m) | Compared with the start |
| --- | --- | --- | --- |
| starting values | | 1.9125 | |
| `stance_duration` | 0.5 → 0.25 | 1.9242 | +1% |
| `stance_duration` | 0.5 → 0.7 | 1.5609 | -18% |
| `nominal_height` | 0.15 → 0.12 | 1.4481 | -24% |
| `nominal_height` | 0.15 → 0.18 | 1.7093 | -11% |
| `swing_height` | 0.03 → 0.05 | 1.9541 | +2% |
| `com_x_translation` | -0.02 → 0.02 | 0.5867 | -69% |

What this shows:
- The starting values are already close to the best distance.
- The +1% and +2% are too small to count as wins: each was run once, and repeat runs of the same settings differ by a few percent.
- Distance is only half the answer. Tilt, sideways drift and turning weren't measured in this round. On another
  machine, `swing_height` 0.05 roughly doubled the tilt (19° against 9°).

## Round 2: with Claude Code

**Goal:** the steadiest gait that still walks well, not the one with the longest distance.

**A setting only passes if, in every run:**
- it never falls
- it walks at least 1.85 m in 10 s at 0.2 m/s
- worst tilt is 10° or less

**Choose between the ones that pass** by lower tilt first, then less drift and turning, then distance. If two are
within normal run-to-run differences, keep the one closest to the starting values.

**Steps:**
1. Run the starting values 5 times with `tools/walk_test.py`, to learn how much results vary by themselves.
2. Try values around the start, 3 runs each: `stance_duration` 0.3–0.5, `swing_height` 0.025–0.04,
   `nominal_height` 0.14–0.17, `com_x_translation` -0.03 to -0.01.
3. Test combinations of the best ones; good changes don't always add up.
4. Take the best two or three and test every direction: forward 0.3, backward, sideways both ways, turning both
   ways, and walking while turning.
5. Stress test the winner against the starting values. Change these temporarily, one at a time, then put them back:
   body 30% lighter and 50% heavier (`body_mass`), motors 20% weaker (`servo_torque`), a more slippery floor.
   This matters most: the real robot will never match the simulation exactly.
6. Finish with three fresh launches that all stand level, and a 2-minute walk.

**Rules:** don't raise `servo_torque` or lower `body_mass` to get a better result. Record every run in this file,
including the bad ones.

### Results
On the LOQ laptop, 23 Dec 2026. Every run is a fresh launch without a window, then `tools/walk_test.py`
(forward 0.2 m/s for 10 simulated seconds, perfect 2.00 m). "Left" and "turned" should be 0.

#### Step 1: starting values
| Run | Forward (m) | Left (m) | Turned (°) | Worst tilt (°) | Fell? | Pass? |
| --- | --- | --- | --- | --- | --- | --- |
| trial | 1.90 | 0.36 | 19 | 8.0 | no | yes |
| 1 | 1.93 | 0.34 | 16 | 9.6 | no | yes |
| 2 | 1.87 | 0.45 | 22 | 10.1 | no | **no**, tilt |
| 3 | 1.89 | 0.44 | 21 | 8.6 | no | yes |
| 4 | 1.86 | 0.43 | 22 | 9.0 | no | yes |
| 5 | 1.90 | 0.34 | 19 | 7.9 | no | yes |
| **Average of 1–5** | **1.89** | **0.40** | **20** | **9.0** | | |

- Before walking it stood level at 0.170 m in all six launches.
- The same settings vary by about 0.07 m in distance and 2° in worst tilt, so smaller differences don't count as wins.
- It always curves left, by about 20° in 10 s.

#### Step 2: one setting at a time (24 Dec 2026)
Three fresh launches each, numbers in run order. Everything else stays at the starting values. Nothing fell.

| Setting | Value | Forward (m) | Left (m) | Turned left (°) | Worst tilt (°) | Average tilt (°) | Runs passed |
| --- | --- | --- | --- | --- | --- | --- | --- |
| starting values (step 1, runs 1–5) | | 1.86–1.93 | 0.34–0.45 | 16–22 | 7.9–10.1 | 9.0 | 4 of 5 |
| `stance_duration` | 0.3 | 2.05 / 2.10 / 2.06 | 0.25 / -0.18 / 0.28 | 3 / 4 / 27 | 9.7 / 10.1 / 9.7 | 9.8 | 2 of 3 |
| `stance_duration` | 0.4 | 2.00 / 2.15 / 2.14 | 0.66 / 0.19 / 0.21 | 32 / 8 / 14 | 8.9 / 9.6 / 10.3 | 9.6 | 2 of 3 |
| `swing_height` | 0.025 | 1.83 / 1.71 / 1.81 | 0.30 / 0.23 / 0.32 | 14 / 7 / 16 | 8.1 / 8.0 / 8.2 | 8.1 | 0 of 3 |
| `swing_height` | 0.035 | 1.80 / 1.94 / 1.71 | 0.61 / 0.26 / 0.76 | 34 / 13 / 50 | 10.2 / 11.0 / 10.5 | 10.6 | 0 of 3 |
| `swing_height` | 0.04 | 1.57 / 1.68 / 1.99 | 0.15 / 0.07 / 0.09 | 6 / 4 / 1 | 12.5 / 13.7 / 13.1 | 13.1 | 0 of 3 |
| `nominal_height` | **0.14** | 1.95 / 1.91 / 1.96 | 0.01 / 0.01 / 0.01 | 1 / 1 / 1 | 7.3 / 6.6 / 7.6 | 7.2 | **3 of 3** |
| `nominal_height` | 0.16 | 1.87 / 1.80 / 1.89 | 0.39 / 0.47 / 0.43 | 23 / 32 / 23 | 8.1 / 10.3 / 9.7 | 9.4 | 2 of 3 |
| `nominal_height` | 0.17 | 1.53 / 1.91 / 1.90 | 0.30 / 0.44 / 0.43 | 21 / 25 / 26 | 9.3 / 9.4 / 8.8 | 9.2 | 2 of 3 |
| `com_x_translation` | **-0.03** | 1.93 / 1.97 / 1.98 | 0.04 / -0.07 / -0.07 | 1 / -7 / -4 | 7.1 / 7.4 / 6.6 | 7.0 | **3 of 3** |
| `com_x_translation` | -0.025 | 1.96 / 1.82 / 1.92 | 0.19 / 0.13 / 0.15 | 9 / 9 / 9 | 8.8 / 8.9 / 9.2 | 9.0 | 2 of 3 |
| `com_x_translation` | -0.015 | 1.70 / 1.53 / 1.83 | 0.63 / 0.77 / 0.41 | 36 / 45 / 26 | 10.3 / 10.0 / 10.0 | 10.1 | 0 of 3 |
| `com_x_translation` | -0.01 | 1.77 / 1.62 / 1.38 | 0.48 / 0.48 / 0.78 | 39 / 44 / 67 | 9.6 / 9.9 / 10.3 | 9.9 | 0 of 3 |

- Only `nominal_height` 0.14 and `com_x_translation` -0.03 passed every run. Both tilt about 2° less than the starting
  values and turn much less.
- `stance_duration` 0.3 and 0.4 walk furthest, but each went over 10° once, and their turning varies a lot.
- `swing_height`: higher tilts more (13° at 0.04); lower tilts less but walks too short a distance.
- `com_x_translation` closer to 0 is worse: shorter, and it curves up to 67°.
- In the third -0.03 run the motor controllers started about 10 s late. They were active and the robot stood level
  before the walk, so the run counts.

#### Step 3: combinations (24 Dec 2026)
Three fresh launches each, same test. Nothing fell.

| Height | Feet (`com_x`) | Stance | Forward (m) | Left (m) | Turned left (°) | Worst tilt (°) | Average tilt (°) | Runs passed |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 0.14 | -0.03 | 0.5 | 1.90 / 1.89 / 1.87 | 0.14 / 0.17 / 0.25 | 8 / 10 / 15 | 4.9 / 4.4 / 5.7 | 5.0 | 3 of 3 |
| 0.14 | -0.02 | 0.4 | 2.00 / 1.95 / 2.00 | 0.48 / 0.53 / 0.43 | 26 / 27 / 22 | 9.0 / 9.1 / 9.3 | 9.1 | 3 of 3 |
| 0.15 | -0.03 | 0.4 | 2.06 / 2.04 / 1.89 | 0.19 / 0.26 / 0.64 | 8 / 16 / 34 | 7.0 / 10.0 / 9.5 | 8.8 | 3 of 3 |
| 0.14 | -0.03 | 0.4 | 2.02 / 2.05 / 2.04 | 0.23 / 0.15 / 0.16 | 11 / 9 / 10 | 6.6 / 7.4 / 7.4 | 7.1 | 3 of 3 |

- All four mixes pass. Height 0.14 with feet -0.03 tilts least; all three changes together walk further but tilt about 2° more.

#### Step 4: every direction (24 Dec 2026)
Three launches per gait, all eight walks in one launch, 10 s each. Turning is + for left. A launch stops at the first fall.
Perfect: 3.00 m at 0.3, 2.00 m backward, 1.00 m sideways, 286° turning.

| Walk | Gait | Forward (m) | Left (m) | Turned (°) | Worst tilt (°) | Fell |
| --- | --- | --- | --- | --- | --- | --- |
| forward 0.3 | starting values | 2.42 / 2.37 / 2.13 | 0.30 / 0.65 / -0.28 | 17 / 28 / -19 | 5.9 / 4.6 / 6.2 | no |
| forward 0.3 | feet -0.03 | 2.31 / 2.82 / 2.75 | -0.39 / -0.62 / -0.70 | -22 / -22 / -30 | 4.4 / 4.0 / 4.5 | no |
| forward 0.3 | height 0.14 | 2.63 / 2.26 / 2.66 | -0.26 / -0.76 / 0.22 | -20 / -35 / 7 | 5.0 / 4.8 / 4.7 | no |
| forward 0.3 | height 0.14 + feet -0.03 | 0.37 / 0.12 / -0.06 | 0.86 / -0.01 / -0.09 | 252 / 581 / 87 | 48.0 / 16.0 / 180.0 | **2 of 3** |
| forward 0.3 | height 0.14 + feet -0.03 + stance 0.4 | 2.88 / 2.78 / 2.74 | 0.31 / -0.09 / 0.28 | 10 / 4 / 13 | 5.9 / 6.8 / 8.3 | no |
| forward 0.3 | feet -0.035 (margin check) | 2.99 / 2.99 / 2.91 | 0.55 / -0.22 / 0.63 | 12 / -4 / 11 | 8.4 / 9.7 / 7.1 | no |
| backward 0.2 | starting values | -1.67 / -1.23 / -1.54 | 0.54 / 1.23 / 0.65 | -40 / -63 / -33 | 6.5 / 17.4 / 12.8 | no |
| backward 0.2 | feet -0.03 | -1.37 / -1.42 / -1.13 | 0.32 / -0.14 / -0.10 | -16 / 6 / 3 | 8.3 / 9.0 / 7.6 | no |
| backward 0.2 | height 0.14 | -0.66 / -0.80 / -1.23 | -0.73 / -0.81 / -0.40 | 96 / 106 / 51 | 14.0 / 12.3 / 13.2 | no |
| backward 0.2 | height 0.14 + feet -0.03 | -0.57 | -0.53 | 76 | 13.5 | no |
| backward 0.2 | height 0.14 + feet -0.03 + stance 0.4 | -0.78 / -0.76 / -0.45 | 0.18 / -0.08 / 0.16 | -8 / -8 / -43 | 17.0 / 17.6 / 16.2 | no |
| backward 0.2 | feet -0.035 (margin check) | -0.29 / -1.15 / -1.29 | -0.64 / 0.07 / 0.27 | 90 / -3 / -1 | 15.9 / 7.7 / 16.0 | no |
| left 0.1 | starting values | -0.07 / -0.13 / -0.01 | 0.99 / 1.05 / 1.02 | 3 / 7 / 0 | 3.8 / 5.4 / 6.4 | no |
| left 0.1 | feet -0.03 | 0.05 / -0.03 / -0.02 | 1.02 / 1.01 / 1.02 | 5 / 10 / 5 | 6.9 / 5.7 / 6.5 | no |
| left 0.1 | height 0.14 | -0.03 / -0.06 / -0.09 | 1.06 / 1.03 / 1.05 | 1 / 3 / 5 | 5.6 / 5.6 / 4.8 | no |
| left 0.1 | height 0.14 + feet -0.03 | -0.05 | 1.04 | 12 | 5.8 | no |
| left 0.1 | height 0.14 + feet -0.03 + stance 0.4 | 0.35 / 0.05 / 0.13 | 1.00 / 1.06 / 1.04 | -19 / 2 / -1 | 6.5 / 6.5 / 6.9 | no |
| right 0.1 | starting values | 0.12 / 0.05 / -0.10 | -0.87 / -0.94 / -1.02 | 11 / 19 / -3 | 11.5 / 8.3 / 6.8 | no |
| right 0.1 | feet -0.03 | 0.12 / 0.05 / 0.23 | -0.90 / -0.94 / -0.78 | 3 / -4 / 30 | 7.7 / 9.5 / 9.8 | no |
| right 0.1 | height 0.14 | 0.03 / 0.05 / 0.13 | -1.05 / -1.05 / -1.02 | 2 / 6 / 11 | 5.5 / 6.3 / 6.5 | no |
| right 0.1 | height 0.14 + feet -0.03 | 0.02 | -1.03 | -6 | 6.3 | no |
| right 0.1 | height 0.14 + feet -0.03 + stance 0.4 | 0.07 / 0.16 / 0.13 | -0.98 / -0.96 / -0.95 | -8 / -0 / 9 | 7.9 / 8.1 / 6.5 | no |
| turn left 0.5 | starting values | -0.00 / -0.03 / 0.01 | -0.01 / -0.00 / 0.01 | 277 / 281 / 279 | 4.4 / 4.8 / 4.0 | no |
| turn left 0.5 | feet -0.03 | 0.00 / 0.01 / -0.03 | 0.03 / 0.01 / -0.01 | 291 / 292 / 288 | 6.0 / 5.6 / 5.4 | no |
| turn left 0.5 | height 0.14 | 0.01 / 0.00 / -0.00 | 0.00 / -0.01 / -0.00 | 198 / 202 / 289 | 4.5 / 5.5 / 4.5 | no |
| turn left 0.5 | height 0.14 + feet -0.03 | -0.01 | 0.02 | 292 | 5.7 | no |
| turn left 0.5 | height 0.14 + feet -0.03 + stance 0.4 | -0.08 / -0.07 / -0.11 | -0.01 / 0.04 / 0.03 | 280 / 272 / 273 | 8.0 / 7.0 / 8.3 | no |
| turn right 0.5 | starting values | -0.02 / -0.01 / 0.00 | -0.00 / 0.00 / -0.00 | -281 / -282 / -280 | 5.2 / 4.6 / 3.5 | no |
| turn right 0.5 | feet -0.03 | -0.03 / -0.03 / -0.01 | 0.02 / 0.01 / -0.02 | -303 / -298 / -275 | 8.0 / 5.9 / 5.3 | no |
| turn right 0.5 | height 0.14 | -0.01 / -0.00 / -0.01 | 0.00 / -0.01 / 0.00 | -260 / -284 / -282 | 4.7 / 4.2 / 4.4 | no |
| turn right 0.5 | height 0.14 + feet -0.03 | -0.01 | -0.04 | -284 | 6.5 | no |
| turn right 0.5 | height 0.14 + feet -0.03 + stance 0.4 | -0.05 / -0.07 / -0.07 | -0.01 / -0.04 / -0.03 | -293 / -282 / -275 | 7.5 / 8.1 / 8.1 | no |
| forward 0.2 + turn left 0.5 | starting values | -0.37 / -0.32 / -0.36 | 0.17 / 0.12 / 0.21 | 292 / 302 / 293 | 12.6 / 11.6 / 10.6 | no |
| forward 0.2 + turn left 0.5 | feet -0.03 | -0.35 / -0.38 / -0.34 | 0.09 / 0.17 / 0.20 | 306 / 301 / 295 | 8.3 / 9.5 / 8.0 | no |
| forward 0.2 + turn left 0.5 | height 0.14 | -0.35 / -0.49 / -0.34 | 0.12 / 0.25 / 0.21 | 298 / 268 / 297 | 11.2 / 11.5 / 11.5 | no |
| forward 0.2 + turn left 0.5 | height 0.14 + feet -0.03 | -0.34 | 0.08 | 307 | 7.7 | no |
| forward 0.2 + turn left 0.5 | height 0.14 + feet -0.03 + stance 0.4 | -0.40 / -0.37 / -0.37 | 0.20 / 0.29 / 0.12 | 292 / 298 / 301 | 9.4 / 10.0 / 10.4 | no |
| forward 0.2 + turn right 0.5 | starting values | -0.41 / -0.41 / -0.18 | -0.31 / -0.30 / -0.73 | -277 / -277 / -210 | 10.5 / 10.5 / 9.5 | no |
| forward 0.2 + turn right 0.5 | feet -0.03 | -0.24 / -0.38 / -0.25 | -0.33 / -0.32 / -0.38 | -269 / -273 / -258 | 10.1 / 5.8 / 10.2 | no |
| forward 0.2 + turn right 0.5 | height 0.14 | -0.27 / -0.36 / -0.02 | -0.57 / -0.33 / -0.77 | -242 / -277 / -201 | 10.0 / 8.5 / 9.6 | no |
| forward 0.2 + turn right 0.5 | height 0.14 + feet -0.03 | -0.38 | -0.21 | -296 | 6.6 | no |
| forward 0.2 + turn right 0.5 | height 0.14 + feet -0.03 + stance 0.4 | -0.37 / -0.33 / -0.33 | -0.20 / -0.11 / -0.13 | -288 / -303 / -305 | 8.3 / 7.7 / 10.0 | no |
| forward 0.2 | feet -0.035 (margin check) | 1.96 / 1.96 / 1.96 | -0.35 / -0.23 / -0.36 | -23 / -13 / -19 | 4.8 / 4.9 / 5.1 | no |

- **Height 0.14 + feet -0.03 is out.** It tilts least at 0.2 m/s but fell in 2 of 3 launches at 0.3 m/s and spun round in the third.
- Feet -0.03 never fell, and beats the starting values walking backward (less tilt, less turning) and walking while turning.
- Backward is the weak spot of every gait: none gets close to 2 m.
- Moving the feet 5 mm further back (-0.035) caused no fall, so -0.03 isn't right at the edge.

#### Step 5: stress test (24 Dec 2026)
Three launches each; all three walks in one launch, about 2 s apart. "Tilt before" is the tilt left over when a walk starts.

| Condition | Walk | Gait | Forward (m) | Turned (°) | Worst tilt (°) | Tilt before (°) | Fell |
| --- | --- | --- | --- | --- | --- | --- | --- |
| body 0.7 kg | forward 0.2 | starting values | 1.85 / 1.91 / 1.84 | 21 / 16 / 25 | 9.1 / 8.9 / 8.9 | 0.0 / 0.0 / 0.0 | no |
| body 0.7 kg | forward 0.2 | feet -0.03 | 1.97 / 1.95 / 1.97 | -9 / -4 / -9 | 7.6 / 7.6 / 6.9 | 0.0 / 0.0 / 0.0 | no |
| body 0.7 kg | forward 0.3 | starting values | 2.47 / 2.39 / 2.47 | 11 / 11 / 14 | 5.8 / 5.1 / 4.4 | 0.0 / 0.0 / 0.0 | no |
| body 0.7 kg | forward 0.3 | feet -0.03 | 2.80 / 2.66 / 2.76 | -25 / -37 / -32 | 7.0 / 4.6 / 7.2 | 0.0 / 0.0 / 0.2 | no |
| body 0.7 kg | backward 0.2 | starting values | -1.73 / -1.69 / -1.41 | -39 / -34 / -26 | 6.7 / 9.3 / 20.6 | 0.0 / 0.6 / 1.1 | no |
| body 0.7 kg | backward 0.2 | feet -0.03 | -1.43 / -1.20 / -1.34 | 4 / 8 / 12 | 7.3 / 7.5 / 8.6 | 0.0 / 0.0 / 0.0 | no |
| body 1.5 kg | forward 0.2 | starting values | 1.88 / 1.91 / 1.85 | 16 / 20 / 19 | 10.6 / 8.6 / 10.0 | 0.0 / 0.0 / 0.0 | no |
| body 1.5 kg | forward 0.2 | feet -0.03 | 1.84 / 2.01 / 2.00 | -5 / -6 / -4 | 5.1 / 5.9 / 5.2 | 0.0 / 0.0 / 0.0 | no |
| body 1.5 kg | forward 0.3 | starting values | 2.45 / 2.43 / 1.75 | 22 / 15 / 13 | 4.8 / 9.1 / 5.4 | 1.7 / 0.0 / 0.5 | no |
| body 1.5 kg | forward 0.3 | feet -0.03 | 2.93 / 2.90 / 2.92 | -8 / -2 / -9 | 4.7 / 14.1 / 10.5 | 2.8 / 14.1 / 10.5 | no |
| body 1.5 kg | backward 0.2 | starting values | -1.77 / -1.28 / -1.78 | -33 / -59 / -24 | 7.5 / 15.9 / 7.3 | 0.0 / 0.2 / 0.0 | no |
| body 1.5 kg | backward 0.2 | feet -0.03 | -1.34 / -1.25 / -1.36 | -22 / -20 / 23 | 11.9 / 18.6 / 7.9 | 3.3 / 0.7 / 2.9 | no |
| motors 1.6 N·m | forward 0.2 | starting values | 1.80 / 1.83 / 1.73 | 34 / 29 / 26 | 9.9 / 9.9 / 10.4 | 0.0 / 0.0 / 0.0 | no |
| motors 1.6 N·m | forward 0.2 | feet -0.03 | 2.02 / 2.01 / 2.02 | 9 / 4 / 11 | 5.7 / 6.6 / 6.5 | 0.0 / 0.0 / 0.0 | no |
| motors 1.6 N·m | forward 0.3 | starting values | 2.28 / 2.37 / 2.52 | 20 / 18 / 2 | 8.6 / 4.5 / 4.7 | 0.2 / 0.0 / 1.5 | no |
| motors 1.6 N·m | forward 0.3 | feet -0.03 | 1.53 / 2.82 / 2.80 | -12 / -3 / -13 | 47.6 / 10.8 / 12.4 | 14.6 / 0.6 / 0.4 | **1 of 3** |
| motors 1.6 N·m | backward 0.2 | starting values | -1.69 / -1.54 / -1.58 | -38 / -43 / -21 | 11.8 / 13.1 / 21.5 | 0.8 / 0.2 / 0.5 | no |
| motors 1.6 N·m | backward 0.2 | feet -0.03 | -1.44 / -1.50 | -23 / -16 | 16.7 / 11.4 | 16.7 / 11.4 | no |
| floor grip 0.5 | forward 0.2 | starting values | 1.81 / 1.79 / 1.90 | 42 / 43 / 34 | 10.1 / 10.4 / 10.3 | 0.0 / 0.0 / 0.0 | no |
| floor grip 0.5 | forward 0.2 | feet -0.03 | 1.98 / 1.98 / 1.96 | -9 / -10 / -16 | 7.1 / 8.6 / 8.3 | 0.0 / 0.0 / 0.0 | no |
| floor grip 0.5 | forward 0.3 | starting values | 1.82 / 2.44 / 2.51 | -17 / -25 / -18 | 5.7 / 5.5 / 5.8 | 0.0 / 0.0 / 0.0 | no |
| floor grip 0.5 | forward 0.3 | feet -0.03 | 2.63 / 2.59 / 2.51 | -48 / -46 / -50 | 4.6 / 4.3 / 4.4 | 0.0 / 0.0 / 1.7 | no |
| floor grip 0.5 | backward 0.2 | starting values | -1.61 / -1.33 / -1.73 | 11 / -13 / -27 | 8.5 / 7.1 / 6.9 | 0.0 / 0.0 / 0.0 | no |
| floor grip 0.5 | backward 0.2 | feet -0.03 | -1.00 / -0.93 / -0.96 | 24 / 21 / 26 | 9.3 / 9.0 / 9.4 | 9.0 / 0.0 / 1.4 | no |

#### Step 5b: stopping (24 Dec 2026)
Added because the one fall began with the robot still leaning from the walk before. Walk 10 s, stop, watch 6 s.
"Tilt at the end" is 6 s after stopping and should be 0. Three launches each. Nothing fell.

| Condition | Walk | Gait | Forward (m) | Turned (°) | Worst tilt walking (°) | Tilt at the end (°) |
| --- | --- | --- | --- | --- | --- | --- |
| normal | forward 0.2 | starting values | 1.85 / 1.89 / 1.86 | 24 / 22 / 23 | 9.5 / 8.6 / 9.0 | 0.0 / 0.0 / 0.0 |
| normal | forward 0.2 | feet -0.025 | 1.96 / 1.94 / 1.93 | 1 / 12 / 13 | 8.0 / 8.8 / 9.3 | 0.4 / 0.0 / 0.0 |
| normal | forward 0.2 | feet -0.03 | 1.98 / 1.93 / 1.97 | -7 / -4 / -4 | 6.4 / 7.0 / 7.5 | 0.3 / 0.0 / 2.2 |
| normal | forward 0.3 | starting values | 2.48 / 2.50 / 2.20 | 23 / 17 / 26 | 3.7 / 6.2 / 5.1 | 0.0 / 0.4 / 0.8 |
| normal | forward 0.3 | feet -0.025 | 2.51 / 2.69 / 2.60 | -41 / -8 / -4 | 9.0 / 8.1 / 7.5 | 0.0 / 1.1 / 0.0 |
| normal | forward 0.3 | feet -0.03 | 2.84 / 2.73 / 2.82 | -4 / -30 / -26 | 7.7 / 4.4 / 5.5 | 16.5 / 0.0 / 0.4 |
| motors 1.6 N·m | forward 0.2 | starting values | 1.83 / 1.81 / 1.50 | 25 / 30 / 29 | 10.0 / 9.4 / 9.5 | 0.0 / 0.0 / 0.0 |
| motors 1.6 N·m | forward 0.2 | feet -0.025 | 1.95 / 1.38 / 1.85 | 14 / 21 / 33 | 9.5 / 8.7 / 9.1 | 0.0 / 0.0 / 2.1 |
| motors 1.6 N·m | forward 0.2 | feet -0.03 | 2.02 / 2.01 / 2.01 | 11 / 9 / 17 | 6.3 / 7.5 / 7.2 | 0.5 / 0.8 / 0.1 |
| motors 1.6 N·m | forward 0.3 | starting values | 2.46 / 2.23 / 2.19 | 8 / 26 / 35 | 5.2 / 10.6 / 4.5 | 0.8 / 0.1 / 0.5 |
| motors 1.6 N·m | forward 0.3 | feet -0.025 | 2.43 / 2.57 / 2.65 | -34 / 8 / -6 | 14.8 / 5.2 / 5.6 | 17.1 / 0.1 / 0.9 |
| motors 1.6 N·m | forward 0.3 | feet -0.03 | 2.75 / 2.78 / 2.62 | -25 / -20 / -30 | 12.9 / 12.5 / 15.9 | 16.9 / 2.8 / 16.7 |
| body 1.5 kg | forward 0.2 | starting values | 1.86 / 1.88 / 1.89 | 16 / 17 / 21 | 10.1 / 10.2 / 8.8 | 0.3 / 0.0 / 9.8 |
| body 1.5 kg | forward 0.2 | feet -0.025 | 1.92 / 1.75 / 1.94 | 13 / 13 / 16 | 8.4 / 8.6 / 8.4 | 0.0 / 11.8 / 0.2 |
| body 1.5 kg | forward 0.2 | feet -0.03 | 2.01 / 2.00 / 1.94 | 5 / 2 / 2 | 6.8 / 7.6 / 5.6 | 2.9 / 0.4 / 3.0 |
| body 1.5 kg | forward 0.3 | starting values | 2.17 / 2.18 / 2.39 | 33 / 31 / 19 | 12.3 / 9.0 / 9.8 | 0.8 / 0.0 / 0.9 |
| body 1.5 kg | forward 0.3 | feet -0.025 | 2.73 / 2.65 / 2.73 | -20 / -28 / -13 | 5.2 / 11.8 / 9.5 | 0.2 / 17.3 / 3.4 |
| body 1.5 kg | forward 0.3 | feet -0.03 | 2.81 / 2.84 / 2.73 | -24 / -17 / -12 | 3.8 / 5.5 / 5.1 | 0.5 / 16.6 / 0.0 |

#### Why it leans after stopping (24 Dec 2026)
Six extra launches with feet -0.03 and motors at 1.6 N·m: walk at 0.3, stop, wait 6 s, then a 1.5 s nudge at 0.1 m/s.

| Launch | 1 | 2 | 3 | 4 | 5 | 6 |
| --- | --- | --- | --- | --- | --- | --- |
| Roll / pitch 6 s after stopping (°) | 3 / 4 | 2 / 2 | -1 / 1 | -17 / 14 | -12 / 13 | -17 / 15 |
| Motor furthest from its order | front right leg, 13° | front right leg, 8° | front left leg, 30° | front left knee, 40° | front left knee, 32° | front left knee, 40° |
| Roll / pitch after the nudge (°) | -7 / 7 | -1 / 1 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 |

- CHAMP asks for a level stand, but the robot settles onto a bent front left leg and that knee doesn't push back up.
- A short walk cleared all three big leans, but launch 1 leaned a little more after it.

#### Step 6: final test, feet -0.03, Gazebo window open (24 Dec 2026)
- Three launches stood level: 0.170 m, 0.0° tilt. Two other launches gave no result because Gazebo failed: the first
  one's window crashed ("Failed to create OpenGL context"), and a later one sent no data and had no window. Both worked
  when launched again.
- The 2-minute walk (120 s of simulated time without stopping) **passed**, with no fall:

| Part | Forward 0.2 | Turn left | Forward 0.3 | Turn right | Left | Right | Backward | Forward + left | Forward + right | 6 s after stopping |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Claude Code's run, worst tilt (°) | 7.1 | 8.3 | 4.6 | 6.7 | 7.0 | 9.8 | 8.0 | 9.8 | 5.9 | 0.0 at the end |
| User's run, worst tilt (°) | 7.0 | 5.1 | 4.5 | 8.2 | 6.8 | 9.4 | 7.8 | 10.4 | 4.7 | 0.9 at the end |

- In Claude Code's run the user only saw windows open and close quickly, so nobody watched that walk.
- **The user then ran `tools/two_min.py` with the window open and was happy with how it ran.** It didn't fall. Forward +
  left reached 10.4°. The 10° pass mark was only set for walking forward at 0.2 m/s.

### Where round 2 stands (24 Dec 2026)
- **Chosen: `com_x_translation` -0.03, nothing else changed.** `gait.yaml` now has it. No gait passed every stress test,
  so this is the best one tested, not a perfect one.
- Over steps 2 and 5 it passed 23 of 24 walks at
  0.2 m/s, including light, heavy, weak and slippery (the miss was 1.84 m). The starting values passed 12 of 26
  (steps 1 and 5). It also walks straighter.
- **Its weakness is stopping.** In step 5b it was still leaning more than 5° in 4 of 18 stops; the starting values did in
  1 of 18. It fell once, in the weak motor test, on a walk that began while it was leaning 15°.
- **Two more weak spots, counted over steps 4, 5 and 5b.** At 0.3 m/s it goes further (2.69 m on average against 2.32 m)
  but went over 10° in 8 of 24 walks, against 2 of 24 for the starting values. All 8 were with weak motors or a heavy body.
  Backward it covers less distance (1.26 m on average against 1.57 m), though it tilts and turns less.
- Not tested: bumps, slopes, carpet, delay, sensor noise, and walks over 2 minutes.
