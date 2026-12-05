from abc import ABC, abstractmethod

from exceptions.fleet_exceptions import InvalidVehicleDataError, ServiceNotFoundError
from maintenance.maintenance_service import MaintenanceService
from maintenance.service_status import ServiceStatus
from utils.validators import is_empty, is_positive, is_non_negative, is_whole_number


class Vehicle(ABC):
    """Abstract base class: a Vehicle object is never created directly,
    only Car, Truck or Motorcycle."""

    def __init__(self, vehicle_id, model, mileage=0):
        if is_empty(vehicle_id):
            raise InvalidVehicleDataError("Vehicle ID cannot be empty.")

        if is_empty(model):
            raise InvalidVehicleDataError("Model cannot be empty.")

        if not is_non_negative(mileage):
            raise InvalidVehicleDataError("Mileage must be a whole number of 0 or more.")

        self._vehicle_id = vehicle_id.strip().upper()
        self._model = model.strip()
        self._mileage = mileage
        # Key is the lower-case service name, so "oil change" finds "Oil change".
        self._services = {}

    # ---------- Read-only properties (encapsulation) ----------

    @property
    def vehicle_id(self):
        return self._vehicle_id

    @property
    def model(self):
        return self._model

    @property
    def mileage(self):
        return self._mileage

    @property
    def services(self):
        return list(self._services.values())

    # ---------- Abstract methods every subclass must implement ----------

    @abstractmethod
    def get_type(self):
        pass

    @abstractmethod
    def get_details(self):
        pass

    @abstractmethod
    def get_default_services(self):
        # Returns {service name: interval in km} for this vehicle type.
        pass

    # ---------- Mileage ----------

    def drive(self, distance_km):
        if not is_positive(distance_km):
            raise InvalidVehicleDataError("Distance must be a whole number greater than zero.")

        self._mileage += distance_km

    # ---------- Maintenance ----------

    def schedule_service(self, name, interval_km, last_service_km=None):
        if is_empty(name):
            raise InvalidVehicleDataError("Service name cannot be empty.")

        if name.strip().lower() in self._services:
            raise InvalidVehicleDataError(f"'{name.strip()}' is already scheduled for {self._vehicle_id}.")

        # If no previous service mileage is given, start counting from today's mileage.
        if last_service_km is None:
            last_service_km = self._mileage

        # Other checks on the numbers happen inside MaintenanceService.
        if is_whole_number(last_service_km) and last_service_km > self._mileage:
            raise InvalidVehicleDataError("Last service km cannot be higher than the current mileage.")

        service = MaintenanceService(name, interval_km, last_service_km)
        self._services[service.name.lower()] = service

    def schedule_default_services(self):
        defaults = self.get_default_services()

        for name in defaults:
            if name.lower() not in self._services:
                self.schedule_service(name, defaults[name])

    def get_service(self, name):
        key = name.strip().lower() if isinstance(name, str) else ""

        if key not in self._services:
            raise ServiceNotFoundError(f"'{name}' is not scheduled for {self._vehicle_id}.")

        return self._services[key]

    def complete_service(self, name):
        self.get_service(name).complete(self._mileage)

    def get_services_needing_attention(self):
        # Services that are Due or Overdue right now.
        return [
            service for service in self.services
            if service.status(self._mileage) != ServiceStatus.UPCOMING
        ]

    # ---------- Saving and printing ----------

    def to_row(self):
        # Subclasses add their own columns, like Java's formattedString().
        return [self.get_type(), self._vehicle_id, self._model, self._mileage]

    def __str__(self):
        return f"{self._vehicle_id} - {self.get_type()} {self._model} ({self.get_details()}) - {self._mileage} km"

    def __eq__(self, other):
        # Two vehicles are the same vehicle if they have the same ID.
        if isinstance(other, Vehicle):
            return self._vehicle_id == other._vehicle_id
        return False

    def __hash__(self):
        return hash(self._vehicle_id)
