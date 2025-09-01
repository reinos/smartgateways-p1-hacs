import json
import logging
from datetime import datetime

from homeassistant.core import HomeAssistant, callback
from homeassistant.config_entries import ConfigEntry
from homeassistant.exceptions import ConfigEntryNotReady
from homeassistant.components import mqtt
from homeassistant.helpers.dispatcher import async_dispatcher_send

from .const import DOMAIN, DEFAULT_MQTT_TOPIC

_LOGGER = logging.getLogger(__name__)

async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    """Set up Smart Gateways P1 DSMR from a config entry."""
    
    # Check if MQTT is available
    if not await mqtt.async_wait_for_mqtt_client(hass):
        _LOGGER.error("MQTT integration is not available")
        raise ConfigEntryNotReady("MQTT integration not available")

    mqtt_topic = entry.data.get("mqtt_topic", DEFAULT_MQTT_TOPIC)
    
    # Store the latest data
    hass.data.setdefault(DOMAIN, {})[entry.entry_id] = {
        "data": {},
        "mqtt_topic": mqtt_topic,
        "last_update": None,
    }

    @callback
    def mqtt_message_received(msg):
        """Handle new MQTT messages."""
        try:
            # Parse JSON data
            data = json.loads(msg.payload)
            
            # Add timestamp when data was received
            data["_last_update"] = datetime.now().isoformat()
            
            # Store the data
            hass.data[DOMAIN][entry.entry_id]["data"] = data
            hass.data[DOMAIN][entry.entry_id]["last_update"] = datetime.now()
            
            # Signal sensors to update
            async_dispatcher_send(hass, f"{DOMAIN}_{entry.entry_id}_data_received", data)
            
            _LOGGER.debug("Received DSMR data from MQTT topic: %s", mqtt_topic)
            
        except json.JSONDecodeError as err:
            _LOGGER.error("Failed to parse MQTT message as JSON: %s", err)
        except Exception as err:
            _LOGGER.error("Error processing MQTT message: %s", err)

    # Subscribe to MQTT topic
    _LOGGER.debug("Subscribing to MQTT topic: %s", mqtt_topic)
    await mqtt.async_subscribe(hass, mqtt_topic, mqtt_message_received, 0)

    # Set up sensor platform
    _LOGGER.debug("Setting up sensor platform")
    await hass.config_entries.async_forward_entry_setups(entry, ["sensor"])
    
    _LOGGER.debug("Smart Gateways P1 DSMR setup completed successfully")
    return True

async def async_unload_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    """Unload a config entry."""
    
    # Unsubscribe from MQTT
    mqtt_topic = entry.data.get("mqtt_topic", DEFAULT_MQTT_TOPIC)
    await mqtt.async_unsubscribe(hass, mqtt_topic)
    
    # Unload platforms
    unload_ok = await hass.config_entries.async_unload_platforms(entry, ["sensor"])
    
    if unload_ok:
        hass.data[DOMAIN].pop(entry.entry_id)
    
    return unload_ok
