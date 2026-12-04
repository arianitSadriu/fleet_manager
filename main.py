from vehicles import Car, Truck, Motorcycle
from fleet import Fleet


def main():
    fleet = Fleet()

    car = Car("CAR-01", "Toyota Corolla", 9750)
    truck = Truck("TRK-01", "Ford Transit", 40000)
    motorcycle = Motorcycle("MOTO-01", "Honda CB500F", 3000)

    fleet.add_vehicle(car)
    fleet.add_vehicle(truck)
    fleet.add_vehicle(motorcycle)

    # Example intervals for testing the program.
    car.schedule_service("Oil change", 10000, 0)
    car.schedule_service("Tire rotation", 8000, 2500)
    truck.schedule_service("Brake inspection", 20000, 20000)

    try:
        car.drive(500)
    except ValueError as error:
        print("Could not record the trip:", error)

    fleet.show_overdue_services()
    try:
        fleet.export_csv("fleet_status.csv")
    except OSError as error:
        print("Could not export fleet status:", error)
    else:
        print("Fleet status exported to fleet_status.csv.")


if __name__ == "__main__":
    main()