import csv

import pytest

from vehicles import Car, Truck, Motorcycle
from fleet import Fleet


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


def test_duplicate_vehicle_id_is_rejected():
    fleet = Fleet()
    fleet.add_vehicle(Car("CAR-01", "Corolla"))
    with pytest.raises(ValueError):
        fleet.add_vehicle(Truck("CAR-01", "Transit"))


def test_no_overdue_services_returns_empty_list():
    fleet = Fleet()
    car = Car("CAR-01", "Corolla")
    car.schedule_service("Oil change", 10000)
    fleet.add_vehicle(car)
    assert fleet.get_overdue_services() == []


def test_overdue_services_sorted_most_overdue_first():
    fleet = make_fleet()
    assert fleet.get_overdue_services() == [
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


def test_export_csv_writes_one_row_per_service(tmp_path):
    fleet = make_fleet()
    filename = tmp_path / "fleet_status.csv"

    fleet.export_csv(filename)

    with open(filename, newline="", encoding="utf-8") as file:
        rows = list(csv.reader(file))

    assert rows[0] == [
        "Vehicle ID", "Type", "Model", "Details", "Mileage (km)",
        "Service", "Interval (km)", "Last Service (km)",
        "Next Due (km)", "Status"
    ]
    assert rows[1] == [
        "CAR-01", "Car", "Toyota Corolla", "5 seats", "10250",
        "Oil change", "10000", "0", "10000", "Overdue"
    ]
    assert rows[2] == [
        "TRK-01", "Truck", "Ford Transit", "Cargo 0/3500 kg", "21000",
        "Brake inspection", "20000", "0", "20000", "Overdue"
    ]
    assert rows[3] == [
        "MOTO-01", "Motorcycle", "Honda CB500F", "125 cc", "3000",
        "", "", "", "", "Not scheduled"
    ]
    assert len(rows) == 4
