"""All model parameters in one place.

Values marked [paper] come from Table I or the text of the paper. Values marked
[assumed] are not listed there; change them to suit your own site.
"""

from dataclasses import dataclass, field


@dataclass
class WindTurbine:
    """One small wind turbine (one unit of the first design variable)."""
    rated_kw: float = 1.0            # [assumed] size of one unit
    cut_in: float = 3.0              # [assumed] m/s
    rated_speed: float = 8.0         # [assumed] m/s
    cut_out: float = 20.0            # [assumed] m/s
    efficiency: float = 0.90         # [assumed] electrical losses after the rotor
    capital_per_kw: float = 3000.0   # [paper] $/kW
    replacement_per_kw: float = 300.0  # [paper] $/kW, inverter replacement
    maintenance_per_kw: float = 50.0   # [paper] $/kW per year
    replacement_interval: int = 10   # [paper] inverter lifetime, years


@dataclass
class Battery:
    """One battery package (one unit of the second design variable)."""
    energy_kwh: float = 1.0          # [assumed] size of one package
    power_kw: float = 0.5            # [assumed] charge and discharge rating
    soc_min: float = 0.20            # [paper]
    soc_max: float = 0.95            # [paper]
    soc_start: float = 0.20          # [assumed] the paper draws this at random
    round_trip_efficiency: float = 0.90  # [paper]
    capital_per_kw: float = 300.0    # [paper] $/kW
    replacement_per_kw: float = 300.0  # [paper] $/kW
    maintenance_per_kw: float = 0.0  # [assumed] no figure in the paper
    replacement_interval: int = 10   # [assumed] years


@dataclass
class ParkingLot:
    """EV fleet. Each (mean, std, low, high) is a truncated normal distribution.

    Means and standard deviations are from the paper. The truncation limits are
    [assumed]; they keep the random draws physically sensible.
    """
    count: tuple = (5, 1, 4, 7)            # EVs per day
    arrival_hour: tuple = (8, 3, 7, 9)     # hour of day
    departure_hour: tuple = (15, 3, 14, 18)  # hour of day
    arrival_soc: tuple = (0.50, 0.30, 0.20, 0.85)
    battery_kwh: float = 60.0        # [paper]
    charger_kw: float = 6.0          # [paper]
    soc_max: float = 0.95            # [paper]
    round_trip_efficiency: float = 0.90  # [paper]
    open_on_weekends: bool = True    # [assumed]


@dataclass
class Grid:
    """Tariff and connection."""
    off_peak_price: float = 0.30     # [paper] $/kWh
    peak_price: float = 0.60         # [paper] $/kWh
    peak_hours: tuple = (12, 13, 14, 15, 19, 20, 21, 22)  # [assumed] weekdays only
    feed_in_ratio: float = 0.60      # [assumed] export price / import price
    export_limit_kw: float = 100.0   # [assumed]


@dataclass
class Economics:
    project_years: int = 20          # [paper]
    interest_rate: float = 0.08      # [paper]
    escalation_rate: float = 0.02    # [paper] yearly growth of electricity prices


@dataclass
class Swarm:
    """Particle swarm optimisation settings."""
    particles: int = 500             # [paper]
    generations: int = 100           # [paper]
    social: float = 1.6              # [paper]
    cognitive: float = 1.6           # [paper]
    inertia: float = 0.9             # [paper]
    damping: float = 0.3             # [paper] see csem/pso.py for its use
    max_turbines: int = 150          # [assumed] search limit
    max_batteries: int = 150         # [assumed] search limit


@dataclass
class Config:
    """Complete set of inputs. Example: cfg = Config(); cfg.grid.peak_price = 0.5"""
    wind: WindTurbine = field(default_factory=WindTurbine)
    battery: Battery = field(default_factory=Battery)
    parking: ParkingLot = field(default_factory=ParkingLot)
    grid: Grid = field(default_factory=Grid)
    economics: Economics = field(default_factory=Economics)
    swarm: Swarm = field(default_factory=Swarm)
