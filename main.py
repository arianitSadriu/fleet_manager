import os

from app.fleet_app import FleetApp

DATA_FOLDER = "data"


def main():
    app = FleetApp(
        os.path.join(DATA_FOLDER, "vehicles.csv"),
        os.path.join(DATA_FOLDER, "services.csv")
    )

    try:
        app.load()
    except OSError as error:
        print("Could not load saved data:", error)

    app.run()


if __name__ == "__main__":
    main()
