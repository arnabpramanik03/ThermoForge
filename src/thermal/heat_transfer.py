
import math

STEFAN_BOLTZMANN = 5.670374419e-8


def validate_finite(*values):
    if not all(math.isfinite(v) for v in values):
        raise ValueError("Inputs must be finite numbers.")


def conduction(k, area, t1, t2, thickness):
    validate_finite(k, area, t1, t2, thickness)

    if k <= 0 or area <= 0 or thickness <= 0:
        raise ValueError("Inputs must be positive.")

    if min(t1, t2) < 0:
        raise ValueError("Use Kelvin temperatures.")

    return k * area * (t1 - t2) / thickness


def convection(h, area, surface_temp, fluid_temp):
    validate_finite(h, area, surface_temp, fluid_temp)

    if h <= 0 or area <= 0:
        raise ValueError("Inputs must be positive.")

    if min(surface_temp, fluid_temp) < 0:
        raise ValueError("Use Kelvin temperatures.")

    return h * area * (surface_temp - fluid_temp)


def radiation(emissivity, area, surface_temp, surroundings_temp):
    validate_finite(
        emissivity, area, surface_temp, surroundings_temp
    )

    if not 0 <= emissivity <= 1:
        raise ValueError("Emissivity must be between 0 and 1.")

    if area <= 0:
        raise ValueError("Area must be positive.")

    if min(surface_temp, surroundings_temp) < 0:
        raise ValueError("Use Kelvin temperatures.")

    return (
        emissivity
        * STEFAN_BOLTZMANN
        * area
        * (surface_temp**4 - surroundings_temp**4)
    )

