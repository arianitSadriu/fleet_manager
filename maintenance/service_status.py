from enum import Enum


class ServiceStatus(Enum):
    UPCOMING = "Upcoming"
    DUE = "Due"
    OVERDUE = "Overdue"

    def __str__(self):
        return self.value
