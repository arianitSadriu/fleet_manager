class Vehicle:
    def __init__(self, vehicle_id, model, mileage=0):
        if not vehicle_id:
            raise ValueError("Vehicle ID cannot be empty.")

        if mileage < 0:
            raise ValueError("Mileage cannot be negative.")

        self.vehicle_id = vehicle_id
        self.model = model
        self.mileage = mileage
        self.services = {}

    def get_type(self):
        return "Vehicle"

    def get_details(self):
        return ""

    def get_default_services(self):
        # Each subclass returns its own {service name: interval in km}.
        return {}

    def schedule_default_services(self):
        defaults = self.get_default_services()

        for name in defaults:
            if name not in self.services:
                self.schedule_service(name, defaults[name])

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

    def check_service_exists(self, name):
        if name not in self.services:
            raise ValueError("This service is not scheduled.")

    def complete_service(self, name):
        self.check_service_exists(name)
        self.services[name]["last_service_km"] = self.mileage

    def next_due_km(self, name):
        self.check_service_exists(name)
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
    def __init__(self, vehicle_id, model, mileage=0, seats=5):
        super().__init__(vehicle_id, model, mileage)

        if seats <= 0:
            raise ValueError("A car must have at least one seat.")

        self.seats = seats

    def get_type(self):
        return "Car"

    def get_details(self):
        return str(self.seats) + " seats"

    def get_default_services(self):
        return {
            "Oil change": 10000,
            "Tire rotation": 8000
        }


class Truck(Vehicle):
    def __init__(self, vehicle_id, model, mileage=0, max_payload_kg=3500):
        super().__init__(vehicle_id, model, mileage)

        if max_payload_kg <= 0:
            raise ValueError("Max payload must be greater than zero.")

        self.max_payload_kg = max_payload_kg
        self.cargo_kg = 0

    def get_type(self):
        return "Truck"

    def get_details(self):
        return (
            "Cargo " + str(self.cargo_kg) + "/"
            + str(self.max_payload_kg) + " kg"
        )

    def get_default_services(self):
        return {
            "Oil change": 20000,
            "Brake inspection": 20000
        }

    def load_cargo(self, weight_kg):
        if weight_kg <= 0:
            raise ValueError("Cargo weight must be greater than zero.")

        if self.cargo_kg + weight_kg > self.max_payload_kg:
            raise ValueError("Cargo would exceed the truck's max payload.")

        self.cargo_kg += weight_kg

    def unload_cargo(self):
        self.cargo_kg = 0


class Motorcycle(Vehicle):
    def __init__(self, vehicle_id, model, mileage=0, engine_cc=125):
        super().__init__(vehicle_id, model, mileage)

        if engine_cc <= 0:
            raise ValueError("Engine size must be greater than zero.")

        self.engine_cc = engine_cc

    def get_type(self):
        return "Motorcycle"

    def get_details(self):
        return str(self.engine_cc) + " cc"

    def get_default_services(self):
        return {
            "Oil change": 5000,
            "Chain check": 1000
        }
