class FleetError(Exception):
    """Base class for every error raised by the fleet manager."""


class InvalidVehicleDataError(FleetError):
    """Raised when vehicle or service data breaks a rule (negative km, empty ID...)."""


class VehicleNotFoundError(FleetError):
    """Raised when no vehicle in the fleet has the given ID."""


class ServiceNotFoundError(FleetError):
    """Raised when a vehicle has no scheduled service with the given name."""


class InvalidInputError(FleetError):
    """Raised when the user types something the menu cannot understand."""
