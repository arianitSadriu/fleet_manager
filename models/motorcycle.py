from exceptions.fleet_exceptions import InvalidVehicleDataError
from models.vehicle import Vehicle
from utils.validators import is_positive


class Motorcycle(Vehicle):
    def __init__(self, vehicle_id, model, mileage=0, engine_cc=125):
        super().__init__(vehicle_id, model, mileage)

        if not is_positive(engine_cc):
            raise InvalidVehicleDataError("Engine size must be a whole number greater than zero.")

        self._engine_cc = engine_cc

    @property
    def engine_cc(self):
        return self._engine_cc

    def get_type(self):
        return "Motorcycle"

    def get_details(self):
        return f"{self._engine_cc} cc"

    def get_default_services(self):
        return {
            "Oil change": 5000,
            "Chain check": 1000
        }

    def to_row(self):
        return super().to_row() + [self._engine_cc]
