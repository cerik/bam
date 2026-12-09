# Feetech HD-1910, 7.4 V fit

`m6.json` here is **LuwuDynamics' published HD-1910 M6 identification**, not a model
this project fitted. It is redistributed unchanged.

| | |
|---|---|
| upstream | [LuwuDynamics/xgoduck_rl](https://github.com/LuwuDynamics/xgoduck_rl) @ `326d77a1122870bdefa2c36403937502c958e69c` |
| file | [`src/mjlab_microduck/robot/xgoduck/params/1910_m6.json`](https://github.com/LuwuDynamics/xgoduck_rl/blob/326d77a1122870bdefa2c36403937502c958e69c/src/mjlab_microduck/robot/xgoduck/params/1910_m6.json) |
| sha256 | `ef2d51adfb1cc0831b9b02ca19aa9176fceecdf725148d084378d7d9a64afceb` (754 bytes) |
| licence | Apache-2.0 (upstream repo) |
| fetched | 2026-09-24 |

```python
from bam.model import load_model

model = load_model(motor_name="feetech_hd1910_7_4V", model="m6")
```

## Why it says `"actuator": "sts3215"`

The HD-1910 is a Feetech servo running the same firmware position loop as the
STS3215: the target it feeds its P controller is rate-limited (`q_target_smooth`),
and the duty cycle is `error * kp * error_gain * error_gain_ratio`, clamped to
`max_pwm`. So the control law is `STS3215Actuator`; only the parameters differ, and
they are all in the JSON. The name of the class is not a claim about the motor.

## What does not transfer from STS3215 (adapted inside the JSON)

- **`error_gain = 0.166` and `max_pwm = 0.97`** are the STS3215 values measured with
  an oscilloscope; the class hardcodes them. Luwu's `error_gain_ratio = 1.3217`
  carries the difference for the 1910, which is why it is not 1.0 here.
- **`max_velocity = 100`** is deliberately **outside** the STS3215 fitting bounds
  (`0.52 … 52.16`, derived from `default_max_velocity = 3400·2π/4096 = 5.22 rad/s`).
  Values are loaded as-is — the bounds only constrain `bam.fit` — so this works, but
  it means the firmware goal-slope limiter is **disabled** in this model: the
  internal target jumps to the command in one step. The datasheet no-load speed is
  ≈ 0.088 s/60° ≈ 11.9 rad/s @ 7.4 V; anyone who re-fits should expect a different
  plant once that limiter binds.
- **`q_offset = 0.0327`** is an identification offset, not a joint zero. Do not
  paste it into a robot's per-joint calibration.
- **`command_delay = 6.0 ms`** is the bench delay of the identification rig. It is
  *not* the same knob as mjlab's `delay_min_lag` / `delay_max_lag` (simulation steps
  of the actuator command queue) — do not add the two and call it the robot's
  latency.
- The fit is at **7.4 V**. The servo's working range is 4–8.4 V (datasheet), so a
  supply-voltage DR envelope belongs in the config, not in this file.

## Datasheet facts used around this model (HD-1910-C001)

| | |
|---|---|
| working voltage | 4.0–8.4 V (typical columns 4.8 / 6.0 / 7.4) |
| no-load speed @7.4 V | ≈ 0.088 s/60° ≈ 11.9 rad/s |
| stall torque | 15 kg·cm ≈ 1.47 N·m |
| rated / stall current @7.4 V | 0.9 A / 2.0 A |
| gear backlash | ≤ 0.5° |
| resolution | 4096 counts/rev, centre 2048, 0.088°/step |

`kt` in the JSON (0.624) is a *fitted* parameter in BAM's factorisation, not the
datasheet's 7.5 kg·cm/A ≈ 0.735 N·m/A. Do not overwrite one with the other.
