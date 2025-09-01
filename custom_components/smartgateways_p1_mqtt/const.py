from datetime import timedelta

DOMAIN = "smart_gateways_p1_mqtt"
# MQTT data comes in real-time, so we update less frequently
SCAN_INTERVAL = timedelta(seconds=30)

# DSMR Electricity sensors
ELECTRICITY_SENSORS = [
    # Current usage/delivery
    ("DSMR Current Power Delivered", ["dsmr", "reading", "electricity_currently_delivered"], "kW", "power", "measurement", 1),
    ("DSMR Current Power Returned", ["dsmr", "reading", "electricity_currently_returned"], "kW", "power", "measurement", 1),
    
    # Total energy counters
    ("DSMR Energy Delivered Tariff 1", ["dsmr", "reading", "electricity_delivered_1"], "kWh", "energy", "total_increasing", 1),
    ("DSMR Energy Delivered Tariff 2", ["dsmr", "reading", "electricity_delivered_2"], "kWh", "energy", "total_increasing", 1),
    ("DSMR Energy Returned Tariff 1", ["dsmr", "reading", "electricity_returned_1"], "kWh", "energy", "total_increasing", 1),
    ("DSMR Energy Returned Tariff 2", ["dsmr", "reading", "electricity_returned_2"], "kWh", "energy", "total_increasing", 1),
    
    # Current tariff
    ("DSMR Current Tariff", ["dsmr", "reading", "electricity_tariff"], None, None, None, 1),
    
    # Hourly usage
    ("DSMR Hourly Electricity Usage", ["dsmr", "reading", "electricity_hourly_usage"], "kWh", "energy", "measurement", 1),
]

# Phase-specific sensors (L1, L2, L3)
PHASE_SENSORS = [
    # Voltage per phase
    ("DSMR Phase Voltage L1", ["dsmr", "reading", "phase_voltage_l1"], "V", "voltage", "measurement", 1),
    ("DSMR Phase Voltage L2", ["dsmr", "reading", "phase_voltage_l2"], "V", "voltage", "measurement", 1),
    ("DSMR Phase Voltage L3", ["dsmr", "reading", "phase_voltage_l3"], "V", "voltage", "measurement", 1),
    
    # Current per phase (delivered)
    ("DSMR Phase Current Delivered L1", ["dsmr", "reading", "phase_currently_delivered_l1"], "W", "power", "measurement", 1),
    ("DSMR Phase Current Delivered L2", ["dsmr", "reading", "phase_currently_delivered_l2"], "W", "power", "measurement", 1),
    ("DSMR Phase Current Delivered L3", ["dsmr", "reading", "phase_currently_delivered_l3"], "W", "power", "measurement", 1),
    
    # Current per phase (returned)
    ("DSMR Phase Current Returned L1", ["dsmr", "reading", "phase_currently_returned_l1"], "W", "power", "measurement", 1),
    ("DSMR Phase Current Returned L2", ["dsmr", "reading", "phase_currently_returned_l2"], "W", "power", "measurement", 1),
    ("DSMR Phase Current Returned L3", ["dsmr", "reading", "phase_currently_returned_l3"], "W", "power", "measurement", 1),
    
    # Power current per phase
    ("DSMR Phase Power Current L1", ["dsmr", "reading", "phase_power_current_l1"], "A", "current", "measurement", 1),
    ("DSMR Phase Power Current L2", ["dsmr", "reading", "phase_power_current_l2"], "A", "current", "measurement", 1),
    ("DSMR Phase Power Current L3", ["dsmr", "reading", "phase_power_current_l3"], "A", "current", "measurement", 1),
]

# Gas sensors
GAS_SENSORS = [
    ("DSMR Gas Delivered", ["dsmr", "consumption", "gas", "delivered"], "m³", "gas", "total_increasing", 1),
    ("DSMR Gas Hourly Usage", ["dsmr", "reading", "gas_hourly_usage"], "m³", "gas", "measurement", 1),
]

# System/device info sensors
SYSTEM_SENSORS = [
    ("Smart Gateway WiFi RSSI", ["dsmr", "smart_gateways", "wifi_rssi"], "dBm", "signal_strength", "measurement", 1),
    ("Smart Gateway IP Address", ["dsmr", "smart_gateways", "ip_address"], None, None, None, 1),
    ("Smart Gateway MAC Address", ["dsmr", "smart_gateways", "mac_address"], None, None, None, 1),
    ("Smart Gateway Firmware Version", ["dsmr", "smart_gateways", "running_firmware_version"], None, None, None, 1),
    ("Smart Gateway Available Firmware", ["dsmr", "smart_gateways", "available_firmware_version"], None, None, None, 1),
    ("Smart Gateway Update Available", ["dsmr", "smart_gateways", "update_available"], None, None, None, 1),
    ("Smart Gateway Startup Time", ["dsmr", "smart_gateways", "startup_time"], None, "timestamp", None, 1),
    ("DSMR Electricity Equipment ID", ["dsmr", "reading", "electricity_equipment_id"], None, None, None, 1),
    ("DSMR Gas Equipment ID", ["dsmr", "reading", "gas_equipment_id"], None, None, None, 1),
]

# All sensors combined
ALL_SENSORS = ELECTRICITY_SENSORS + PHASE_SENSORS + GAS_SENSORS + SYSTEM_SENSORS

# MQTT topic pattern - will be configured by user
DEFAULT_MQTT_TOPIC = "dsmr/data"