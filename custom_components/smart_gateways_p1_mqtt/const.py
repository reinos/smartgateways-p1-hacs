from datetime import timedelta
from homeassistant.helpers.entity import EntityCategory

DOMAIN = "smart_gateways_p1_mqtt"
# MQTT data comes in real-time, so we update less frequently
SCAN_INTERVAL = timedelta(seconds=30)

# MQTT topic pattern - will be generated from sensor definitions
DEFAULT_MQTT_TOPIC = "dsmr/"

# Sensor configuration mapping for known fields with proper units, device classes, MQTT topics and entity categories
SENSOR_CONFIG = {
    # Electricity readings (dsmr/reading/*) - Main sensors
    "electricity_equipment_id": {"unit": None, "device_class": None, "state_class": None, "topic": "dsmr/reading/electricity_equipment_id", "entity_category": None},
    "gas_equipment_id": {"unit": None, "device_class": None, "state_class": None, "topic": "dsmr/reading/gas_equipment_id", "entity_category": None},
    "electricity_tariff": {"unit": None, "device_class": None, "state_class": None, "topic": "dsmr/reading/electricity_tariff", "entity_category": None},
    "electricity_delivered_1": {"unit": "kWh", "device_class": "energy", "state_class": "total_increasing", "topic": "dsmr/reading/electricity_delivered_1", "entity_category": None},
    "electricity_delivered_2": {"unit": "kWh", "device_class": "energy", "state_class": "total_increasing", "topic": "dsmr/reading/electricity_delivered_2", "entity_category": None},
    "electricity_returned_1": {"unit": "kWh", "device_class": "energy", "state_class": "total_increasing", "topic": "dsmr/reading/electricity_returned_1", "entity_category": None},
    "electricity_returned_2": {"unit": "kWh", "device_class": "energy", "state_class": "total_increasing", "topic": "dsmr/reading/electricity_returned_2", "entity_category": None},
    "reactive_electricity_delivered_1": {"unit": "kVArh", "device_class": "reactive_power", "state_class": "total_increasing", "topic": "dsmr/reading/reactive_electricity_delivered_1", "entity_category": None},
    "reactive_electricity_returned_1": {"unit": "kVArh", "device_class": "reactive_power", "state_class": "total_increasing", "topic": "dsmr/reading/reactive_electricity_returned_1", "entity_category": None},
    "reactive_electricity_delivered_2": {"unit": "kVArh", "device_class": "reactive_power", "state_class": "total_increasing", "topic": "dsmr/reading/reactive_electricity_delivered_2", "entity_category": None},
    "reactive_electricity_returned_2": {"unit": "kVArh", "device_class": "reactive_power", "state_class": "total_increasing", "topic": "dsmr/reading/reactive_electricity_returned_2", "entity_category": None},
    "electricity_currently_delivered": {"unit": "kW", "device_class": "power", "state_class": "measurement", "topic": "dsmr/reading/electricity_currently_delivered", "entity_category": None},
    "electricity_currently_returned": {"unit": "kW", "device_class": "power", "state_class": "measurement", "topic": "dsmr/reading/electricity_currently_returned", "entity_category": None},
    
    # Phase measurements (dsmr/reading/*) - Main sensors
    "phase_currently_delivered_l1": {"unit": "W", "device_class": "power", "state_class": "measurement", "topic": "dsmr/reading/phase_currently_delivered_l1", "entity_category": None},
    "phase_currently_delivered_l2": {"unit": "W", "device_class": "power", "state_class": "measurement", "topic": "dsmr/reading/phase_currently_delivered_l2", "entity_category": None},
    "phase_currently_delivered_l3": {"unit": "W", "device_class": "power", "state_class": "measurement", "topic": "dsmr/reading/phase_currently_delivered_l3", "entity_category": None},
    "phase_currently_returned_l1": {"unit": "W", "device_class": "power", "state_class": "measurement", "topic": "dsmr/reading/phase_currently_returned_l1", "entity_category": None},
    "phase_currently_returned_l2": {"unit": "W", "device_class": "power", "state_class": "measurement", "topic": "dsmr/reading/phase_currently_returned_l2", "entity_category": None},
    "phase_currently_returned_l3": {"unit": "W", "device_class": "power", "state_class": "measurement", "topic": "dsmr/reading/phase_currently_returned_l3", "entity_category": None},
    "phase_voltage_l1": {"unit": "V", "device_class": "voltage", "state_class": "measurement", "topic": "dsmr/reading/phase_voltage_l1", "entity_category": None},
    "phase_voltage_l2": {"unit": "V", "device_class": "voltage", "state_class": "measurement", "topic": "dsmr/reading/phase_voltage_l2", "entity_category": None},
    "phase_voltage_l3": {"unit": "V", "device_class": "voltage", "state_class": "measurement", "topic": "dsmr/reading/phase_voltage_l3", "entity_category": None},
    "phase_power_current_l1": {"unit": "A", "device_class": "current", "state_class": "measurement", "topic": "dsmr/reading/phase_power_current_l1", "entity_category": None},
    "phase_power_current_l2": {"unit": "A", "device_class": "current", "state_class": "measurement", "topic": "dsmr/reading/phase_power_current_l2", "entity_category": None},
    "phase_power_current_l3": {"unit": "A", "device_class": "current", "state_class": "measurement", "topic": "dsmr/reading/phase_power_current_l3", "entity_category": None},
    
    # Hourly usage (dsmr/reading/*) - Main sensors
    "electricity_hourly_usage": {"unit": "kWh", "device_class": "energy", "state_class": "measurement", "topic": "dsmr/reading/electricity_hourly_usage", "entity_category": None},
    "gas_hourly_usage": {"unit": "m³", "device_class": "gas", "state_class": "measurement", "topic": "dsmr/reading/gas_hourly_usage", "entity_category": None},
    
    # Gas consumption (dsmr/consumption/gas/*) - Main sensors
    "delivered": {"unit": "m³", "device_class": "gas", "state_class": "total_increasing", "topic": "dsmr/consumption/gas/delivered", "entity_category": None},
    
    # Smart gateway info (dsmr/smart_gateways/*) - Diagnostic sensors
    "update_available": {"unit": None, "device_class": None, "state_class": None, "topic": "dsmr/smart_gateways/update_available", "entity_category": EntityCategory.DIAGNOSTIC},
    "running_firmware_version": {"unit": None, "device_class": None, "state_class": None, "topic": "dsmr/smart_gateways/running_firmware_version", "entity_category": EntityCategory.DIAGNOSTIC},
    "available_firmware_version": {"unit": None, "device_class": None, "state_class": None, "topic": "dsmr/smart_gateways/available_firmware_version", "entity_category": EntityCategory.DIAGNOSTIC},
    "mac_address": {"unit": None, "device_class": None, "state_class": None, "topic": "dsmr/smart_gateways/mac_address", "entity_category": EntityCategory.DIAGNOSTIC},
    "ip_address": {"unit": None, "device_class": None, "state_class": None, "topic": "dsmr/smart_gateways/ip_address", "entity_category": EntityCategory.DIAGNOSTIC},
    "wifi_rssi": {"unit": "dBm", "device_class": "signal_strength", "state_class": "measurement", "topic": "dsmr/smart_gateways/wifi_rssi", "entity_category": EntityCategory.DIAGNOSTIC},
    "startup_time": {"unit": None, "device_class": "timestamp", "state_class": None, "topic": "dsmr/smart_gateways/startup_time", "entity_category": EntityCategory.DIAGNOSTIC},
}

def generate_sensor_name(path_parts, key):
    """Generate a human-readable sensor name from path and key."""
    # Convert key to readable format
    readable_key = key.replace("_", " ").title()
    
    # Special cases for better naming
    if "l1" in key.lower():
        readable_key = readable_key.replace("L1", "L1")
    elif "l2" in key.lower():
        readable_key = readable_key.replace("L2", "L2")
    elif "l3" in key.lower():
        readable_key = readable_key.replace("L3", "L3")
    
    # Return clean, readable name without prefix
    return readable_key

def discover_sensors_from_data(data, parent_path=[]):
    """Recursively discover all possible sensors from the data structure."""
    sensors = []
    
    if isinstance(data, dict):
        for key, value in data.items():
            current_path = parent_path + [key]
            
            if isinstance(value, dict):
                # Recurse into nested dictionaries
                sensors.extend(discover_sensors_from_data(value, current_path))
            elif isinstance(value, (int, float, str, bool)):
                # This is a leaf value - create a sensor
                sensor_name = generate_sensor_name(parent_path, key)
                
                # Generate MQTT topic from the path
                mqtt_topic = "/".join(current_path)
                
                # Determine entity category based on path
                entity_category = None
                if len(current_path) >= 2 and current_path[1] == "smart_gateways":
                    entity_category = EntityCategory.DIAGNOSTIC
                
                # Get config for this key, or use defaults
                config = SENSOR_CONFIG.get(key, {
                    "unit": None, 
                    "device_class": None, 
                    "state_class": None,
                    "topic": mqtt_topic,
                    "entity_category": entity_category
                })
                
                # If no topic is defined in config, use the generated one
                if "topic" not in config:
                    config["topic"] = mqtt_topic
                
                # If no entity_category is defined in config, use the determined one
                if "entity_category" not in config:
                    config["entity_category"] = entity_category
                
                sensor_info = (
                    sensor_name,
                    current_path,  # Keep the path for data access
                    config["unit"],
                    config["device_class"],
                    config["state_class"],
                    1,  # multiplier
                    config["topic"],  # MQTT topic
                    config["entity_category"]  # Entity category for dashboard organization
                )
                sensors.append(sensor_info)
    
    return sensors

def get_all_sensor_topics():
    """Get all MQTT topics that should be subscribed to."""
    topics = set()
    
    # Add all predefined topics from SENSOR_CONFIG
    for config in SENSOR_CONFIG.values():
        if "topic" in config:
            topics.add(config["topic"])
    
    return list(topics)