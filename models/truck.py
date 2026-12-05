from exceptions.fleet_exceptions import InvalidVehicleDataError
from models.vehicle import Vehicle
from utils.validators import is_positive


class Truck(Vehicle):
    def __init__(self, vehicle_id, model, mileage=0, max_payload_kg=3500):
        super().__init__(vehicle_id, model, mileage)

        if not is_positive(max_payload_kg):
            raise InvalidVehicleDataError("Max payload must be a whole number greater than zero.")

        self._max_payload_kg = max_payload_kg
        self._cargo_kg = 0

    @property
    def max_payload_kg(self):
        return self._max_payload_kg

    @property
    def cargo_kg(self):
        return self._cargo_kg

    def get_type(self):
        return "Truck"

    def get_details(self):
        return f"Cargo {self._cargo_kg}/{self._max_payload_kg} kg"

    def get_default_services(self):
        return {
            "Oil change": 20000,
            "Brake inspection": 20000
        }

    def load_cargo(self, weight_kg):
        if not is_positive(weight_kg):
            raise InvalidVehicleDataError("Cargo weight must be a whole number greater than zero.")

        if self._cargo_kg + weight_kg > self._max_payload_kg:
            free_kg = self._max_payload_kg - self._cargo_kg
            raise InvalidVehicleDataError(f"Cargo would exceed max payload. Only {free_kg} kg free.")

        self._cargo_kg += weight_kg

    def unload_cargo(self):
        self._cargo_kg = 0

    def to_row(self):
        return super().to_row() + [self._max_payload_kg, self._cargo_kg]
