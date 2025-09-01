import logging
from datetime import datetime

from homeassistant.components.sensor import SensorEntity
from homeassistant.helpers.entity import DeviceInfo
from homeassistant.helpers.dispatcher import async_dispatcher_connect
from homeassistant.core import callback
from homeassistant.util import dt as dt_util

from .const import DOMAIN, ALL_SENSORS

_LOGGER = logging.getLogger(__name__)

async def async_setup_entry(hass, entry, async_add_entities):
    """Set up Smart Gateways P1 DSMR sensors."""
    _LOGGER.debug("Setting up Smart Gateways P1 DSMR sensors")
    
    mqtt_topic = hass.data[DOMAIN][entry.entry_id]["mqtt_topic"]
    
    entities = []
    
    # Create all DSMR sensors
    for name, path, unit, device_class, state_class, multiplier in ALL_SENSORS:
        unique_id = f"{DOMAIN}_{name.lower().replace(' ', '_').replace('-', '_')}"
        entities.append(
            DSMRSensor(
                entry.entry_id,
                name,
                path,
                unit,
                device_class,
                state_class,
                unique_id,
                multiplier,
                mqtt_topic,
            )
        )
    
    _LOGGER.debug("Adding %d DSMR sensors", len(entities))
    async_add_entities(entities, True)


class DSMRSensor(SensorEntity):
    """Representation of a DSMR sensor."""

    def __init__(
        self,
        entry_id,
        name,
        path,
        unit,
        device_class,
        state_class,
        unique_id,
        multiplier,
        mqtt_topic,
    ):
        """Initialize the sensor."""
        self._entry_id = entry_id
        self._name = name
        self._path = path
        self._unit = unit
        self._device_class = device_class
        self._state_class = state_class
        self._unique_id = unique_id
        self._multiplier = multiplier
        self._mqtt_topic = mqtt_topic
        self._state = None
        self._last_valid_state = None
        self._available = False

    @property
    def name(self):
        """Return the name of the sensor."""
        return self._name

    @property
    def unique_id(self):
        """Return a unique ID."""
        return self._unique_id

    @property
    def state(self):
        """Return the state of the sensor."""
        return self._state

    @property
    def unit_of_measurement(self):
        """Return the unit of measurement."""
        return self._unit

    @property
    def device_class(self):
        """Return the device class."""
        return self._device_class

    @property
    def state_class(self):
        """Return the state class."""
        return self._state_class

    @property
    def available(self):
        """Return True if entity is available."""
        return self._available

    @property
    def device_info(self):
        """Return device information."""
        return DeviceInfo(
            identifiers={(DOMAIN, self._entry_id)},
            name="Smart Gateways P1 DSMR",
            manufacturer="Smart Gateways",
            model="P1 DSMR Reader",
            sw_version="1.0.0",
        )

    @property
    def extra_state_attributes(self):
        """Return extra state attributes."""
        attrs = {
            "mqtt_topic": self._mqtt_topic,
            "data_path": ".".join(map(str, self._path)) if isinstance(self._path, list) else self._path,
        }
        
        if self._last_valid_state is not None and self._state != self._last_valid_state:
            attrs["last_valid_state"] = self._last_valid_state
            
        return attrs

    async def async_added_to_hass(self):
        """When entity is added to hass."""
        # Register for data updates
        self.async_on_remove(
            async_dispatcher_connect(
                self.hass,
                f"{DOMAIN}_{self._entry_id}_data_received",
                self._handle_data_update,
            )
        )
        
        # Load initial data if available
        if self._entry_id in self.hass.data[DOMAIN]:
            data = self.hass.data[DOMAIN][self._entry_id]["data"]
            if data:
                self._handle_data_update(data)

    @callback
    def _handle_data_update(self, data):
        """Handle data updates from MQTT."""
        try:
            # Extract value from nested data structure
            value = self._get_nested_value(data, self._path)
            
            if value is not None:
                # Apply multiplier if specified
                if self._multiplier != 1 and isinstance(value, (int, float)):
                    value = value * self._multiplier
                
                # Handle timestamp formatting for timestamp device classes
                if self._device_class == "timestamp" and isinstance(value, str):
                    try:
                        # Try to parse ISO format timestamp
                        dt = datetime.fromisoformat(value.replace('Z', '+00:00'))
                        value = dt_util.as_utc(dt).isoformat()
                    except (ValueError, TypeError):
                        _LOGGER.debug("Could not parse timestamp: %s", value)
                
                # For total_increasing sensors, ensure value never decreases
                if (self._state_class == "total_increasing" and 
                    self._last_valid_state is not None and 
                    isinstance(value, (int, float)) and 
                    isinstance(self._last_valid_state, (int, float)) and 
                    value < self._last_valid_state):
                    _LOGGER.debug(
                        "Ignoring decreasing value for %s: %s < %s", 
                        self._name, value, self._last_valid_state
                    )
                    value = self._last_valid_state
                
                self._state = value
                if isinstance(value, (int, float)):
                    self._last_valid_state = value
                self._available = True
            else:
                self._available = False
                _LOGGER.debug("No value found for %s at path %s", self._name, self._path)
            
            self.async_write_ha_state()
            
        except Exception as err:
            _LOGGER.error("Error updating sensor %s: %s", self._name, err)
            self._available = False
            self.async_write_ha_state()

    def _get_nested_value(self, data, path):
        """Get value from nested dictionary using path list."""
        if not isinstance(path, list):
            path = [path]
        
        current = data
        for key in path:
            if isinstance(current, dict) and key in current:
                current = current[key]
            else:
                return None
        
        return current
