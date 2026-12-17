
import re
from datetime import datetime

from config import (
    NIGHT_START_HOUR,
    NIGHT_END_HOUR,
    LOITERING_THRESHOLD_SECONDS,
    LOW_BATTERY_THRESHOLD,
    RESTRICTED_AREAS
)


class AlertEngine:

    def __init__(self):

        # Memory of stationary persons
        self.person_tracking = {}

        # Prevent repeated alerts for active incidents
        self.active_alerts = set()

        # Maximum gap between tracking observations
        self.max_tracking_gap = 180

    def is_night(self, timestamp):

        hour = datetime.fromisoformat(timestamp).hour

        return (
            hour >= NIGHT_START_HOUR
            or hour < NIGHT_END_HOUR
        )

    def create_alert(self, frame, alert_type,
                     severity, message, recommendation):

        return {
            "frame_id": frame["frame_id"],
            "alert_type": alert_type,
            "severity": severity,
            "message": message,
            "recommendation": recommendation
        }

    def analyse(self, frame):

        alerts = []
        current_conditions = set()

        timestamp = datetime.fromisoformat(
            frame["timestamp"]
        )

        location = frame["location"]
        time_text = timestamp.strftime("%H:%M")

        def emit(alert_type, severity, message,
                 recommendation, scope="global"):

            key = (alert_type, scope)
            current_conditions.add(key)

            if key not in self.active_alerts:

                alerts.append(
                    self.create_alert(
                        frame,
                        alert_type,
                        severity,
                        message,
                        recommendation
                    )
                )

        # Rule 1: Low battery
        if frame["battery"] < LOW_BATTERY_THRESHOLD:

            emit(
                "LOW_BATTERY",
                "High",
                f"Drone battery is {frame['battery']}%.",
                "Return the drone to its charging dock."
            )

        # Handle failed AI analysis
        if frame.get("analysis_status") == "failed":

            emit(
                "ANALYSIS_FAILURE",
                "Warning",
                f"Frame analysis failed at {time_text}.",
                "Review the frame manually or retry analysis."
            )

            self.person_tracking.clear()

            self.active_alerts = (
                current_conditions |
                {
                    key for key in self.active_alerts
                    if key[0] not in {
                        "LOW_BATTERY",
                        "ANALYSIS_FAILURE"
                    }
                }
            )

            return alerts

        # Rule 2: Fire and smoke
        hazards = {
            hazard.lower().strip()
            for hazard in frame.get("hazards", [])
        }

        if "fire" in hazards:

            emit(
                "FIRE_DETECTED",
                "Critical",
                f"Possible fire at {location}, {time_text}.",
                "Notify emergency personnel and verify the hazard.",
                location
            )

        if "smoke" in hazards:

            emit(
                "SMOKE_DETECTED",
                "High",
                f"Smoke detected at {location}, {time_text}.",
                "Request immediate safety inspection.",
                location
            )

        stationary_persons = set()

        for obj in frame.get("objects", []):

            object_type = obj.get(
                "object_type", ""
            ).lower().strip()

            if object_type != "person":
                continue

            activity = obj.get(
                "activity", ""
            ).lower().strip()

            identity = obj.get(
                "identity", "unknown"
            ).lower().strip()

            color = obj.get(
                "color", "unknown"
            ).lower().strip()

            # Normalize identity for consistent tracking
            normalized_identity = re.sub(
                r"\b(person|wearing|in|a|an|the|same|unknown)\b",
                "",
                identity
            )

            normalized_identity = " ".join(
                normalized_identity.split()
            )

            if not normalized_identity:
                normalized_identity = "unknown"

            person_key = (
                normalized_identity,
                color,
                location
            )

            # Rule 3: Nighttime activity
            if (
                self.is_night(frame["timestamp"])
                and location == "Main Gate"
            ):

                emit(
                    "NIGHT_ACTIVITY",
                    "Medium",
                    f"Person observed at {location}, {time_text}.",
                    "Ask security personnel to verify the activity.",
                    location
                )

            # Rule 4: Restricted area
            if location in RESTRICTED_AREAS:

                emit(
                    "RESTRICTED_AREA",
                    "High",
                    f"Person observed in {location}, {time_text}.",
                    "Verify whether the person has authorization.",
                    location
                )

            # Rule 5: Context-aware loitering
            stationary_activities = {
                "standing",
                "remaining",
                "stationary",
                "waiting",
                "loitering"
            }

            if (
                activity in stationary_activities
                and location == "Main Gate"
                and self.is_night(frame["timestamp"])
            ):

                stationary_persons.add(person_key)

                previous = self.person_tracking.get(
                    person_key
                )

                if previous is None:

                    self.person_tracking[person_key] = {
                        "first_seen": timestamp,
                        "last_seen": timestamp
                    }

                else:

                    gap = (
                        timestamp - previous["last_seen"]
                    ).total_seconds()

                    if gap > self.max_tracking_gap or gap < 0:

                        self.person_tracking[person_key] = {
                            "first_seen": timestamp,
                            "last_seen": timestamp
                        }

                    else:

                        previous["last_seen"] = timestamp

                first_seen = self.person_tracking[
                    person_key
                ]["first_seen"]

                duration = (
                    timestamp - first_seen
                ).total_seconds()

                if duration >= LOITERING_THRESHOLD_SECONDS:

                    minutes = int(duration / 60)

                    emit(
                        "LOITERING",
                        "High",
                        f"Person loitering at {location} "
                        f"for {minutes} minutes, {time_text}.",
                        "Request security personnel to investigate.",
                        person_key
                    )

        # Remove tracking when person is no longer observed
        for key in list(self.person_tracking):

            if key not in stationary_persons:

                del self.person_tracking[key]

        self.active_alerts = current_conditions

        return alerts


# Independent testing without API calls
if __name__ == "__main__":

    from simulator import generate_frames

    engine = AlertEngine()
    frames = generate_frames()

    total_alerts = 0

    for frame in frames:

        description = frame["description"].lower()

        # Mock detector output for rule testing
        frame["objects"] = []
        frame["hazards"] = []
        frame["analysis_status"] = "mock_test"

        if "black jacket" in description:

            activity = (
                "walking"
                if "walks away" in description
                else "standing"
            )

            frame["objects"].append({
                "object_type": "person",
                "subtype": "unknown",
                "color": "black",
                "identity": "black jacket",
                "activity": activity
            })

        elif "person" in description:

            frame["objects"].append({
                "object_type": "person",
                "subtype": "unknown",
                "color": "unknown",
                "identity": "unknown",
                "activity": "walking"
            })

        if "fire" in description:
            frame["hazards"].append("fire")

        if "smoke" in description:
            frame["hazards"].append("smoke")

        alerts = engine.analyse(frame)

        for alert in alerts:

            total_alerts += 1

            print(
                f"[{alert['severity']}] "
                f"{alert['alert_type']}"
            )

            print(alert["message"])

            print(
                "Recommendation:",
                alert["recommendation"]
            )

            print("-" * 60)

    print("Total alerts:", total_alerts)
