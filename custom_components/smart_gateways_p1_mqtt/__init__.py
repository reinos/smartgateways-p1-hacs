import json
import logging
from datetime import datetime

from homeassistant.core import HomeAssistant, callback
from homeassistant.config_entries import ConfigEntry
from homeassistant.exceptions import ConfigEntryNotReady
from homeassistant.components import mqtt
from homeassistant.helpers.dispatcher import async_dispatcher_send
from homeassistant.helpers.entity import EntityCategory

from .const import DOMAIN, DEFAULT_MQTT_TOPIC, discover_sensors_from_data, get_all_sensor_topics, SENSOR_CONFIG, generate_sensor_name

_LOGGER = logging.getLogger(__name__)

def generate_sensor_from_topic(topic):
    """Generate sensor information from MQTT topic."""
    # Split topic into parts: dsmr/reading/electricity_equipment_id
    topic_parts = topic.split('/')
    if len(topic_parts) < 3:
        return None
    
    key = topic_parts[-1]  # Last part is the sensor key
    path_parts = topic_parts[:-1]  # All parts except the last one
    
    # Generate sensor name
    sensor_name = generate_sensor_name(path_parts, key)
    
    # Determine entity category based on path
    entity_category = None
    if len(topic_parts) >= 2 and topic_parts[1] == "smart_gateways":
        entity_category = EntityCategory.DIAGNOSTIC
    
    # Get config for this key
    config = SENSOR_CONFIG.get(key, {
        "unit": None, 
        "device_class": None, 
        "state_class": None,
        "topic": topic,
        "entity_category": entity_category
    })
    
    # Use entity_category from config if available, otherwise use determined one
    final_entity_category = config.get("entity_category", entity_category)
    
    # Convert topic back to path for data access
    path = topic_parts
    
    return (
        sensor_name,
        path,
        config["unit"],
        config["device_class"],
        config["state_class"],
        1,  # multiplier
        topic,
        final_entity_category
    )

async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    """Set up Smart Gateways P1 DSMR from a config entry."""
    
    # Check if MQTT is available
    if not await mqtt.async_wait_for_mqtt_client(hass):
        _LOGGER.error("MQTT integration is not available")
        raise ConfigEntryNotReady("MQTT integration not available")

    mqtt_topic = entry.data.get("mqtt_topic", DEFAULT_MQTT_TOPIC)
    
    # Store the latest data for each sensor topic
    hass.data.setdefault(DOMAIN, {})[entry.entry_id] = {
        "sensor_data": {},  # Will store data per sensor topic
        "mqtt_topic": mqtt_topic,
        "last_update": None,
        "sensors_created": False,
        "add_entities": None,
        "subscriptions": [],  # Store subscription handles for cleanup
        "setup_complete": False,  # Track if setup is complete
    }

    @callback
    def mqtt_message_received(msg):
        """Handle new MQTT messages from individual sensor topics."""
        try:
            # Parse the data - could be single value or JSON
            try:
                # Handle payload properly - it could be bytes or string
                if isinstance(msg.payload, bytes):
                    payload_str = msg.payload.decode('utf-8')
                else:
                    payload_str = str(msg.payload)
                
                # Try to parse as JSON first
                data = json.loads(payload_str)
            except json.JSONDecodeError:
                # If it's not JSON, treat as raw value
                if isinstance(msg.payload, bytes):
                    data = msg.payload.decode('utf-8')
                else:
                    data = str(msg.payload)
            
            # Store data for this specific topic
            hass.data[DOMAIN][entry.entry_id]["sensor_data"][msg.topic] = data
            hass.data[DOMAIN][entry.entry_id]["last_update"] = datetime.now()
            
            # If sensors haven't been created yet, check if we should create them now
            if not hass.data[DOMAIN][entry.entry_id]["sensors_created"]:
                add_entities_func = hass.data[DOMAIN][entry.entry_id].get("add_entities")
                if add_entities_func:
                    # Create sensors using the expected topics from config
                    _LOGGER.debug("Creating sensors from predefined sensor topics")
                    
                    # Import here to avoid circular import
                    from .sensor import DSMRSensor
                    
                    # Get all sensor topics and create sensors
                    sensor_topics = get_all_sensor_topics()
                    _LOGGER.debug("Creating sensors for %d topics", len(sensor_topics))
                    
                    entities = []
                    for topic in sensor_topics:
                        # Generate sensor info from topic
                        sensor_info = generate_sensor_from_topic(topic)
                        if sensor_info:
                            name, path, unit, device_class, state_class, multiplier, mqtt_topic, entity_category = sensor_info
                            # Create unique_id with shorter prefix
                            clean_name = name.lower().replace(' ', '_').replace('-', '_')
                            unique_id = f"sgw_{clean_name}"
                            _LOGGER.info("Creating sensor: name=%s, unique_id=%s", name, unique_id)
                            _LOGGER.info("test")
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
                                    entity_category,
                                )
                            )
                    
                    # Add the entities
                    add_entities_func(entities, True)
                    hass.data[DOMAIN][entry.entry_id]["sensors_created"] = True
                    _LOGGER.debug("Added %d DSMR sensors", len(entities))
            
            # Signal the specific sensor to update
            async_dispatcher_send(hass, f"{DOMAIN}_{entry.entry_id}_{msg.topic}", data)
            
            _LOGGER.debug("Received DSMR data from MQTT topic: %s", msg.topic)
                
        except Exception as err:
            _LOGGER.error("Error processing MQTT message from %s: %s", msg.topic, err)

    # Subscribe to all sensor MQTT topics only if entry is enabled
    if not entry.disabled_by:
        sensor_topics = get_all_sensor_topics()
        _LOGGER.debug("Subscribing to %d MQTT sensor topics", len(sensor_topics))
        subscriptions = []
        for topic in sensor_topics:
            _LOGGER.debug("Subscribing to MQTT topic: %s", topic)
            unsubscribe = await mqtt.async_subscribe(hass, topic, mqtt_message_received, 0)
            subscriptions.append(unsubscribe)
        
        # Store subscription handles for cleanup
        hass.data[DOMAIN][entry.entry_id]["subscriptions"] = subscriptions
    else:
        _LOGGER.debug("Entry is disabled, skipping MQTT subscriptions")
        hass.data[DOMAIN][entry.entry_id]["subscriptions"] = []

    # Set up sensor platform
    _LOGGER.debug("Setting up sensor platform")
    await hass.config_entries.async_forward_entry_setups(entry, ["sensor"])
    
    # Mark setup as complete
    hass.data[DOMAIN][entry.entry_id]["setup_complete"] = True
    
    # Listen for entry updates (disable/enable)
    entry.async_on_unload(entry.add_update_listener(async_reload_entry))
    
    _LOGGER.debug("Smart Gateways P1 DSMR setup completed successfully")
    return True

async def async_reload_entry(hass: HomeAssistant, entry: ConfigEntry) -> None:
    """Reload config entry."""
    await async_unload_entry(hass, entry)
    await async_setup_entry(hass, entry)

async def async_unload_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    """Unload a config entry."""
    _LOGGER.debug("Unloading Smart Gateways P1 DSMR entry: %s", entry.entry_id)
    
    # Unsubscribe from MQTT topics using stored handles
    if entry.entry_id in hass.data.get(DOMAIN, {}):
        subscriptions = hass.data[DOMAIN][entry.entry_id].get("subscriptions", [])
        for unsubscribe in subscriptions:
            try:
                unsubscribe()
            except Exception as err:
                _LOGGER.warning("Error unsubscribing from MQTT topic: %s", err)
        _LOGGER.debug("Unsubscribed from %d MQTT topics", len(subscriptions))
    
    # Unload platforms
    unload_ok = await hass.config_entries.async_unload_platforms(entry, ["sensor"])
    
    if unload_ok:
        hass.data[DOMAIN].pop(entry.entry_id, None)
        _LOGGER.debug("Successfully unloaded entry: %s", entry.entry_id)
    else:
        _LOGGER.error("Failed to unload platforms for entry: %s", entry.entry_id)
    
    return unload_ok
