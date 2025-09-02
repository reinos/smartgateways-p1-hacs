import logging
from datetime import datetime

from homeassistant.components.sensor import SensorEntity
from homeassistant.helpers.entity import DeviceInfo, EntityCategory
from homeassistant.helpers.dispatcher import async_dispatcher_connect
from homeassistant.core import callback
from homeassistant.util import dt as dt_util

from .const import DOMAIN, get_all_sensor_topics

_LOGGER = logging.getLogger(__name__)

async def async_setup_entry(hass, entry, async_add_entities):
    """Set up Smart Gateways P1 DSMR sensors."""
    _LOGGER.debug("Setting up Smart Gateways P1 DSMR sensors")
    
    mqtt_topic = hass.data[DOMAIN][entry.entry_id]["mqtt_topic"]
    
    # Always store the add_entities function for later use when MQTT messages arrive
    hass.data[DOMAIN][entry.entry_id]["add_entities"] = async_add_entities
    _LOGGER.debug("Sensors will be created when first MQTT messages arrive")


class DSMRSensor(SensorEntity):
    """Representation of a DSMR sensor."""
    
    _attr_should_poll = False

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
        entity_category=None,
    ):
        """Initialize the sensor."""
        # Set sensor attributes using _attr_ pattern like solar_daytopper
        self._attr_name = name
        self._attr_unique_id = unique_id
        self._attr_native_unit_of_measurement = unit
        self._attr_device_class = device_class
        self._attr_state_class = state_class
        
        # Keep these for internal use
        self._entry_id = entry_id
        self._path = path
        self._unique_id = unique_id
        self._multiplier = multiplier
        self._mqtt_topic = mqtt_topic
        self._entity_category = entity_category
        self._state = None
        self._last_valid_state = None
        self._available = False
        
        # Debug logging to see what's happening
        _LOGGER.info("Sensor init: name=%s, unique_id=%s", name, unique_id)

    @property
    def device_info(self):
        """Return the device information."""
        return {
            "identifiers": {(DOMAIN, self._entry_id)},
            "name": "Smart Gateways P1 MQTT",
            "manufacturer": "Smart Gateways",
            "model": "P1 MQTT Reader",
            "sw_version": "1.0.0",
        }

    @property
    def state(self):
        """Return the state of the sensor."""
        return self._state

    @property
    def available(self):
        """Return True if entity is available."""
        return self._available

    @property
    def entity_category(self):
        """Return the entity category."""
        return self._entity_category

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
        # FORCE the entity_id to include the prefix - this is the nuclear option
        if self.registry_entry is None:
            # The unique_id is sgw_sensor_name, we want entity_id as sensor.sgw_sensor_name
            self.entity_id = f"sensor.{self._attr_unique_id}"
            _LOGGER.info("Forced entity_id to: %s", self.entity_id)
        
        # Register for data updates from this specific topic
        self.async_on_remove(
            async_dispatcher_connect(
                self.hass,
                f"{DOMAIN}_{self._entry_id}_{self._mqtt_topic}",
                self._handle_data_update,
            )
        )
        
        # Load initial data if available for this topic
        if self._entry_id in self.hass.data[DOMAIN]:
            sensor_data = self.hass.data[DOMAIN][self._entry_id].get("sensor_data", {})
            if self._mqtt_topic in sensor_data:
                self._handle_data_update(sensor_data[self._mqtt_topic])

    @callback
    def _handle_data_update(self, data):
        """Handle data updates from MQTT for this specific sensor."""
        try:
            # For individual sensor topics, the data IS the value
            value = data
            
            if value is not None:
                # Apply multiplier if specified
                if self._multiplier != 1 and isinstance(value, (int, float)):
                    value = value * self._multiplier
                
                # Handle timestamp formatting for timestamp device classes
                if self._attr_device_class == "timestamp" and isinstance(value, str):
                    try:
                        # Try to parse ISO format timestamp
                        dt = datetime.fromisoformat(value.replace('Z', '+00:00'))
                        value = dt_util.as_utc(dt).isoformat()
                    except (ValueError, TypeError):
                        _LOGGER.debug("Could not parse timestamp: %s", value)
                
                # For total_increasing sensors, ensure value never decreases
                if (self._attr_state_class == "total_increasing" and 
                    self._last_valid_state is not None and 
                    isinstance(value, (int, float)) and 
                    isinstance(self._last_valid_state, (int, float)) and 
                    value < self._last_valid_state):
                    _LOGGER.debug(
                        "Ignoring decreasing value for %s: %s < %s", 
                        self._attr_name, value, self._last_valid_state
                    )
                    value = self._last_valid_state
                
                self._state = value
                if isinstance(value, (int, float)):
                    self._last_valid_state = value
                self._available = True
            else:
                self._available = False
                _LOGGER.debug("No value found for %s", self._attr_name)
            
            self.async_write_ha_state()
            
        except Exception as err:
            _LOGGER.error("Error updating sensor %s: %s", self._attr_name, err)
            self._available = False
            self.async_write_ha_state()
