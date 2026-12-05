from exceptions.fleet_exceptions import FleetError, InvalidInputError
from models.car import Car
from models.fleet import Fleet
from models.motorcycle import Motorcycle
from models.truck import Truck
from models.vehicle_factory import VehicleFactory
from storage.file_manager import FileManager
from utils.console_input import ask_text, ask_int, ask_optional_int, ask_yes_no


class FleetApp:
    """Console application: menus, user input, saving and loading."""

    def __init__(self, vehicles_file, services_file):
        self._vehicles_file = vehicles_file
        self._services_file = services_file
        self._fleet = Fleet()

    # ==================== LOAD / SAVE ====================

    def load(self):
        self._fleet, warnings = FileManager.load_fleet(self._vehicles_file, self._services_file)

        for warning in warnings:
            print("Warning:", warning)

        print(f"Loaded {len(self._fleet)} vehicle(s).")

        overdue_count = len(self._fleet.get_overdue_services())
        if overdue_count > 0:
            print(f"{overdue_count} service(s) overdue - see Reports.")

    def save(self):
        FileManager.save_fleet(self._fleet, self._vehicles_file, self._services_file)
        print("Fleet saved.")

    # ==================== SERVICE WARNINGS ====================

    def _warn_about_services(self, vehicle):
        # Called after mileage or services change, so the user sees right away
        # if something is now Due or Overdue.
        for service in vehicle.get_services_needing_attention():
            status = service.status(vehicle.mileage)
            km_overdue = service.km_overdue(vehicle.mileage)

            message = f"WARNING: {vehicle.vehicle_id} {service.name} is {status}"
            if km_overdue > 0:
                message += f" by {km_overdue} km"

            print(message + ".")

    # ==================== MAIN MENU ====================

    def run(self):
        try:
            while True:
                print()
                print("#######################################")
                print("#        VEHICLE FLEET MANAGER        #")
                print("#######################################")
                print("V - Vehicles")
                print("M - Maintenance")
                print("R - Reports")
                print("S - Save")
                print("X - Save and exit")

                choice = input("\nChoice: ").strip().upper()

                # Each choice runs in its own try, so one bad input
                # only cancels that action and the menu keeps running.
                try:
                    match choice:
                        case "V":
                            self._vehicle_menu()
                        case "M":
                            self._maintenance_menu()
                        case "R":
                            self._reports_menu()
                        case "S":
                            self.save()
                        case "X":
                            self.save()
                            print("Goodbye.")
                            return
                        case _:
                            print("Invalid choice!")
                except FleetError as error:
                    print("Error:", error)
                except OSError as error:
                    # File problems: CSV open in Excel, no permission, ...
                    print("File error:", error)
        except (KeyboardInterrupt, EOFError):
            print()
            print("Exited without saving.")

    # ==================== SUBMENUS ====================

    def _vehicle_menu(self):
        print("\n1. Add vehicle")
        print("2. List vehicles")
        print("3. Remove vehicle")
        print("4. Record trip")
        print("5. Load / unload truck cargo")
        print("6. Load sample vehicles")
        print("0. Back")

        match input("Choice: ").strip():
            case "1":
                self._add_vehicle()
            case "2":
                self._list_vehicles()
            case "3":
                self._remove_vehicle()
            case "4":
                self._record_trip()
            case "5":
                self._manage_cargo()
            case "6":
                self._load_sample_vehicles()
            case "0":
                return
            case _:
                raise InvalidInputError("Invalid choice.")

    def _maintenance_menu(self):
        print("\n1. Schedule service")
        print("2. Schedule default services for a vehicle")
        print("3. Complete service")
        print("0. Back")

        match input("Choice: ").strip():
            case "1":
                self._schedule_service()
            case "2":
                self._schedule_default_services()
            case "3":
                self._complete_service()
            case "0":
                return
            case _:
                raise InvalidInputError("Invalid choice.")

    def _reports_menu(self):
        print("\n1. Show overdue services")
        print("2. Export fleet status to CSV")
        print("0. Back")

        match input("Choice: ").strip():
            case "1":
                self._show_overdue_services()
            case "2":
                self._export_csv()
            case "0":
                return
            case _:
                raise InvalidInputError("Invalid choice.")

    # ==================== VEHICLE ACTIONS ====================

    def _add_vehicle(self):
        print("\n=== ADD VEHICLE ===")
        print("Type: 1) Car  2) Truck  3) Motorcycle")
        type_choice = ask_int("Choice: ")

        if type_choice not in (1, 2, 3):
            raise InvalidInputError("Unknown vehicle type.")

        vehicle_type = VehicleFactory.VEHICLE_TYPES[type_choice - 1]
        extra_prompts = {
            "Car": "Number of seats: ",
            "Truck": "Max payload (kg): ",
            "Motorcycle": "Engine size (cc): "
        }

        vehicle_id = ask_text("Vehicle ID: ")
        model = ask_text("Model: ")
        mileage = ask_int("Current mileage (km): ")
        extra = ask_int(extra_prompts[vehicle_type])

        vehicle = VehicleFactory.create_vehicle(vehicle_type, vehicle_id, model, mileage, extra)
        self._fleet.add_vehicle(vehicle)
        print("\nVehicle added!")
        print(vehicle)

        if ask_yes_no(f"Schedule default services for this {vehicle_type.lower()}?"):
            vehicle.schedule_default_services()
            print("Default services scheduled.")

    def _list_vehicles(self):
        print("\n=== VEHICLES ===")

        if len(self._fleet) == 0:
            print("No vehicles registered.")
            return

        for vehicle in self._fleet.vehicles:
            print()
            print(vehicle)

            if not vehicle.services:
                print("   No services scheduled.")

            for service in vehicle.services:
                print(f"   {service} - {service.status(vehicle.mileage)}")

    def _remove_vehicle(self):
        vehicle_id = ask_text("Vehicle ID: ")
        vehicle = self._fleet.find_vehicle(vehicle_id)

        if ask_yes_no(f"Remove {vehicle}?"):
            self._fleet.remove_vehicle(vehicle_id)
            print("Vehicle removed.")
        else:
            print("Nothing removed.")

    def _record_trip(self):
        vehicle = self._fleet.find_vehicle(ask_text("Vehicle ID: "))
        distance = ask_int("Distance driven (km): ")

        vehicle.drive(distance)
        print(f"{vehicle.vehicle_id} mileage is now {vehicle.mileage} km.")
        self._warn_about_services(vehicle)

    def _manage_cargo(self):
        vehicle = self._fleet.find_vehicle(ask_text("Vehicle ID: "))

        if not isinstance(vehicle, Truck):
            raise InvalidInputError("Only trucks can carry cargo.")

        print("Current cargo:", vehicle.get_details())
        action = ask_int("1) Load cargo  2) Unload all: ")

        match action:
            case 1:
                vehicle.load_cargo(ask_int("Weight to load (kg): "))
            case 2:
                vehicle.unload_cargo()
            case _:
                raise InvalidInputError("Unknown cargo option.")

        print("Cargo now:", vehicle.get_details())

    def _load_sample_vehicles(self):
        car = Car("CAR-01", "Toyota Corolla", 9750, seats=5)
        truck = Truck("TRK-01", "Ford Transit", 40000, max_payload_kg=3500)
        motorcycle = Motorcycle("MOTO-01", "Honda CB500F", 3000, engine_cc=471)

        # Raises an error if the sample vehicles are already in the fleet.
        for vehicle in (car, truck, motorcycle):
            self._fleet.add_vehicle(vehicle)

        car.schedule_service("Oil change", 10000, 0)
        car.schedule_service("Tire rotation", 8000, 2500)
        truck.schedule_service("Brake inspection", 20000, 20000)

        for vehicle in (car, truck, motorcycle):
            vehicle.schedule_default_services()

        car.drive(500)
        motorcycle.drive(1200)
        truck.load_cargo(1200)

        print("Sample vehicles loaded: CAR-01, TRK-01, MOTO-01.")

    # ==================== MAINTENANCE ACTIONS ====================

    def _schedule_service(self):
        vehicle = self._fleet.find_vehicle(ask_text("Vehicle ID: "))
        name = ask_text("Service name: ")
        interval = ask_int("Interval (km): ")
        last_service_km = ask_optional_int("Last service at km (Enter = current mileage): ")

        vehicle.schedule_service(name, interval, last_service_km)
        service = vehicle.get_service(name)
        print(f"Scheduled. Next {service.name} due at {service.next_due_km} km.")
        self._warn_about_services(vehicle)

    def _schedule_default_services(self):
        vehicle = self._fleet.find_vehicle(ask_text("Vehicle ID: "))
        vehicle.schedule_default_services()

        print(f"Services for {vehicle.vehicle_id}:")
        for service in vehicle.services:
            print("  ", service)

    def _complete_service(self):
        vehicle = self._fleet.find_vehicle(ask_text("Vehicle ID: "))

        if not vehicle.services:
            print(f"{vehicle.vehicle_id} has no scheduled services.")
            return

        print("Scheduled services:")
        for service in vehicle.services:
            print(f"   {service.name} - {service.status(vehicle.mileage)}")

        name = ask_text("Service name: ")
        vehicle.complete_service(name)

        service = vehicle.get_service(name)
        print(f"{service.name} completed. Next due at {service.next_due_km} km.")

    # ==================== REPORTS ====================

    def _show_overdue_services(self):
        print("\n=== OVERDUE SERVICES ===")
        overdue = self._fleet.get_overdue_services()

        if not overdue:
            print("No overdue services.")
            return

        for km_overdue, vehicle_id, name in overdue:
            print(f"{vehicle_id}: {name} is {km_overdue} km overdue.")

    def _export_csv(self):
        filename = input("File name (Enter = fleet_status.csv): ").strip()
        if not filename:
            filename = "fleet_status.csv"

        FileManager.export_status_csv(self._fleet, filename)
        print("Fleet status exported to", filename)
