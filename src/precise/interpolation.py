import numpy as np


def lagrange_interpolate(
    target_time: float,
    times: np.ndarray,
    values: np.ndarray,
) -> float:
    """
    Lagrange interpolation.
    """

    n = len(times)

    result = 0.0

    for i in range(n):

        li = 1.0

        for j in range(n):

            if i == j:
                continue

            li *= (
                (target_time - times[j])
                /
                (times[i] - times[j])
            )

        result += values[i] * li

    return result