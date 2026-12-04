class Vehicle:
    def __init__(self, vehicle_id, model, mileage=0):
        if mileage < 0:
            raise ValueError("Mileage cannot be negative.")

        self.vehicle_id = vehicle_id
        self.model = model
        self.mileage = mileage
        self.services = {}

    def get_type(self):
        return "Vehicle"

    def drive(self, distance):
        if distance <= 0:
            raise ValueError("Distance must be greater than zero.")

        self.mileage += distance

    def schedule_service(self, name, interval, last_service_km=None):
        if interval <= 0:
            raise ValueError("Service interval must be greater than zero.")

        if name in self.services:
            raise ValueError("This service is already scheduled.")

        # If no previous service mileage is given, start from today's mileage.
        if last_service_km is None:
            last_service_km = self.mileage

        if last_service_km < 0 or last_service_km > self.mileage:
            raise ValueError("Service mileage must be between 0 and current mileage.")

        self.services[name] = {
            "interval": interval,
            "last_service_km": last_service_km
        }

    def complete_service(self, name):
        if name not in self.services:
            raise ValueError("This service is not scheduled.")

        self.services[name]["last_service_km"] = self.mileage

    def next_due_km(self, name):
        service = self.services[name]
        return service["last_service_km"] + service["interval"]

    def service_status(self, name):
        due_km = self.next_due_km(name)

        if self.mileage > due_km:
            return "Overdue"
        elif self.mileage == due_km:
            return "Due"
        else:
            return "Upcoming"


class Car(Vehicle):
    def get_type(self):
        return "Car"


class Truck(Vehicle):
    def get_type(self):
        return "Truck"


class Motorcycle(Vehicle):
    def get_type(self):
        return "Motorcycle"

