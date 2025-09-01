# Smart Gateways P1 DSMR Home Assistant Integration

This Home Assistant integration connects your Smart Gateways P1 DSMR device to Home Assistant via MQTT, allowing you to monitor your energy usage and solar panel data directly in your smart home dashboard.

## About Smart Gateways P1 DSMR

The Smart Gateways P1 device reads data from your smart meter (P1 port) and publishes comprehensive DSMR (Dutch Smart Meter Requirements) data via MQTT. This includes real-time electricity usage, solar energy production, gas consumption, and detailed per-phase information.

## Features

This integration provides sensors for:

### Electricity Monitoring
- **Real-time power**: Current power delivered and returned (kW)
- **Energy totals**: Total energy delivered and returned for both tariffs (kWh)
- **Tariff information**: Current active electricity tariff
- **Hourly usage**: Electricity consumption per hour

### Phase-specific Data (3-phase connections)
- **Voltage per phase**: L1, L2, L3 voltage readings (V)
- **Power per phase**: Current power delivered/returned per phase (W)
- **Current per phase**: Electrical current per phase (A)

### Gas Monitoring
- **Gas consumption**: Total gas delivered and hourly usage (m³)

### System Information
- **Device status**: WiFi strength, IP address, MAC address
- **Firmware information**: Current and available firmware versions
- **Update status**: Notification when firmware updates are available
- **Device timestamps**: Startup time and data freshness

## Requirements

- Smart Gateways P1 DSMR device
- MQTT broker (like Mosquitto) configured in Home Assistant
- Home Assistant with MQTT integration enabled

## Installation

### Via HACS (Recommended)
1. Open HACS in Home Assistant
2. Go to "Integrations" 
3. Click the three dots in the top right corner
4. Select "Custom repositories"
5. Add this repository URL: `https://github.com/reinos/smartgateways-p1-hacs`
6. Select "Integration" as category
7. Click "Add"
8. Find "Smart Gateways P1 DSMR" in the integration list and install it

### Manual Installation
1. Copy the `custom_components/solar_daytopper` folder to your Home Assistant `custom_components` directory
2. Restart Home Assistant
3. Go to Settings → Devices & Services → Add Integration
4. Search for "Smart Gateways P1 DSMR" and add it

## Configuration

1. **Configure MQTT**: Ensure MQTT integration is set up in Home Assistant
2. **Configure your Smart Gateways P1 device** to publish to your MQTT broker
3. **Add the integration**:
   - Go to Settings → Devices & Services → Add Integration
   - Search for "Smart Gateways P1 DSMR"
   - Enter the MQTT topic where your device publishes data (default: `dsmr/data`)

## Sensors Created

The integration automatically creates the following sensors:

### Electricity Sensors
- `DSMR Current Power Delivered` - Current power consumption (kW)
- `DSMR Current Power Returned` - Current power returned to grid (kW)
- `DSMR Energy Delivered Tariff 1` - Total energy consumed during tariff 1 (kWh)
- `DSMR Energy Delivered Tariff 2` - Total energy consumed during tariff 2 (kWh)
- `DSMR Energy Returned Tariff 1` - Total energy returned during tariff 1 (kWh)
- `DSMR Energy Returned Tariff 2` - Total energy returned during tariff 2 (kWh)
- `DSMR Current Tariff` - Currently active electricity tariff
- `DSMR Hourly Electricity Usage` - Electricity consumption this hour (kWh)

### Phase-specific Sensors (L1, L2, L3)
- `DSMR Phase Voltage L1/L2/L3` - Voltage per phase (V)
- `DSMR Phase Current Delivered L1/L2/L3` - Power delivered per phase (W)
- `DSMR Phase Current Returned L1/L2/L3` - Power returned per phase (W)
- `DSMR Phase Power Current L1/L2/L3` - Electrical current per phase (A)

### Gas Sensors
- `DSMR Gas Delivered` - Total gas consumption (m³)
- `DSMR Gas Hourly Usage` - Gas consumption this hour (m³)

### System Sensors
- `Smart Gateway WiFi RSSI` - WiFi signal strength (dBm)
- `Smart Gateway IP Address` - Device IP address
- `Smart Gateway MAC Address` - Device MAC address
- `Smart Gateway Firmware Version` - Current firmware version
- `Smart Gateway Available Firmware` - Available firmware version
- `Smart Gateway Update Available` - Whether firmware update is available
- `Smart Gateway Startup Time` - Device boot timestamp
- `DSMR Electricity Equipment ID` - Smart meter electricity equipment ID
- `DSMR Gas Equipment ID` - Smart meter gas equipment ID

## MQTT Data Format

The device should publish JSON data to the configured MQTT topic in the following format:

```json
{
  "dsmr": {
    "reading": {
      "electricity_currently_delivered": 0.010,
      "electricity_currently_returned": 0.000,
      "electricity_delivered_1": 3669.018,
      "electricity_delivered_2": 4500.688,
      // ... more DSMR fields
    },
    "consumption": {
      "gas": {
        "delivered": 778.016
      }
    },
    "smart_gateways": {
      "wifi_rssi": -47,
      "ip_address": "192.168.30.86",
      // ... more device info
    }
  }
}
```

## Support

For issues related to this Home Assistant integration, please use the [GitHub Issues](https://github.com/reinos/smartgateways-p1-hacs/issues).

For questions about the Smart Gateways P1 device itself, visit the manufacturer's website.