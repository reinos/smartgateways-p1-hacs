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
            # Check if MQTT is available
            if not await mqtt.async_wait_for_mqtt_client(self.hass):
                errors["base"] = "mqtt_not_available"
            else:
                # Use default topic structure - no user input needed
                return self.async_create_entry(
                    title="Smart Gateways P1 DSMR", 
                    data={"mqtt_topic": DEFAULT_MQTT_TOPIC}
                )

        # No form needed - just a confirmation step
        return self.async_show_form(step_id="user", data_schema=vol.Schema({}), errors=errors)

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
            # Check if MQTT is available
            if not await mqtt.async_wait_for_mqtt_client(self.hass):
                errors["base"] = "mqtt_not_available"
            else:
                # Keep the default topic structure
                self.hass.config_entries.async_update_entry(
                    self.config_entry, data={"mqtt_topic": DEFAULT_MQTT_TOPIC}
                )
                return self.async_create_entry(title="", data={})

        # No form needed - just a confirmation step
        return self.async_show_form(step_id="init", data_schema=vol.Schema({}), errors=errors)
