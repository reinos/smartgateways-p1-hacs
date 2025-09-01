from homeassistant import config_entries
from homeassistant.core import callback
from homeassistant.components import mqtt
import voluptuous as vol
import logging

from .const import DOMAIN, DEFAULT_MQTT_TOPIC

_LOGGER = logging.getLogger(__name__)

class SmartGatewaysP1ConfigFlow(config_entries.ConfigFlow, domain=DOMAIN):
    VERSION = 1

    async def async_step_user(self, user_input=None):
        """Handle a flow initialized by the user."""
        _LOGGER.debug("Smart Gateways P1 config flow started")
        
        # Check if there's already a config entry
        if self._async_current_entries():
            return self.async_abort(reason="already_configured")
        
        errors = {}

        if user_input is not None:
            mqtt_topic = user_input["mqtt_topic"].strip()
            
            # Basic validation
            if not mqtt_topic:
                errors["mqtt_topic"] = "empty_topic"
            elif "/" not in mqtt_topic:
                errors["mqtt_topic"] = "invalid_topic"
            else:
                # Check if MQTT is available
                if not await mqtt.async_wait_for_mqtt_client(self.hass):
                    errors["base"] = "mqtt_not_available"
                else:
                    return self.async_create_entry(
                        title="Smart Gateways P1 DSMR", 
                        data={"mqtt_topic": mqtt_topic}
                    )

        schema = vol.Schema({
            vol.Required("mqtt_topic", default=DEFAULT_MQTT_TOPIC): str,
        })

        return self.async_show_form(step_id="user", data_schema=schema, errors=errors)

    @staticmethod
    @callback
    def async_get_options_flow(config_entry):
        return SmartGatewaysP1OptionsFlow()


class SmartGatewaysP1OptionsFlow(config_entries.OptionsFlow):
    """Handle options flow for Smart Gateways P1."""

    async def async_step_init(self, user_input=None):
        """Handle options flow."""
        errors = {}
        
        if user_input is not None:
            mqtt_topic = user_input["mqtt_topic"].strip()

            # Basic validation
            if not mqtt_topic:
                errors["mqtt_topic"] = "empty_topic"
            elif "/" not in mqtt_topic:
                errors["mqtt_topic"] = "invalid_topic"
            else:
                # Check if MQTT is available
                if not await mqtt.async_wait_for_mqtt_client(self.hass):
                    errors["base"] = "mqtt_not_available"
                else:
                    # Update the config entry
                    self.hass.config_entries.async_update_entry(
                        self.config_entry, data={"mqtt_topic": mqtt_topic}
                    )
                    return self.async_create_entry(title="", data={})

        # Get current values
        current_topic = self.config_entry.data.get("mqtt_topic", DEFAULT_MQTT_TOPIC)

        schema = vol.Schema({
            vol.Required("mqtt_topic", default=current_topic): str,
        })

        return self.async_show_form(step_id="init", data_schema=schema, errors=errors)
                if not connection_test:
                    errors["host"] = "cannot_connect"
                else:
                    # Update the config entry data instead of options
                    new_data = dict(self.config_entry.data)
                    new_data["host"] = host
                    
                    self.hass.config_entries.async_update_entry(
                        self.config_entry, data=new_data
                    )
                    
                    # Reload the integration to apply new settings
                    await self.hass.config_entries.async_reload(self.config_entry.entry_id)
                    
                    return self.async_create_entry(title="", data={})

        schema = vol.Schema({
            vol.Required("host", default=self.config_entry.data.get("host", DEFAULT_HOST)): str,
        })

        return self.async_show_form(step_id="init", data_schema=schema, errors=errors)

    def _is_valid_url(self, url):
        """Validate if the URL is valid."""
        try:
            result = urlparse(url)
            return all([result.scheme, result.netloc])
        except Exception:
            return False

    async def _test_connection(self, host):
        """Test the connection with the host."""
        _LOGGER.debug("Testing connection to: %s", host)

        # For .local hosts, try IP address resolution first
        test_url = host
        if ".local" in host:
            resolved_url = await resolve_mdns_url(host)
            if resolved_url:
                test_url = resolved_url
                _LOGGER.debug("Resolved %s to %s", host, test_url)
            else:
                _LOGGER.debug("Could not resolve mDNS for %s, trying original URL", host)
        
        try:
            async with aiohttp.ClientSession() as session:
                async with async_timeout.timeout(10):  # Increase timeout for mDNS
                    async with session.get(test_url) as response:
                        _LOGGER.debug("Connection test result: status %s", response.status)
                        return response.status < 400
        except Exception as err:
            _LOGGER.debug("Connection test failed: %s", err)
            return False
