"""
HomeGuard Security System Simulator
Author: Анна
Description: A smart home monitoring system that processes sensor readings
             and triggers alerts for security, safety, and comfort issues.
"""

import random
from datetime import datetime, timedelta
import time

# ----------------------------
# Step 1: System configuration
# ----------------------------
HOME_MODES = ["HOME", "AWAY", "SLEEP"]
ALERT_SEVERITIES = ["LOW", "MEDIUM", "HIGH", "CRITICAL"]

# Default system state (you can change this when running the simulation)
current_mode = "AWAY"


# ----------------------------
# Step 2: Data structures
# ----------------------------
def create_sensor(sensor_id, location, sensor_type, threshold=None):
    """
    Creates a sensor data structure (dictionary).

    Parameters:
    - sensor_id: Unique identifier for the sensor
    - location: Where the sensor is located (e.g., "Living Room")
    - sensor_type: Type of sensor ("motion", "temperature", "door", "smoke")
    - threshold: Optional threshold value (can be used as a "low" threshold for temperature)

    Returns:
    - A dictionary representing the sensor
    """
    sensor = {
        "id": sensor_id,
        "location": location,
        "type": sensor_type,
        "threshold": threshold,
        "current_value": None,
        # Used for "door left open > 5 minutes"
        "opened_since": None,  # datetime when door became open, otherwise None
    }
    return sensor


def create_alert(severity, message, sensor_id, timestamp):
    """
    Creates an alert data structure (dictionary).

    Parameters:
    - severity: Alert severity level (LOW, MEDIUM, HIGH, CRITICAL)
    - message: Description of the alert
    - sensor_id: ID of the sensor that triggered the alert
    - timestamp: When the alert was triggered (string)

    Returns:
    - A dictionary representing the alert
    """
    alert = {
        "severity": severity,
        "message": message,
        "sensor_id": sensor_id,
        "timestamp": timestamp,
    }
    return alert


# Initialize sensors for the Peterson home (dictionary version)
sensors_dicts = [
    create_sensor("MOTION_001", "Living Room", "motion"),
    create_sensor("TEMP_001", "Kitchen", "temperature", threshold=35),
    create_sensor("DOOR_001", "Front Door", "door"),
    create_sensor("SMOKE_001", "Bedroom", "smoke"),
]

# Checkpoint prints
print(f"Initialized {len(sensors_dicts)} sensors")
for s in sensors_dicts:
    print(f"  - {s['id']}: {s['location']} ({s['type']})")


# ----------------------------
# Step 3: If/else logic
# ----------------------------
def is_abnormal_reading(sensor, reading_value):
    """
    Checks if a sensor reading is abnormal based on sensor type and thresholds.

    Rules:
    - temperature: abnormal if below 35°F or above 95°F
    - motion: abnormal if motion detected (True)
    - door: abnormal if door is open ("OPEN")
    - smoke: abnormal if smoke detected ("DETECTED")
    """
    sensor_type = sensor["type"]

    if sensor_type == "temperature":
        # Safety extremes
        if reading_value < 35:
            return True
        if reading_value > 95:
            return True
        return False

    elif sensor_type == "motion":
        return reading_value is True

    elif sensor_type == "door":
        return reading_value == "OPEN"

    elif sensor_type == "smoke":
        return reading_value == "DETECTED"

    else:
        # Unknown type: treat as not abnormal
        return False


def should_trigger_security_alert(sensor, reading_value, system_mode):
    """
    Determines if a security alert should be triggered.

    Rules:
    - In AWAY mode:
      - motion detected => security alert
      - door open => security alert
    - In HOME or SLEEP:
      - do not trigger these security alerts by default
    """
    if system_mode != "AWAY":
        return False

    if sensor["type"] == "motion" and reading_value is True:
        return True

    if sensor["type"] == "door" and reading_value == "OPEN":
        return True

    return False


# Step 3 checkpoint tests
test_sensor = create_sensor("TEMP_TEST", "Test Room", "temperature", threshold=35)
print(f"34°F is abnormal: {is_abnormal_reading(test_sensor, 34)}")  # True
print(f"68°F is abnormal: {is_abnormal_reading(test_sensor, 68)}")  # False

motion_sensor = create_sensor("MOTION_TEST", "Test Room", "motion")
print(f"Motion in AWAY triggers alert: {should_trigger_security_alert(motion_sensor, True, 'AWAY')}")  # True
print(f"Motion in HOME triggers alert: {should_trigger_security_alert(motion_sensor, True, 'HOME')}")  # False


# ----------------------------
# Step 4: Core functions
# ----------------------------
def generate_reading(sensor):
    """
    Generates a realistic reading for a sensor based on its type.

    Returns:
    - Temperature: int (30-100, with small chance of extremes)
    - Motion: boolean (True/False)
    - Door: "OPEN" or "CLOSED"
    - Smoke: "CLEAR" or "DETECTED" (rare)
    """
    sensor_type = sensor["type"]

    if sensor_type == "temperature":
        # Mostly normal range, sometimes too low/high
        roll = random.random()
        if roll < 0.85:
            return random.randint(60, 80)
        elif roll < 0.93:
            return random.randint(25, 34)   # frozen risk
        else:
            return random.randint(96, 110)  # equipment risk

    if sensor_type == "motion":
        return random.random() < 0.15  # 15% chance

    if sensor_type == "door":
        return "OPEN" if (random.random() < 0.10) else "CLOSED"

    if sensor_type == "smoke":
        return "DETECTED" if (random.random() < 0.02) else "CLEAR"

    return None


def trigger_alert(alert):
    """
    Displays an alert to the user.
    (No emojis per your preference.)
    """
    severity_tag = {
        "LOW": "[INFO]",
        "MEDIUM": "[WARN]",
        "HIGH": "[ALERT]",
        "CRITICAL": "[CRITICAL]",
    }.get(alert["severity"], "[ALERT]")

    print(f"{severity_tag} {alert['severity']}: {alert['message']}")


def log_event(message, timestamp=None):
    """
    Logs an event to the console.
    """
    if timestamp is None:
        timestamp = datetime.now().strftime("%H:%M:%S")
    print(f"[LOG] [{timestamp}] {message}")


def process_reading(sensor, reading_value, system_mode, sim_now, comfort_range=(65, 75)):
    """
    Processes a sensor reading and determines if alerts are needed.

    Returns:
    - A list of alert dictionaries (can be empty)
    """
    alerts = []
    timestamp = sim_now.strftime("%H:%M:%S")

    s_type = sensor["type"]
    s_loc = sensor["location"]

    # --- Track "door left open > 5 minutes" ---
    if s_type == "door":
        if reading_value == "OPEN":
            if sensor["opened_since"] is None:
                sensor["opened_since"] = sim_now
        else:
            sensor["opened_since"] = None

    # 1) Security alerts (AWAY mode)
    if should_trigger_security_alert(sensor, reading_value, system_mode):
        if s_type == "motion":
            alerts.append(create_alert(
                "HIGH",
                f"SECURITY: Motion detected in {s_loc} while in AWAY mode!",
                sensor["id"],
                timestamp
            ))
        elif s_type == "door":
            alerts.append(create_alert(
                "HIGH",
                f"SECURITY: {s_loc} opened while in AWAY mode!",
                sensor["id"],
                timestamp
            ))

    # 2) Safety alerts
    if s_type == "temperature":
        if reading_value < 35:
            alerts.append(create_alert(
                "CRITICAL",
                f"SAFETY: {s_loc} temperature {reading_value}°F is below 35°F (frozen pipe risk)!",
                sensor["id"],
                timestamp
            ))
        elif reading_value > 95:
            alerts.append(create_alert(
                "HIGH",
                f"SAFETY: {s_loc} temperature {reading_value}°F is above 95°F (equipment failure risk)!",
                sensor["id"],
                timestamp
            ))

    if s_type == "smoke" and reading_value == "DETECTED":
        alerts.append(create_alert(
            "CRITICAL",
            f"SAFETY: Smoke detected in {s_loc} (fire risk)!",
            sensor["id"],
            timestamp
        ))

    # 3) Comfort notifications (HOME mode only)
    if system_mode == "HOME" and s_type == "temperature":
        low, high = comfort_range
        if reading_value < low or reading_value > high:
            alerts.append(create_alert(
                "LOW",
                f"COMFORT: {s_loc} temperature {reading_value}°F is outside comfort range ({low}-{high}°F).",
                sensor["id"],
                timestamp
            ))

    # Door left open > 5 minutes (HOME mode only)
    if system_mode == "HOME" and s_type == "door" and sensor["opened_since"] is not None:
        if sim_now - sensor["opened_since"] > timedelta(minutes=5):
            alerts.append(create_alert(
                "MEDIUM",
                f"COMFORT: {s_loc} has been OPEN for more than 5 minutes.",
                sensor["id"],
                timestamp
            ))

    return alerts


# ----------------------------
# Step 5: Sensor class
# ----------------------------
class Sensor:
    """
    Represents a sensor in the HomeGuard system.
    """

    def __init__(self, sensor_id, location, sensor_type, threshold=None):
        self.id = sensor_id
        self.location = location
        self.type = sensor_type
        self.threshold = threshold
        self.current_value = None
        self.opened_since = None  # for door-open-duration logic

    def read(self):
        """
        Generates and stores a new reading for this sensor.
        """
        sensor_dict = {
            "id": self.id,
            "location": self.location,
            "type": self.type,
            "threshold": self.threshold
        }
        self.current_value = generate_reading(sensor_dict)
        return self.current_value

    def isAbnormal(self):
        """
        Checks if the current reading is abnormal.
        """
        sensor_dict = {
            "id": self.id,
            "location": self.location,
            "type": self.type,
            "threshold": self.threshold
        }
        return is_abnormal_reading(sensor_dict, self.current_value)

    def reset(self):
        self.current_value = None

    def __str__(self):
        status = "No reading" if self.current_value is None else str(self.current_value)
        return f"{self.id} ({self.location}): {status}"


# Step 5 checkpoint test
test_sensor_obj = Sensor("TEST_001", "Test Room", "temperature", threshold=35)
test_sensor_obj.read()
print(f"Sensor reading: {test_sensor_obj.current_value}")
print(f"Is abnormal: {test_sensor_obj.isAbnormal()}")
print(f"Sensor info: {test_sensor_obj}")


# ----------------------------
# Step 6: Integrate everything (simulation)
# ----------------------------
def run_simulation(duration_minutes=5, system_mode="AWAY", sleep_seconds=0.3):
    """
    Runs the HomeGuard security system simulation.

    Each loop iteration simulates 1 minute.
    """
    if system_mode not in HOME_MODES:
        raise ValueError(f"system_mode must be one of {HOME_MODES}")

    print("=" * 50)
    print("=== HomeGuard Security System ===")
    print("=" * 50)
    print(f"Mode: {system_mode}\n")

    # Create sensor objects
    sensors = [
        Sensor("MOTION_001", "Living Room", "motion"),
        Sensor("TEMP_001", "Kitchen", "temperature", threshold=35),
        Sensor("DOOR_001", "Front Door", "door"),
        Sensor("SMOKE_001", "Bedroom", "smoke"),
    ]

    # For multi-trigger detection in AWAY mode
    break_in_multi_trigger_count = 2

    sim_now = datetime.now()

    for minute in range(duration_minutes):
        current_time = sim_now.strftime("%H:%M:%S")
        print(f"\nTime: {current_time}")

        triggered_security_sensors = 0

        # Read all sensors
        for sensor in sensors:
            reading = sensor.read()

            # Display reading formatted
            if sensor.type == "temperature":
                status = "Normal" if 65 <= reading <= 75 else "Abnormal"
                print(f"[READING] {sensor.location} Temperature: {reading}°F ({status})")
            elif sensor.type == "motion":
                status = "DETECTED" if reading else "No activity"
                print(f"[READING] {sensor.location} Motion: {status}")
            elif sensor.type == "door":
                print(f"[READING] {sensor.location}: {reading}")
            elif sensor.type == "smoke":
                print(f"[READING] {sensor.location} Smoke: {reading}")

            # Process reading -> alerts
            sensor_dict = {
                "id": sensor.id,
                "location": sensor.location,
                "type": sensor.type,
                "threshold": sensor.threshold,
                "opened_since": sensor.opened_since
            }

            alerts = process_reading(
                sensor=sensor_dict,
                reading_value=reading,
                system_mode=system_mode,
                sim_now=sim_now
            )

            # Keep door timing state aligned (if process_reading updated it)
            sensor.opened_since = sensor_dict.get("opened_since")

            # Count security triggers for multi-trigger detection (AWAY mode)
            if system_mode == "AWAY":
                if sensor.type == "motion" and reading is True:
                    triggered_security_sensors += 1
                if sensor.type == "door" and reading == "OPEN":
                    triggered_security_sensors += 1

            # Trigger alerts
            for alert in alerts:
                trigger_alert(alert)
                if alert["severity"] in ["HIGH", "CRITICAL"]:
                    log_event("Sending notification to homeowner...", timestamp=current_time)

        # Multi-trigger break-in detection (possible break-in)
        if system_mode == "AWAY" and triggered_security_sensors >= break_in_multi_trigger_count:
            alert = create_alert(
                "CRITICAL",
                f"SECURITY: Multiple sensors triggered ({triggered_security_sensors}) in AWAY mode (possible break-in)!",
                "SYSTEM",
                current_time
            )
            trigger_alert(alert)
            log_event("Escalating to emergency contact...", timestamp=current_time)

        # Advance simulated time by 1 minute
        sim_now += timedelta(minutes=1)

        # Small delay for readability
        time.sleep(sleep_seconds)

    print("\n" + "=" * 50)
    print("Simulation complete!")
    print("=" * 50)


# ----------------------------
# Step 7: Run tests
# ----------------------------
if __name__ == "__main__":
    # Security test
    run_simulation(duration_minutes=3, system_mode="AWAY")

    # Comfort test (HOME mode)
    run_simulation(duration_minutes=3, system_mode="HOME")

