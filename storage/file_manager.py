import csv
import os

from exceptions.fleet_exceptions import FleetError
from models.fleet import Fleet
from models.vehicle_factory import VehicleFactory

VEHICLES_HEADER = [
    "Type", "Vehicle ID", "Model", "Mileage (km)",
    "Seats / Max payload (kg) / Engine (cc)", "Cargo (kg)"
]
SERVICES_HEADER = ["Vehicle ID", "Service", "Interval (km)", "Last Service (km)"]
STATUS_HEADER = [
    "Vehicle ID", "Type", "Model", "Details", "Mileage (km)",
    "Service", "Interval (km)", "Last Service (km)", "Next Due (km)", "Status"
]


class FileManager:
    """Saves and loads the fleet, and exports the status report."""

    # ---------- Load ----------

    @staticmethod
    def load_fleet(vehicles_file, services_file):
        # Returns (fleet, warnings). A bad line is skipped and reported,
        # so one broken line does not stop the whole file from loading.
        fleet = Fleet()
        warnings = []

        for line_number, row in FileManager._read_rows(vehicles_file):
            try:
                fleet.add_vehicle(VehicleFactory.vehicle_from_row(row))
            except FleetError as error:
                warnings.append(f"{vehicles_file} line {line_number} skipped: {error}")

        for line_number, row in FileManager._read_rows(services_file):
            try:
                vehicle_id, name, interval_km, last_service_km = VehicleFactory.service_from_row(row)
                vehicle = fleet.find_vehicle(vehicle_id)
                vehicle.schedule_service(name, interval_km, last_service_km)
            except FleetError as error:
                warnings.append(f"{services_file} line {line_number} skipped: {error}")

        return fleet, warnings

    @staticmethod
    def _read_rows(filename):
        # Returns (line number, row) pairs, without the header and empty lines.
        # A missing file just means nothing has been saved yet.
        if not os.path.exists(filename):
            return []

        rows = []
        with open(filename, newline="", encoding="utf-8") as file:
            reader = csv.reader(file)
            next(reader, None)  # skip header

            for line_number, row in enumerate(reader, start=2):
                if row:
                    rows.append((line_number, row))

        return rows

    # ---------- Save ----------

    @staticmethod
    def save_fleet(fleet, vehicles_file, services_file):
        vehicle_rows = []
        service_rows = []

        for vehicle in fleet.vehicles:
            vehicle_rows.append(vehicle.to_row())
            for service in vehicle.services:
                service_rows.append(service.to_row(vehicle.vehicle_id))

        FileManager._write_rows(vehicles_file, VEHICLES_HEADER, vehicle_rows)
        FileManager._write_rows(services_file, SERVICES_HEADER, service_rows)

    @staticmethod
    def export_status_csv(fleet, filename):
        rows = []

        for vehicle in fleet.vehicles:
            vehicle_info = [
                vehicle.vehicle_id,
                vehicle.get_type(),
                vehicle.model,
                vehicle.get_details(),
                vehicle.mileage
            ]

            if not vehicle.services:
                rows.append(vehicle_info + ["", "", "", "", "Not scheduled"])

            for service in vehicle.services:
                rows.append(vehicle_info + [
                    service.name,
                    service.interval_km,
                    service.last_service_km,
                    service.next_due_km,
                    str(service.status(vehicle.mileage))
                ])

        FileManager._write_rows(filename, STATUS_HEADER, rows)

    @staticmethod
    def _write_rows(filename, header, rows):
        folder = os.path.dirname(filename)
        if folder:
            os.makedirs(folder, exist_ok=True)

        with open(filename, "w", newline="", encoding="utf-8") as file:
            writer = csv.writer(file)
            writer.writerow(header)
            writer.writerows(rows)
