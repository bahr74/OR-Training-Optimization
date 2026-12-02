
"""Member 3: consistent baseline and improvement evaluation."""

import numpy as np


def load_integrals(time, training_load, control):
    """Return exact unsquared and squared training load integrals.

    Training loads are expressed in percentage points (0-100).

    Supported control representations:
        left: Left-held interval control.
        right: Right-held interval control.
        linear: Linear interpolation between consecutive nodes.
    """

    if control not in ("left", "right", "linear"):
        raise ValueError("control must be left, right or linear")

    arrays = []

    for name, values in (
        ("time", time),
        ("training_load", training_load),
    ):
        raw = np.asarray(values)

        if raw.ndim != 1 or raw.dtype.kind not in "iuf":
            raise ValueError(
                f"{name} must be a one-dimensional real numeric array"
            )

        array = raw.astype(float)

        if not np.all(np.isfinite(array)):
            raise ValueError(
                f"{name} must contain only finite values"
            )

        arrays.append(array)

    t, w = arrays

    if t.size < 2 or w.shape != t.shape:
        raise ValueError(
            "time and training_load must have the same length >= 2"
        )

    if np.any((w < 0) | (w > 100)):
        raise ValueError(
            "training_load must be in [0, 100] percentage points"
        )

    with np.errstate(over="ignore", invalid="ignore"):
        h = np.diff(t)

        if not np.all(np.isfinite(h)) or np.any(h <= 0):
            raise ValueError(
                "time must have finite, strictly positive interval widths"
            )

        if control == "linear":
            left = w[:-1]
            right = w[1:]

            cumulative = np.sum(
                h * (left + right) / 2
            )

            squared = np.sum(
                h * (left**2 + left * right + right**2) / 3
            )

        else:
            q = w[:-1] if control == "left" else w[1:]

            cumulative = np.sum(h * q)
            squared = np.sum(h * q**2)

    if not np.isfinite(cumulative) or not np.isfinite(squared):
        raise ValueError(
            "load integrals exceed the finite numeric range"
        )

    return float(cumulative), float(squared)
