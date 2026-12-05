import csv

from models.car import Car
from models.fleet import Fleet
from models.motorcycle import Motorcycle
from models.truck import Truck
from storage.file_manager import FileManager


def make_fleet():
    fleet = Fleet()

    car = Car("CAR-01", "Toyota Corolla", 0)
    car.schedule_service("Oil change", 10000)
    car.drive(10250)

    truck = Truck("TRK-01", "Ford Transit", 0)
    truck.schedule_service("Brake inspection", 20000)
    truck.drive(21000)
    truck.load_cargo(1200)

    motorcycle = Motorcycle("MOTO-01", "Honda CB500F", 3000)

    fleet.add_vehicle(car)
    fleet.add_vehicle(truck)
    fleet.add_vehicle(motorcycle)
    return fleet


def read_csv(filename):
    with open(filename, newline="", encoding="utf-8") as file:
        return list(csv.reader(file))


def test_save_then_load_gives_same_fleet(tmp_path):
    vehicles_file = tmp_path / "vehicles.csv"
    services_file = tmp_path / "services.csv"
    original = make_fleet()

    FileManager.save_fleet(original, vehicles_file, services_file)
    loaded, warnings = FileManager.load_fleet(vehicles_file, services_file)

    assert warnings == []
    assert len(loaded) == 3
    for vehicle in original.vehicles:
        loaded_vehicle = loaded.find_vehicle(vehicle.vehicle_id)
        assert loaded_vehicle.to_row() == vehicle.to_row()
        assert [s.to_row(vehicle.vehicle_id) for s in loaded_vehicle.services] == \
               [s.to_row(vehicle.vehicle_id) for s in vehicle.services]


def test_load_with_missing_files_gives_empty_fleet(tmp_path):
    fleet, warnings = FileManager.load_fleet(tmp_path / "none.csv", tmp_path / "none2.csv")
    assert len(fleet) == 0
    assert warnings == []


def test_load_skips_bad_lines_and_reports_them(tmp_path):
    vehicles_file = tmp_path / "vehicles.csv"
    services_file = tmp_path / "services.csv"
    vehicles_file.write_text(
        "Type,ID,Model,Mileage,Extra,Cargo\n"
        "Car,CAR-01,Corolla,1000,5\n"
        "Car,CAR-02,Golf,not-a-number,5\n"
        "Bus,BUS-01,Citaro,100,40\n",
        encoding="utf-8"
    )
    services_file.write_text(
        "Vehicle ID,Service,Interval,Last\n"
        "CAR-01,Oil change,10000,0\n"
        "GHOST-1,Oil change,10000,0\n",
        encoding="utf-8"
    )

    fleet, warnings = FileManager.load_fleet(vehicles_file, services_file)

    assert len(fleet) == 1
    assert fleet.find_vehicle("CAR-01").get_service("Oil change").interval_km == 10000
    assert len(warnings) == 3
    assert "line 3" in warnings[0]
    assert "line 4" in warnings[1]
    assert "line 3" in warnings[2]


def test_export_status_csv_writes_one_row_per_service(tmp_path):
    filename = tmp_path / "fleet_status.csv"

    FileManager.export_status_csv(make_fleet(), filename)
    rows = read_csv(filename)

    assert rows[0] == [
        "Vehicle ID", "Type", "Model", "Details", "Mileage (km)",
        "Service", "Interval (km)", "Last Service (km)", "Next Due (km)", "Status"
    ]
    assert rows[1] == [
        "CAR-01", "Car", "Toyota Corolla", "5 seats", "10250",
        "Oil change", "10000", "0", "10000", "Overdue"
    ]
    assert rows[2] == [
        "TRK-01", "Truck", "Ford Transit", "Cargo 1200/3500 kg", "21000",
        "Brake inspection", "20000", "0", "20000", "Overdue"
    ]
    assert rows[3] == [
        "MOTO-01", "Motorcycle", "Honda CB500F", "125 cc", "3000",
        "", "", "", "", "Not scheduled"
    ]
    assert len(rows) == 4


def test_save_creates_missing_folder(tmp_path):
    vehicles_file = tmp_path / "data" / "vehicles.csv"
    services_file = tmp_path / "data" / "services.csv"
    FileManager.save_fleet(make_fleet(), vehicles_file, services_file)
    assert vehicles_file.exists()
    assert services_file.exists()
