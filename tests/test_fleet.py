import pytest

from exceptions.fleet_exceptions import InvalidVehicleDataError, VehicleNotFoundError
from models.car import Car
from models.fleet import Fleet
from models.motorcycle import Motorcycle
from models.truck import Truck


def make_fleet():
    fleet = Fleet()

    car = Car("CAR-01", "Toyota Corolla", 0)
    car.schedule_service("Oil change", 10000)
    car.drive(10250)

    truck = Truck("TRK-01", "Ford Transit", 0)
    truck.schedule_service("Brake inspection", 20000)
    truck.drive(21000)

    motorcycle = Motorcycle("MOTO-01", "Honda CB500F", 3000)

    fleet.add_vehicle(car)
    fleet.add_vehicle(truck)
    fleet.add_vehicle(motorcycle)
    return fleet


def test_add_vehicle_stores_vehicle():
    fleet = Fleet()
    car = Car("CAR-01", "Corolla")
    fleet.add_vehicle(car)
    assert fleet.vehicles == [car]
    assert len(fleet) == 1


def test_only_vehicles_can_be_added():
    with pytest.raises(InvalidVehicleDataError):
        Fleet().add_vehicle("CAR-01")


def test_duplicate_vehicle_id_is_rejected():
    fleet = Fleet()
    fleet.add_vehicle(Car("CAR-01", "Corolla"))
    with pytest.raises(InvalidVehicleDataError):
        fleet.add_vehicle(Truck("car-01", "Transit"))


def test_vehicles_list_is_a_copy():
    fleet = make_fleet()
    fleet.vehicles.clear()
    assert len(fleet) == 3


def test_find_vehicle_ignores_case_and_spaces():
    fleet = make_fleet()
    assert fleet.find_vehicle(" trk-01 ").model == "Ford Transit"


def test_find_unknown_vehicle_raises_not_found():
    with pytest.raises(VehicleNotFoundError):
        make_fleet().find_vehicle("BUS-99")


def test_remove_vehicle():
    fleet = make_fleet()
    removed = fleet.remove_vehicle("CAR-01")
    assert removed.vehicle_id == "CAR-01"
    assert len(fleet) == 2
    with pytest.raises(VehicleNotFoundError):
        fleet.find_vehicle("CAR-01")


def test_remove_unknown_vehicle_raises_not_found():
    with pytest.raises(VehicleNotFoundError):
        make_fleet().remove_vehicle("BUS-99")


def test_no_overdue_services_returns_empty_list():
    fleet = Fleet()
    car = Car("CAR-01", "Corolla")
    car.schedule_service("Oil change", 10000)
    fleet.add_vehicle(car)
    assert fleet.get_overdue_services() == []


def test_overdue_services_sorted_most_overdue_first():
    assert make_fleet().get_overdue_services() == [
        (1000, "TRK-01", "Brake inspection"),
        (250, "CAR-01", "Oil change"),
    ]


def test_service_that_is_exactly_due_is_not_overdue():
    fleet = Fleet()
    car = Car("CAR-01", "Corolla", 0)
    car.schedule_service("Oil change", 10000)
    car.drive(10000)
    fleet.add_vehicle(car)
    assert fleet.get_overdue_services() == []
