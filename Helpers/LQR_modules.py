# had to implement vertical components bc currently lqr functioned as a spring mass dampener
# also implemeneting time varying param. for riccati equation
# clac b didn't account for negative deployment -> fixed

import numpy as np


class vertical_rocket_dynamics:
    # my current K, S, E = ct.lqr(sys_state_space, Q, R) is perfect for mass spring dampener
    # but rocket dynamics are nonlinear system, using drag scales with v^2, air density p(h), and airbrae drag coeff cd(h, v, u)
    # relevant equation:
    # dh_dt = v
    # dv_dt = -g - (0.5 * rho(h) * C_D(h, v, u) * A * v_rel * abs(v_rel)) / m(t)
    # so puttin it in separate modules accounting for verticle components

    def __init__(
            self,
            mass_function,
            density_function,
            cd_area_function,
            wind_function=None,
            gravity=9.80665
    ):
        self.mass_function = mass_function
        self.density_function = density_function
        self.cd_area_function = cd_area_function

        self.wind_function = wind_function or (lambda h: 0.0)

        self.g = gravity

    def dynamics(self, t, x, u):
        h, v = x

        # Atmospheric density
        rho_air_density = self.density_function(h)

        # Rocket instant_mass at current flight time
        instant_mass = self.mass_function(t)

        # Vertical wind
        wind_z = self.wind_function(h)

        # Velocity relative to atmosphere
        rel_velocity = v - wind_z

        # Effective drag coefficient multiplied by reference area.
        # Units: m^2
        cd_area = self.cd_area_function(h, rel_velocity, u)

        # Signed aerodynamic drag
        drag = (
                0.5
                * rho_air_density
                * cd_area
                * rel_velocity
                * abs(rel_velocity)
        )

        # Vertical equations of motion
        dh = v # how fast change in alt.

        dv = -self.g - drag / instant_mass # how fast change in vel

        return np.array([dh, dv])
        # assuming your cd_area_function is right.
            # Upward flight should make dv more negative


class Linearization:
    # we have: dx_dt = f(x, u)
    # Jacobians (partial derivatives), but want
    # A = df_dx  # partial derivative of f with respect to x
    # B = df_du  # partial derivative of f with respect to u
    # so we are calculating here our a and b from our x = Ax + Bu

    # rocket's behaviour varied by state changes.
    @staticmethod
    def calc_A(dynamics, t, x, u, epsilon=1e-5):
        x = np.asarray(x, dtype=float)
        n = len(x)

        A = np.zeros((n, n))
        for i in range(n):
            dx = np.zeros(n)
            dx[i] = epsilon

            f_plus = dynamics(t, x + dx, u)
            f_minus = dynamics(t, x - dx, u)

            A[:, i] = (f_plus - f_minus) / (2 * epsilon)
        return A

    # how the rocket's behaviour varied by control input.
    @staticmethod
    def calc_B(dynamics, t, x, u, epsilon=1e-5):
        # air breaks = retracted, no negative depolyment
        if u - epsilon < 0:
            f_current = dynamics(t, x, u)
            f_plus = dynamics(t, x, u + epsilon)

            B = (f_plus - f_current) / epsilon

        # airbreaks = full depolyment,
        # no deployment above 1
        elif u + epsilon > 1:
            f_current = dynamics(t, x, u)
            f_minus = dynamics(t, x, u - epsilon)

            B = (f_current - f_minus) / epsilon

        # none of the above means we use our central difference
        # airbreaks = halfway
        else:
            f_plus = dynamics(t, x, u + epsilon)
            f_minus = dynamics(t, x, u - epsilon)

            B = (f_plus - f_minus) / (2 * epsilon)

        return B.reshape(-1, 1)


