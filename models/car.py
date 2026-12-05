from exceptions.fleet_exceptions import InvalidVehicleDataError
from models.vehicle import Vehicle
from utils.validators import is_positive


class Car(Vehicle):
    def __init__(self, vehicle_id, model, mileage=0, seats=5):
        super().__init__(vehicle_id, model, mileage)

        if not is_positive(seats):
            raise InvalidVehicleDataError("A car must have at least one seat.")

        self._seats = seats

    @property
    def seats(self):
        return self._seats

    def get_type(self):
        return "Car"

    def get_details(self):
        return f"{self._seats} seats"

    def get_default_services(self):
        return {
            "Oil change": 10000,
            "Tire rotation": 8000
        }

    def to_row(self):
        return super().to_row() + [self._seats]
