import pytest

from exceptions.fleet_exceptions import InvalidVehicleDataError, ServiceNotFoundError
from maintenance.service_status import ServiceStatus
from models.car import Car
from models.motorcycle import Motorcycle
from models.truck import Truck
from models.vehicle import Vehicle


# --- Abstract base class ---

def test_vehicle_cannot_be_created_directly():
    with pytest.raises(TypeError):
        Vehicle("V-01", "Generic")


def test_subclasses_are_vehicles():
    assert isinstance(Car("C-01", "Corolla"), Vehicle)
    assert isinstance(Truck("T-01", "Transit"), Vehicle)
    assert isinstance(Motorcycle("M-01", "CB500F"), Vehicle)


def test_each_subclass_reports_its_type():
    assert Car("C-01", "Corolla").get_type() == "Car"
    assert Truck("T-01", "Transit").get_type() == "Truck"
    assert Motorcycle("M-01", "CB500F").get_type() == "Motorcycle"


# --- Validation in the constructor ---

def test_vehicle_id_is_stored_trimmed_and_upper_case():
    assert Car(" car-01 ", "Corolla").vehicle_id == "CAR-01"


def test_empty_vehicle_id_is_rejected():
    with pytest.raises(InvalidVehicleDataError):
        Car("", "Corolla")


def test_empty_model_is_rejected():
    with pytest.raises(InvalidVehicleDataError):
        Car("C-01", "  ")


def test_negative_mileage_is_rejected():
    with pytest.raises(InvalidVehicleDataError):
        Car("C-01", "Corolla", -1)


def test_text_mileage_is_rejected():
    with pytest.raises(InvalidVehicleDataError):
        Car("C-01", "Corolla", "abc")


# --- Encapsulation ---

def test_mileage_cannot_be_set_directly():
    car = Car("C-01", "Corolla", 1000)
    with pytest.raises(AttributeError):
        car.mileage = 5


def test_services_list_is_a_copy():
    car = Car("C-01", "Corolla")
    car.schedule_default_services()
    car.services.clear()
    assert len(car.services) == 2


# --- Equality and printing ---

def test_vehicles_with_same_id_are_equal():
    assert Car("C-01", "Corolla") == Truck("c-01", "Transit")
    assert Car("C-01", "Corolla") != Car("C-02", "Corolla")


def test_str_shows_id_type_model_details_and_mileage():
    car = Car("C-01", "Corolla", 1500, seats=4)
    assert str(car) == "C-01 - Car Corolla (4 seats) - 1500 km"


# --- Driving ---

def test_drive_adds_distance_to_mileage():
    car = Car("C-01", "Corolla", 1000)
    car.drive(250)
    assert car.mileage == 1250


def test_drive_rejects_zero_negative_or_text_distance():
    car = Car("C-01", "Corolla")
    for bad_distance in (0, -10, "50"):
        with pytest.raises(InvalidVehicleDataError):
            car.drive(bad_distance)


# --- Scheduling services ---

def test_schedule_service_defaults_to_current_mileage():
    car = Car("C-01", "Corolla", 4000)
    car.schedule_service("Oil change", 10000)
    service = car.get_service("Oil change")
    assert service.last_service_km == 4000
    assert service.next_due_km == 14000


def test_service_lookup_ignores_case():
    car = Car("C-01", "Corolla")
    car.schedule_service("Oil change", 10000)
    assert car.get_service("OIL CHANGE").name == "Oil change"


def test_duplicate_service_name_is_rejected():
    car = Car("C-01", "Corolla")
    car.schedule_service("Oil change", 10000)
    with pytest.raises(InvalidVehicleDataError):
        car.schedule_service("oil change", 5000)


def test_last_service_cannot_be_after_current_mileage():
    car = Car("C-01", "Corolla", 1000)
    with pytest.raises(InvalidVehicleDataError):
        car.schedule_service("Oil change", 10000, 2000)


def test_unknown_service_raises_service_not_found():
    car = Car("C-01", "Corolla")
    with pytest.raises(ServiceNotFoundError):
        car.get_service("Oil change")
    with pytest.raises(ServiceNotFoundError):
        car.complete_service("Oil change")


def test_complete_service_restarts_from_current_mileage():
    car = Car("C-01", "Corolla", 0)
    car.schedule_service("Oil change", 10000)
    car.drive(12000)
    car.complete_service("Oil change")

    service = car.get_service("Oil change")
    assert service.next_due_km == 22000
    assert service.status(car.mileage) == ServiceStatus.UPCOMING


def test_services_needing_attention_are_due_or_overdue():
    car = Car("C-01", "Corolla", 0)
    car.schedule_service("Oil change", 1000)
    car.schedule_service("Tire rotation", 2000)
    car.schedule_service("Inspection", 5000)
    car.drive(2000)

    names = [service.name for service in car.get_services_needing_attention()]
    assert names == ["Oil change", "Tire rotation"]


# --- Default services per type (polymorphism) ---

def test_default_services_differ_by_type():
    car = Car("C-01", "Corolla")
    truck = Truck("T-01", "Transit")
    motorcycle = Motorcycle("M-01", "CB500F")

    for vehicle in (car, truck, motorcycle):
        vehicle.schedule_default_services()

    assert car.get_service("Oil change").interval_km == 10000
    assert truck.get_service("Oil change").interval_km == 20000
    assert motorcycle.get_service("Oil change").interval_km == 5000
    assert motorcycle.get_service("Chain check").interval_km == 1000


def test_default_services_keep_existing_schedule():
    car = Car("C-01", "Corolla", 5000)
    car.schedule_service("Oil change", 7000, 1000)
    car.schedule_default_services()

    assert car.get_service("Oil change").interval_km == 7000
    assert car.get_service("Tire rotation").interval_km == 8000


# --- Subclass specific attributes ---

def test_car_seats():
    car = Car("C-01", "Corolla", seats=7)
    assert car.seats == 7
    assert car.get_details() == "7 seats"
    with pytest.raises(InvalidVehicleDataError):
        Car("C-02", "Corolla", seats=0)


def test_motorcycle_engine_size():
    motorcycle = Motorcycle("M-01", "CB500F", engine_cc=471)
    assert motorcycle.engine_cc == 471
    assert motorcycle.get_details() == "471 cc"
    with pytest.raises(InvalidVehicleDataError):
        Motorcycle("M-02", "CB500F", engine_cc=0)


def test_truck_loads_cargo_up_to_max_payload():
    truck = Truck("T-01", "Transit", max_payload_kg=1000)
    truck.load_cargo(600)
    truck.load_cargo(400)
    assert truck.cargo_kg == 1000
    assert truck.get_details() == "Cargo 1000/1000 kg"


def test_truck_rejects_cargo_over_max_payload():
    truck = Truck("T-01", "Transit", max_payload_kg=1000)
    truck.load_cargo(800)
    with pytest.raises(InvalidVehicleDataError):
        truck.load_cargo(300)
    assert truck.cargo_kg == 800


def test_truck_unload_empties_cargo():
    truck = Truck("T-01", "Transit")
    truck.load_cargo(500)
    truck.unload_cargo()
    assert truck.cargo_kg == 0


def test_to_row_adds_subclass_columns():
    truck = Truck("T-01", "Transit", 100, max_payload_kg=2000)
    truck.load_cargo(300)
    assert Car("C-01", "Corolla", 50, seats=4).to_row() == ["Car", "C-01", "Corolla", 50, 4]
    assert truck.to_row() == ["Truck", "T-01", "Transit", 100, 2000, 300]
    assert Motorcycle("M-01", "CB", 7, engine_cc=125).to_row() == ["Motorcycle", "M-01", "CB", 7, 125]
