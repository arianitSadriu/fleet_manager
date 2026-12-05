from vehicles import Car, Truck, Motorcycle
from fleet import Fleet


def print_overdue_services(fleet):
    overdue = fleet.get_overdue_services()

    if not overdue:
        print("No overdue services.")
        return

    for km_overdue, vehicle_id, name in overdue:
        print(vehicle_id + ": " + name, "is", km_overdue, "km overdue.")


def main():
    fleet = Fleet()

    car = Car("CAR-01", "Toyota Corolla", 9750, seats=5)
    truck = Truck("TRK-01", "Ford Transit", 40000, max_payload_kg=3500)
    motorcycle = Motorcycle("MOTO-01", "Honda CB500F", 3000, engine_cc=471)

    fleet.add_vehicle(car)
    fleet.add_vehicle(truck)
    fleet.add_vehicle(motorcycle)

    # Example intervals for testing the program.
    car.schedule_service("Oil change", 10000, 0)
    car.schedule_service("Tire rotation", 8000, 2500)
    truck.schedule_service("Brake inspection", 20000, 20000)

    # Fill in the remaining services with each vehicle type's defaults.
    car.schedule_default_services()
    truck.schedule_default_services()
    motorcycle.schedule_default_services()

    try:
        car.drive(500)
        motorcycle.drive(1200)
        truck.load_cargo(1200)
    except ValueError as error:
        print("Could not update vehicle:", error)

    print_overdue_services(fleet)

    try:
        fleet.export_csv("fleet_status.csv")
    except OSError as error:
        print("Could not export fleet status:", error)
    else:
        print("Fleet status exported to fleet_status.csv.")


if __name__ == "__main__":
    main()
