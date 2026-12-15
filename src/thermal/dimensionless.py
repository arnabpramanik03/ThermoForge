import math

GRAVITY = 9.81


def validate_positive(**values):
    for name, value in values.items():
        if not math.isfinite(value) or value <= 0:
            raise ValueError(
                f"{name} must be finite and greater than zero."
            )


# 1. Reynolds Number
def reynolds_number(rho, velocity, length, mu):
    validate_positive(
        Density=rho,
        Velocity=velocity,
        Length=length,
        Viscosity=mu
    )

    return rho * velocity * length / mu


# 2. Prandtl Number
def prandtl_number(mu, cp, k):
    validate_positive(
        Viscosity=mu,
        Specific_heat=cp,
        Thermal_conductivity=k
    )

    return mu * cp / k


# 3. Nusselt Number
def nusselt_number(h, length, k):
    validate_positive(
        Convection_coefficient=h,
        Length=length,
        Thermal_conductivity=k
    )

    return h * length / k


# 4. Biot Number
def biot_number(h, length, k_solid):
    validate_positive(
        Convection_coefficient=h,
        Characteristic_length=length,
        Solid_conductivity=k_solid
    )

    return h * length / k_solid


# 5. Grashof Number
def grashof_number(beta, delta_t, length, nu):
    validate_positive(
        Expansion_coefficient=beta,
        Length=length,
        Kinematic_viscosity=nu
    )

    if not math.isfinite(delta_t):
        raise ValueError("Temperature difference must be finite.")

    return (
        GRAVITY * beta * abs(delta_t) * length**3
        / nu**2
    )


# 6. Rayleigh Number
def rayleigh_number(gr, pr):
    validate_positive(Prandtl_number=pr)

    if not math.isfinite(gr) or gr < 0:
        raise ValueError("Grashof number cannot be negative.")

    return gr * pr


# 7. Stanton Number
def stanton_number(h, rho, velocity, cp):
    validate_positive(
        Convection_coefficient=h,
        Density=rho,
        Velocity=velocity,
        Specific_heat=cp
    )

    return h / (rho * velocity * cp)


# 8. Peclet Number
def peclet_number(re, pr):
    validate_positive(
        Reynolds_number=re,
        Prandtl_number=pr
    )

    return re * pr


# Circular Pipe Flow Classification
def flow_regime(re):
    validate_positive(Reynolds_number=re)

    if re < 2300:
        return "Laminar Flow"

    elif re < 4000:
        return "Transitional Flow"

    else:
        return "Turbulent Flow"


# Biot Number Interpretation
def biot_interpretation(bi):
    validate_positive(Biot_number=bi)

    if bi < 0.1:
        return "Lumped capacitance approximation applicable"

    else:
        return "Internal temperature gradients may be significant"