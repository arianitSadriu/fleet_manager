import pytest

from vehicles import Vehicle, Car, Truck, Motorcycle


# --- Vehicle base class ---

def test_new_vehicle_starts_with_given_mileage():
    vehicle = Vehicle("V-01", "Generic", 1500)
    assert vehicle.mileage == 1500
    assert vehicle.services == {}


def test_negative_mileage_is_rejected():
    with pytest.raises(ValueError):
        Vehicle("V-01", "Generic", -1)


def test_empty_vehicle_id_is_rejected():
    with pytest.raises(ValueError):
        Vehicle("", "Generic")


def test_drive_adds_distance_to_mileage():
    vehicle = Vehicle("V-01", "Generic", 1000)
    vehicle.drive(250)
    assert vehicle.mileage == 1250


def test_drive_rejects_zero_or_negative_distance():
    vehicle = Vehicle("V-01", "Generic")
    with pytest.raises(ValueError):
        vehicle.drive(0)
    with pytest.raises(ValueError):
        vehicle.drive(-10)


# --- Scheduling services ---

def test_schedule_service_defaults_to_current_mileage():
    vehicle = Vehicle("V-01", "Generic", 4000)
    vehicle.schedule_service("Oil change", 10000)
    assert vehicle.services["Oil change"]["last_service_km"] == 4000
    assert vehicle.next_due_km("Oil change") == 14000


def test_schedule_service_rejects_bad_interval():
    vehicle = Vehicle("V-01", "Generic")
    with pytest.raises(ValueError):
        vehicle.schedule_service("Oil change", 0)


def test_schedule_service_rejects_duplicate_name():
    vehicle = Vehicle("V-01", "Generic")
    vehicle.schedule_service("Oil change", 10000)
    with pytest.raises(ValueError):
        vehicle.schedule_service("Oil change", 5000)


def test_last_service_cannot_be_after_current_mileage():
    vehicle = Vehicle("V-01", "Generic", 1000)
    with pytest.raises(ValueError):
        vehicle.schedule_service("Oil change", 10000, 2000)


def test_unknown_service_raises_value_error():
    vehicle = Vehicle("V-01", "Generic")
    with pytest.raises(ValueError):
        vehicle.next_due_km("Oil change")
    with pytest.raises(ValueError):
        vehicle.complete_service("Oil change")


# --- Service status ---

def test_status_is_upcoming_before_due_km():
    vehicle = Vehicle("V-01", "Generic", 0)
    vehicle.schedule_service("Oil change", 10000)
    vehicle.drive(9999)
    assert vehicle.service_status("Oil change") == "Upcoming"


def test_status_is_due_at_exact_due_km():
    vehicle = Vehicle("V-01", "Generic", 0)
    vehicle.schedule_service("Oil change", 10000)
    vehicle.drive(10000)
    assert vehicle.service_status("Oil change") == "Due"


def test_status_is_overdue_after_due_km():
    vehicle = Vehicle("V-01", "Generic", 0)
    vehicle.schedule_service("Oil change", 10000)
    vehicle.drive(10001)
    assert vehicle.service_status("Oil change") == "Overdue"


def test_complete_service_resets_from_current_mileage():
    vehicle = Vehicle("V-01", "Generic", 0)
    vehicle.schedule_service("Oil change", 10000)
    vehicle.drive(12000)
    vehicle.complete_service("Oil change")
    assert vehicle.next_due_km("Oil change") == 22000
    assert vehicle.service_status("Oil change") == "Upcoming"


# --- Subclasses ---

def test_each_subclass_reports_its_type():
    assert Car("C-01", "Corolla").get_type() == "Car"
    assert Truck("T-01", "Transit").get_type() == "Truck"
    assert Motorcycle("M-01", "CB500F").get_type() == "Motorcycle"


def test_subclasses_are_vehicles():
    assert isinstance(Car("C-01", "Corolla"), Vehicle)
    assert isinstance(Truck("T-01", "Transit"), Vehicle)
    assert isinstance(Motorcycle("M-01", "CB500F"), Vehicle)


def test_car_keeps_base_attributes_and_seats():
    car = Car("C-01", "Corolla", 500, seats=7)
    assert car.vehicle_id == "C-01"
    assert car.mileage == 500
    assert car.seats == 7
    assert car.get_details() == "7 seats"


def test_car_needs_at_least_one_seat():
    with pytest.raises(ValueError):
        Car("C-01", "Corolla", seats=0)


def test_motorcycle_engine_size():
    motorcycle = Motorcycle("M-01", "CB500F", engine_cc=471)
    assert motorcycle.engine_cc == 471
    assert motorcycle.get_details() == "471 cc"
    with pytest.raises(ValueError):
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
    with pytest.raises(ValueError):
        truck.load_cargo(300)
    assert truck.cargo_kg == 800


def test_truck_unload_empties_cargo():
    truck = Truck("T-01", "Transit")
    truck.load_cargo(500)
    truck.unload_cargo()
    assert truck.cargo_kg == 0


# --- Default services per vehicle type ---

def test_default_services_differ_by_type():
    car = Car("C-01", "Corolla")
    truck = Truck("T-01", "Transit")
    motorcycle = Motorcycle("M-01", "CB500F")

    car.schedule_default_services()
    truck.schedule_default_services()
    motorcycle.schedule_default_services()

    assert car.services["Oil change"]["interval"] == 10000
    assert truck.services["Oil change"]["interval"] == 20000
    assert motorcycle.services["Oil change"]["interval"] == 5000
    assert "Chain check" in motorcycle.services
    assert "Chain check" not in car.services


def test_default_services_keep_existing_schedule():
    car = Car("C-01", "Corolla", 5000)
    car.schedule_service("Oil change", 7000, 1000)
    car.schedule_default_services()

    assert car.services["Oil change"]["interval"] == 7000
    assert car.services["Oil change"]["last_service_km"] == 1000
    assert "Tire rotation" in car.services
