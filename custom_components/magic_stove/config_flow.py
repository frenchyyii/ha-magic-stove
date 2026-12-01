"""Assistant de configuration."""

import re

import voluptuous as vol
from homeassistant import config_entries

from .const import DOMAIN


class MagicStoveFlow(config_entries.ConfigFlow, domain=DOMAIN):
    VERSION = 1

    async def async_step_user(self, user_input=None):
        errors = {}
        if user_input is not None:
            stove_id = user_input["stove_id"].strip().lower()
            if not re.fullmatch(r"[0-9a-f]{12}", stove_id):
                errors["stove_id"] = "invalid_id"
            else:
                await self.async_set_unique_id(stove_id)
                self._abort_if_unique_id_configured()
                return self.async_create_entry(
                    title=user_input["name"], data={**user_input, "stove_id": stove_id}
                )
        return self.async_show_form(
            step_id="user",
            data_schema=vol.Schema({
                vol.Required("name", default="Bestove Bravo"): str,
                vol.Required("stove_id"): str,
                vol.Required("interval", default=60): vol.All(
                    vol.Coerce(int), vol.Range(min=30, max=3600)
                ),
            }),
            errors=errors,
        )
