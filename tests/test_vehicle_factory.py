import pytest

from exceptions.fleet_exceptions import InvalidVehicleDataError
from models.car import Car
from models.motorcycle import Motorcycle
from models.truck import Truck
from models.vehicle_factory import VehicleFactory


def test_create_vehicle_returns_right_subclass():
    assert isinstance(VehicleFactory.create_vehicle("Car", "C-01", "Corolla", 0, 5), Car)
    assert isinstance(VehicleFactory.create_vehicle("truck", "T-01", "Transit", 0, 3500), Truck)
    assert isinstance(VehicleFactory.create_vehicle("MOTORCYCLE", "M-01", "CB", 0, 125), Motorcycle)


def test_create_vehicle_with_unknown_type_is_rejected():
    with pytest.raises(InvalidVehicleDataError):
        VehicleFactory.create_vehicle("Bus", "B-01", "Citaro", 0, 40)


def test_vehicle_from_row_reads_car():
    car = VehicleFactory.vehicle_from_row(["Car", "CAR-01", "Toyota Corolla", "9750", "5"])
    assert isinstance(car, Car)
    assert car.mileage == 9750
    assert car.seats == 5


def test_vehicle_from_row_restores_truck_cargo():
    truck = VehicleFactory.vehicle_from_row(["Truck", "TRK-01", "Ford Transit", "40000", "3500", "1200"])
    assert truck.max_payload_kg == 3500
    assert truck.cargo_kg == 1200


def test_vehicle_from_row_is_reverse_of_to_row():
    original = Truck("TRK-01", "Ford Transit", 40000, 3500)
    original.load_cargo(700)
    row = [str(value) for value in original.to_row()]
    assert VehicleFactory.vehicle_from_row(row).to_row() == original.to_row()


def test_vehicle_from_row_rejects_wrong_column_count():
    with pytest.raises(InvalidVehicleDataError):
        VehicleFactory.vehicle_from_row(["Car", "CAR-01", "Corolla", "100"])
    with pytest.raises(InvalidVehicleDataError):
        VehicleFactory.vehicle_from_row(["Truck", "TRK-01", "Transit", "100", "3500"])


def test_vehicle_from_row_rejects_bad_number():
    with pytest.raises(InvalidVehicleDataError):
        VehicleFactory.vehicle_from_row(["Car", "CAR-01", "Corolla", "lots", "5"])


def test_service_from_row():
    row = ["CAR-01", "Oil change", "10000", "2500"]
    assert VehicleFactory.service_from_row(row) == ("CAR-01", "Oil change", 10000, 2500)


def test_service_from_row_rejects_wrong_column_count():
    with pytest.raises(InvalidVehicleDataError):
        VehicleFactory.service_from_row(["CAR-01", "Oil change", "10000"])
