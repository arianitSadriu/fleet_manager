import pytest

from exceptions.fleet_exceptions import InvalidVehicleDataError
from maintenance.maintenance_service import MaintenanceService
from maintenance.service_status import ServiceStatus


def test_next_due_is_last_service_plus_interval():
    service = MaintenanceService("Oil change", 10000, 2500)
    assert service.next_due_km == 12500


def test_status_is_upcoming_before_due_km():
    service = MaintenanceService("Oil change", 10000, 0)
    assert service.status(9999) == ServiceStatus.UPCOMING


def test_status_is_due_at_exact_due_km():
    service = MaintenanceService("Oil change", 10000, 0)
    assert service.status(10000) == ServiceStatus.DUE


def test_status_is_overdue_after_due_km():
    service = MaintenanceService("Oil change", 10000, 0)
    assert service.status(10001) == ServiceStatus.OVERDUE


def test_km_overdue_is_zero_when_not_overdue():
    service = MaintenanceService("Oil change", 10000, 0)
    assert service.km_overdue(9000) == 0
    assert service.km_overdue(10250) == 250


def test_complete_restarts_interval():
    service = MaintenanceService("Oil change", 10000, 0)
    service.complete(10400)
    assert service.next_due_km == 20400


def test_status_prints_as_readable_text():
    assert str(ServiceStatus.OVERDUE) == "Overdue"


def test_invalid_service_data_is_rejected():
    with pytest.raises(InvalidVehicleDataError):
        MaintenanceService("", 10000, 0)
    with pytest.raises(InvalidVehicleDataError):
        MaintenanceService("Oil change", 0, 0)
    with pytest.raises(InvalidVehicleDataError):
        MaintenanceService("Oil change", 10000, -5)
