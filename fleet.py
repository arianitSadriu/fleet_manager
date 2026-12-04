import csv


class Fleet:
    def __init__(self):
        self.vehicles = []

    def add_vehicle(self, vehicle):
        for existing_vehicle in self.vehicles:
            if existing_vehicle.vehicle_id == vehicle.vehicle_id:
                raise ValueError("That vehicle ID is already registered.")

        self.vehicles.append(vehicle)

    def show_overdue_services(self):
        found_overdue = False

        for vehicle in self.vehicles:
            for name in vehicle.services:
                if vehicle.service_status(name) == "Overdue":
                    km_overdue = vehicle.mileage - vehicle.next_due_km(name)
                    print(
                        vehicle.vehicle_id + ": " + name,
                        "is", km_overdue, "km overdue."
                    )
                    found_overdue = True

        if not found_overdue:
            print("No overdue services.")

    def export_csv(self, filename):
        with open(filename, "w", newline="", encoding="utf-8") as file:
            writer = csv.writer(file)
            writer.writerow([
                "Vehicle ID", "Type", "Model", "Mileage (km)",
                "Service", "Interval (km)", "Last Service (km)",
                "Next Due (km)", "Status"
            ])

            for vehicle in self.vehicles:
                vehicle_info = [
                    vehicle.vehicle_id,
                    vehicle.get_type(),
                    vehicle.model,
                    vehicle.mileage
                ]

                if not vehicle.services:
                    writer.writerow(
                        vehicle_info + ["", "", "", "", "Not scheduled"]
                    )
                else:
                    for name in vehicle.services:
                        service = vehicle.services[name]
                        writer.writerow(vehicle_info + [
                            name,
                            service["interval"],
                            service["last_service_km"],
                            vehicle.next_due_km(name),
                            vehicle.service_status(name)
                        ])