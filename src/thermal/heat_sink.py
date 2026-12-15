"""
ThermoForge - Heat Sink Analysis Engine
Developed by Arnab Pramanik

Analytical model for rectangular plate fins.
All calculations use SI units.
"""

import math


def heat_sink_analysis(
    k, h, length, width, thickness,
    number_of_fins, base_area,
    base_temperature, ambient_temperature
):
    # Input validation
    values = [
        k, h, length, width, thickness,
        number_of_fins, base_area,
        base_temperature, ambient_temperature
    ]

    if not all(math.isfinite(v) for v in values):
        raise ValueError("Inputs must be finite numbers.")

    if min(k, h, length, width, thickness, base_area) <= 0:
        raise ValueError("Physical parameters must be positive.")

    if number_of_fins < 1 or number_of_fins % 1 != 0:
        raise ValueError("Enter a positive whole number of fins.")

    # Fin geometry
    Ac = width * thickness
    P = 2 * (width + thickness)

    # Corrected fin length
    Lc = length + Ac / P

    # Fin parameter
    m = math.sqrt(h * P / (k * Ac))

    # Fin efficiency
    eta = math.tanh(m * Lc) / (m * Lc)

    # Surface areas
    Af = P * Lc
    Ab = base_area - number_of_fins * Ac

    if Ab < 0:
        raise ValueError("Fin footprint exceeds base area.")

    # Temperature difference
    delta_T = base_temperature - ambient_temperature

    # Heat dissipation
    Q_fin = eta * h * Af * delta_T
    Q_base = h * Ab * delta_T
    Q_total = number_of_fins * Q_fin + Q_base

    # Fin effectiveness
    effectiveness = eta * Af / Ac

    # Overall surface efficiency
    total_area = number_of_fins * Af + Ab

    overall_efficiency = (
        number_of_fins * eta * Af + Ab
    ) / total_area

    # Convective thermal resistance
    R_thermal = 1 / (
        h * overall_efficiency * total_area
    )

    return {
        "fin_parameter": m,
        "fin_efficiency": eta * 100,
        "fin_effectiveness": effectiveness,
        "overall_efficiency": overall_efficiency * 100,
        "single_fin_heat": Q_fin,
        "base_heat": Q_base,
        "total_heat": Q_total,
        "thermal_resistance": R_thermal
    }


def temperature_distribution(
    k, h, length, width, thickness,
    base_temperature, ambient_temperature,
    points=100
):
    if min(k, h, length, width, thickness) <= 0:
        raise ValueError("Physical parameters must be positive.")

    if points < 2:
        raise ValueError("At least two points are required.")

    Ac = width * thickness
    P = 2 * (width + thickness)
    Lc = length + Ac / P

    m = math.sqrt(h * P / (k * Ac))

    positions = []
    temperatures = []

    for i in range(points):
        x = length * i / (points - 1)

        ratio = (
            math.exp(-m * x)
            + math.exp(-m * (2 * Lc - x))
        ) / (1 + math.exp(-2 * m * Lc))

        T = ambient_temperature + (
            base_temperature - ambient_temperature
        ) * ratio

        positions.append(x)
        temperatures.append(T)

    return positions, temperatures