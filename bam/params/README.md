Parameters
==========

In this directory, you can find the identifier parameters for various actuators.

Each subdirectory is one motor (`motor_name`), each JSON inside it one model
variant (`m1` … `m6`), i.e. `load_model(motor_name="feetech_hd1910_7_4V", model="m6")`
resolves to `feetech_hd1910_7_4V/m6.json`. The `actuator` key in a file selects the
control law from `bam/actuators.py`; it names the *firmware behaviour*, not the motor.

| directory | motor |
|---|---|
| `erob80_50`, `erob80_100` | eRob |
| `feetech_hd1910_7_4V` | Feetech HD-1910, 7.4 V fit — see its README for provenance |
| `feetech_sts3215_7_4V`, `feetech_sts3215_12V` | Feetech STS3215 |
| `mx64`, `mx106`, `xl320`, `xl330`, `xl330m288t-MG` | Dynamixel |
| `waveshare_st3025` | Waveshare ST3025 |

`tests/test_feetech_hd1910.py::test_every_bundled_params_file_parses` parses every
file here, so a bad encoding or a renamed model variant fails in CI rather than in a
training run.
