from exceptions.fleet_exceptions import InvalidVehicleDataError, VehicleNotFoundError
from models.vehicle import Vehicle


class Fleet:
    """Holds every vehicle. All lookups go through the vehicle ID."""

    def __init__(self):
        self._vehicles = []

    @property
    def vehicles(self):
        # A copy, so code outside cannot add or remove vehicles without the checks below.
        return list(self._vehicles)

    def __len__(self):
        return len(self._vehicles)

    def add_vehicle(self, vehicle):
        if not isinstance(vehicle, Vehicle):
            raise InvalidVehicleDataError("Only Car, Truck or Motorcycle objects can be added.")

        # "in" uses Vehicle.__eq__, so this compares vehicle IDs.
        if vehicle in self._vehicles:
            raise InvalidVehicleDataError(f"Vehicle ID {vehicle.vehicle_id} is already registered.")

        self._vehicles.append(vehicle)

    def find_vehicle(self, vehicle_id):
        wanted_id = vehicle_id.strip().upper() if isinstance(vehicle_id, str) else vehicle_id

        for vehicle in self._vehicles:
            if vehicle.vehicle_id == wanted_id:
                return vehicle

        raise VehicleNotFoundError(f"No vehicle with ID {vehicle_id}.")

    def remove_vehicle(self, vehicle_id):
        vehicle = self.find_vehicle(vehicle_id)
        self._vehicles.remove(vehicle)
        return vehicle

    def get_overdue_services(self):
        # Returns (km_overdue, vehicle_id, service_name) tuples, most overdue first.
        overdue = []

        for vehicle in self._vehicles:
            for service in vehicle.services:
                km_overdue = service.km_overdue(vehicle.mileage)
                if km_overdue > 0:
                    overdue.append((km_overdue, vehicle.vehicle_id, service.name))

        return sorted(overdue, reverse=True)
