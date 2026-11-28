
import math
import numpy as np
import pandas as pd


class AirfoilPolarLookup:

    REQUIRED_COLUMNS = [
        "reynolds",
        "alpha_deg",
        "cl",
        "cd"
    ]

    def __init__(self, data):

        missing = set(self.REQUIRED_COLUMNS) - set(data.columns)

        if missing:
            raise ValueError(f"Missing columns: {missing}")

        self.data = data[self.REQUIRED_COLUMNS].copy()

        for column in self.REQUIRED_COLUMNS:
            self.data[column] = pd.to_numeric(
                self.data[column],
                errors="raise"
            )

        if self.data.empty:
            raise ValueError("Dataset cannot be empty.")

        if not np.isfinite(self.data.to_numpy()).all():
            raise ValueError("Dataset contains invalid values.")

        if (self.data["reynolds"] <= 0).any():
            raise ValueError("Reynolds number must be positive.")

        if (self.data["cd"] <= 0).any():
            raise ValueError("Drag coefficient must be positive.")

        if self.data.duplicated(
            subset=["reynolds", "alpha_deg"]
        ).any():
            raise ValueError("Duplicate experimental observations found.")

        self.data = self.data.sort_values(
            ["reynolds", "alpha_deg"]
        ).reset_index(drop=True)

        self.reynolds_levels = sorted(
            self.data["reynolds"].unique()
        )

        if len(self.reynolds_levels) < 2:
            raise ValueError(
                "At least two Reynolds groups are required."
            )

        self.groups = {
            float(re): group.sort_values("alpha_deg")
            for re, group in self.data.groupby("reynolds")
        }

        for reynolds, group in self.groups.items():

            if len(group) < 2:
                raise ValueError(
                    f"Insufficient angle measurements at Re={reynolds}"
                )

    def _interpolate_angle(self, reynolds, alpha_deg):

        group = self.groups[float(reynolds)]

        angles = group["alpha_deg"].to_numpy()

        if not (
            angles.min() <= alpha_deg <= angles.max()
        ):
            raise ValueError(
                f"Angle {alpha_deg} is outside the measured "
                f"range for Re={reynolds}: "
                f"{angles.min()} to {angles.max()}"
            )

        cl = np.interp(
            alpha_deg,
            angles,
            group["cl"].to_numpy()
        )

        cd = np.interp(
            alpha_deg,
            angles,
            group["cd"].to_numpy()
        )

        return float(cl), float(cd)

    def query(self, reynolds, alpha_deg):

        reynolds = float(reynolds)
        alpha_deg = float(alpha_deg)

        if not math.isfinite(reynolds) or reynolds <= 0:
            raise ValueError("Invalid Reynolds number.")

        if not math.isfinite(alpha_deg):
            raise ValueError("Invalid angle of attack.")

        minimum = self.reynolds_levels[0]
        maximum = self.reynolds_levels[-1]

        if not minimum <= reynolds <= maximum:
            raise ValueError(
                f"Reynolds number must be between "
                f"{minimum} and {maximum}."
            )

        # Find surrounding Reynolds groups.
        upper_index = np.searchsorted(
            self.reynolds_levels,
            reynolds
        )

        # Handle an exact experimental Reynolds group.
        if (
            upper_index < len(self.reynolds_levels)
            and math.isclose(
                reynolds,
                self.reynolds_levels[upper_index],
                rel_tol=1e-12
            )
        ):

            lower_re = upper_re = float(
                self.reynolds_levels[upper_index]
            )

        else:

            lower_re = float(
                self.reynolds_levels[upper_index - 1]
            )

            upper_re = float(
                self.reynolds_levels[upper_index]
            )

        cl_low, cd_low = self._interpolate_angle(
            lower_re,
            alpha_deg
        )

        if lower_re == upper_re:

            cl = cl_low
            cd = cd_low

            method = "linear_alpha_at_measured_re"

        else:

            cl_high, cd_high = self._interpolate_angle(
                upper_re,
                alpha_deg
            )

            weight = (
                math.log(reynolds / lower_re)
                /
                math.log(upper_re / lower_re)
            )

            cl = cl_low + weight * (cl_high - cl_low)

            cd = cd_low + weight * (cd_high - cd_low)

            method = "linear_alpha_and_log_re"

        return {
            "reynolds": reynolds,
            "alpha_deg": alpha_deg,
            "cl": cl,
            "cd": cd,
            "cl_over_cd": cl / cd,
            "interpolation_method": method
        }
