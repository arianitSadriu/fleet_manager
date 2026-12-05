from exceptions.fleet_exceptions import InvalidVehicleDataError
from models.car import Car
from models.motorcycle import Motorcycle
from models.truck import Truck


class VehicleFactory:
    """Builds the right Vehicle subclass from a type name or a saved CSV row."""

    VEHICLE_TYPES = ["Car", "Truck", "Motorcycle"]

    @staticmethod
    def create_vehicle(vehicle_type, vehicle_id, model, mileage, extra):
        # extra = seats for a Car, max payload (kg) for a Truck, engine cc for a Motorcycle.
        match str(vehicle_type).strip().lower():
            case "car":
                return Car(vehicle_id, model, mileage, seats=extra)
            case "truck":
                return Truck(vehicle_id, model, mileage, max_payload_kg=extra)
            case "motorcycle":
                return Motorcycle(vehicle_id, model, mileage, engine_cc=extra)
            case _:
                raise InvalidVehicleDataError(f"Unknown vehicle type: {vehicle_type}")

    @staticmethod
    def vehicle_from_row(row):
        # Car:        Car,CAR-01,Toyota Corolla,9750,5
        # Truck:      Truck,TRK-01,Ford Transit,40000,3500,1200   (last = cargo kg)
        # Motorcycle: Motorcycle,MOTO-01,Honda CB500F,3000,471
        if len(row) < 5:
            raise InvalidVehicleDataError("Not enough columns for a vehicle.")

        vehicle_type = row[0]
        expected_columns = 6 if vehicle_type.strip().lower() == "truck" else 5

        if len(row) != expected_columns:
            raise InvalidVehicleDataError(
                f"A {vehicle_type} row needs {expected_columns} columns, found {len(row)}."
            )

        vehicle = VehicleFactory.create_vehicle(
            vehicle_type,
            row[1],
            row[2],
            VehicleFactory._to_int(row[3]),
            VehicleFactory._to_int(row[4])
        )

        if isinstance(vehicle, Truck):
            cargo_kg = VehicleFactory._to_int(row[5])
            if cargo_kg > 0:
                vehicle.load_cargo(cargo_kg)

        return vehicle

    @staticmethod
    def service_from_row(row):
        # CAR-01,Oil change,10000,0
        if len(row) != 4:
            raise InvalidVehicleDataError(f"A service row needs 4 columns, found {len(row)}.")

        vehicle_id = row[0]
        name = row[1]
        interval_km = VehicleFactory._to_int(row[2])
        last_service_km = VehicleFactory._to_int(row[3])
        return vehicle_id, name, interval_km, last_service_km

    @staticmethod
    def _to_int(value):
        try:
            return int(value.strip())
        except ValueError:
            raise InvalidVehicleDataError(f"Invalid number: '{value}'")
