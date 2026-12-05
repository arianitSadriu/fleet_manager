from exceptions.fleet_exceptions import InvalidVehicleDataError
from maintenance.service_status import ServiceStatus
from utils.validators import is_empty, is_positive, is_non_negative


class MaintenanceService:
    """A service that repeats every interval_km kilometres (oil change, brakes...)."""

    def __init__(self, name, interval_km, last_service_km):
        if is_empty(name):
            raise InvalidVehicleDataError("Service name cannot be empty.")

        if not is_positive(interval_km):
            raise InvalidVehicleDataError("Service interval must be a whole number greater than zero.")

        if not is_non_negative(last_service_km):
            raise InvalidVehicleDataError("Last service km must be a whole number of 0 or more.")

        self._name = name.strip()
        self._interval_km = interval_km
        self._last_service_km = last_service_km

    @property
    def name(self):
        return self._name

    @property
    def interval_km(self):
        return self._interval_km

    @property
    def last_service_km(self):
        return self._last_service_km

    @property
    def next_due_km(self):
        return self._last_service_km + self._interval_km

    def status(self, current_mileage):
        if current_mileage > self.next_due_km:
            return ServiceStatus.OVERDUE
        elif current_mileage == self.next_due_km:
            return ServiceStatus.DUE
        else:
            return ServiceStatus.UPCOMING

    def km_overdue(self, current_mileage):
        return max(0, current_mileage - self.next_due_km)

    def complete(self, current_mileage):
        self._last_service_km = current_mileage

    def to_row(self, vehicle_id):
        return [vehicle_id, self._name, self._interval_km, self._last_service_km]

    def __str__(self):
        return f"{self._name}: every {self._interval_km} km, next due at {self.next_due_km} km"
