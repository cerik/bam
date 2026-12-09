"""The bundled Feetech models load, and their control law runs.

`params/` is data: nothing else in the repo would notice a mistyped key, a renamed
motor directory, or a JSON saved as UTF-16 by a shell redirect — those surface as a
FileNotFoundError / JSONDecodeError inside a training run half an hour later.
"""

import hashlib
import json
import pathlib

import numpy as np
import pytest

from bam.model import load_model

PARAMS = pathlib.Path(__file__).resolve().parents[1] / "bam" / "params"
HD1910_M6 = PARAMS / "feetech_hd1910_7_4V" / "m6.json"
HD1910_SHA256 = "ef2d51adfb1cc0831b9b02ca19aa9176fceecdf725148d084378d7d9a64afceb"


def test_hd1910_is_luwus_file_byte_for_byte():
    # The README quotes this hash; it is the whole provenance claim.
    assert HD1910_M6.is_file()
    assert hashlib.sha256(HD1910_M6.read_bytes()).hexdigest() == HD1910_SHA256


def test_hd1910_runs_on_the_feetech_control_law():
    model = load_model(motor_name="feetech_hd1910_7_4V", model="m6")
    assert type(model.actuator).__name__ == "STS3215Actuator"
    assert model.actuator.stateful  # q_target_smooth exists without a log
    assert model.kt.value == pytest.approx(0.6237611235393989)
    assert model.R.value == pytest.approx(4.910191564179625)
    # Deliberately above the STS3215 fitting bounds (0.52 .. 52.16): the firmware
    # goal-slope limiter is off in this model, see the README.
    assert model.max_velocity.value == pytest.approx(100.0)


def _step(model, q_target, q, dq=0.0, dt=0.005):
    volts = model.actuator.compute_control(
        np.float64(q_target), np.float64(q), np.float64(dq), dt
    )
    return float(volts)


def test_one_control_step_is_a_voltage_inside_the_duty_limit():
    model = load_model(motor_name="feetech_hd1910_7_4V", model="m6")
    voltage = _step(model, q_target=0.3, q=0.0)
    # duty = error * kp * error_gain * ratio, clamped to max_pwm, times vin.
    assert 0.0 < voltage <= model.actuator.vin * model.actuator.max_pwm + 1e-9
    assert abs(float(model.actuator.duty_cycle)) <= model.actuator.max_pwm
    # max_velocity=100 makes the internal target follow the command in one step.
    assert float(model.actuator.q_target_smooth) == pytest.approx(0.3)


def test_a_reversed_error_gives_a_reversed_voltage():
    model = load_model(motor_name="feetech_hd1910_7_4V", model="m6")
    positive = _step(model, q_target=0.3, q=0.0)
    model.actuator.reset()
    negative = _step(model, q_target=-0.3, q=0.0)
    assert positive > 0 > negative


def test_the_goal_limiter_state_can_be_saved_and_restored():
    model = load_model(motor_name="feetech_hd1910_7_4V", model="m6")
    _step(model, q_target=0.3, q=0.0)
    state = model.actuator.get_state()
    model.actuator.reset()
    assert model.actuator.q_target_smooth is None
    model.actuator.set_state(state)
    assert float(model.actuator.q_target_smooth) == pytest.approx(0.3)


def test_metal_gear_xl330_still_loads():
    # microduck_rl's XL330 tasks default to metal gears; that motor must resolve
    # from the same params tree as the plastic one.
    model = load_model(motor_name="xl330m288t-MG", model="m6")
    assert model.current_limit.value == pytest.approx(1.0)


@pytest.mark.parametrize(
    "path",
    sorted(PARAMS.glob("*/*.json")),
    ids=lambda p: f"{p.parent.name}/{p.name}",
)
def test_every_bundled_params_file_parses(path):
    data = json.loads(path.read_text(encoding="utf-8"))
    assert {"model", "actuator"} <= set(data)
    assert data["model"] == path.stem
