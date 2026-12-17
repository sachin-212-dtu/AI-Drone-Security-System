
import time
from datetime import datetime, timedelta
from config import SIMULATION_DELAY


# Simulated property locations
LOCATIONS = {
    "Main Gate": (28.7041, 77.1025),
    "Garage": (28.7043, 77.1027),
    "Parking Area": (28.7045, 77.1029),
    "Warehouse": (28.7047, 77.1031),
    "Restricted Zone": (28.7049, 77.1033)
}


def create_frame(frame_id, timestamp, location,
                 description, battery=90, altitude=25):

    latitude, longitude = LOCATIONS[location]

    return {
        "frame_id": frame_id,
        "timestamp": timestamp.isoformat(),
        "location": location,
        "latitude": latitude,
        "longitude": longitude,
        "altitude": altitude,
        "battery": battery,
        "description": description
    }


def generate_frames():

    start = datetime(2026, 12, 16, 9, 0, 0)

    # Minutes from start, location, description, battery
    scenarios = [
        (0, "Main Gate",
         "A blue Ford F150 truck enters the property.", 100),

        (1, "Main Gate",
         "The same blue Ford F150 is moving inside.", 99),

        (3, "Parking Area",
         "The blue Ford F150 moves towards the garage.", 98),

        (5, "Garage",
         "The blue Ford F150 is parked.", 97),

        (10, "Parking Area",
         "A person wearing a white shirt is walking.", 96),

        (15, "Warehouse",
         "Two workers are standing near the warehouse.", 95),

        (20, "Main Gate",
         "A white sedan enters the property.", 94),

        (22, "Parking Area",
         "The white sedan is parked.", 93),

        (30, "Main Gate",
         "The blue Ford F150 exits the property.", 92),

        (60, "Main Gate",
         "The white sedan exits the property.", 91),

        (120, "Warehouse",
         "A worker is carrying a box.", 90),

        (180, "Main Gate",
         "No unusual activity is visible.", 100),

        (240, "Garage",
         "A red motorcycle is parked.", 98),

        (300, "Parking Area",
         "A person is walking towards the warehouse.", 96),

        (360, "Warehouse",
         "Normal warehouse operations are visible.", 94),

        (420, "Main Gate",
         "A delivery van enters the property.", 92),

        (425, "Warehouse",
         "The delivery van is unloading boxes.", 91),

        (440, "Main Gate",
         "The delivery van exits the property.", 90),

        (540, "Main Gate",
         "The blue Ford F150 enters the property again.", 88),

        (541, "Main Gate",
         "The same blue Ford F150 is moving inside.", 87),

        (545, "Garage",
         "The blue Ford F150 is parked.", 86),

        (720, "Parking Area",
         "The parking area is empty.", 100),

        (780, "Main Gate",
         "The main gate is closed.", 98),

        (901, "Main Gate",
         "An unknown person wearing a black jacket is standing near the gate.", 95),

        (903, "Main Gate",
         "The same person in a black jacket remains near the gate.", 94),

        (906, "Main Gate",
         "The same person in a black jacket is still standing near the gate.", 93),

        (908, "Main Gate",
         "The person in a black jacket walks away.", 92),

        (920, "Restricted Zone",
         "An unknown person enters the restricted zone.", 90),

        (925, "Restricted Zone",
         "The person leaves the restricted zone.", 88),

        (940, "Warehouse",
         "Smoke is visible near the warehouse.", 85),

        (941, "Warehouse",
         "Fire and smoke are visible near the warehouse.", 84),

        (945, "Warehouse",
         "Smoke is still visible near the warehouse.", 82),

        (960, "Parking Area",
         "No unusual activity is visible.", 14),

        (961, "Main Gate",
         "The drone is returning towards its dock.", 10)
    ]

    frames = []

    for frame_id, scenario in enumerate(scenarios, start=1):

        minutes, location, description, battery = scenario

        timestamp = start + timedelta(minutes=minutes)

        frame = create_frame(
            frame_id,
            timestamp,
            location,
            description,
            battery
        )

        frames.append(frame)

    return frames


def simulate_live_feed(delay=SIMULATION_DELAY):

    for frame in generate_frames():

        yield frame

        if delay > 0:
            time.sleep(delay)


# Test the simulator
if __name__ == "__main__":

    frames = generate_frames()

    print("Total frames:", len(frames))
    print("-" * 60)

    for frame in frames:

        print(
            f"Frame {frame['frame_id']} | "
            f"{frame['timestamp']} | "
            f"{frame['location']} | "
            f"{frame['description']}"
        )
