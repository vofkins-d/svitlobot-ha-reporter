"""Configure the channel and mains-powered entities."""
import voluptuous as vol
from homeassistant import config_entries
from homeassistant.helpers import selector

from .const import DOMAIN, ENTITIES, KEY


# HA localizes the helper before Markdown rendering. Keep HTML out of ICU messages.
KEY_HELP_MARKUP = {
    "help_start": "<details><summary>",
    "steps_start": "</summary><ol><li>",
    "bot_link": '<a href="https://telegram.me/SvitloUkraineBot">@SvitloUkraineBot</a>',
    "next_step": "</li><li>",
    "help_end": "</li></ol></details>",
}


class SvitlobotFlow(config_entries.ConfigFlow, domain=DOMAIN):
    VERSION = 1

    async def async_step_user(self, user_input=None):
        if self._async_current_entries():
            return self.async_abort(reason="single_instance_allowed")
        return await self._form("user", user_input, {})

    async def async_step_reconfigure(self, user_input=None):
        entry = self._get_reconfigure_entry()
        return await self._form("reconfigure", user_input, entry.data)

    async def _form(self, step, values, defaults):
        errors = {}
        if values is not None:
            key = values.get(KEY, "").strip() or defaults.get(KEY)
            if not key:
                errors[KEY] = "required_key"
            if not values.get(ENTITIES):
                errors[ENTITIES] = "required_entities"
            elif len(values[ENTITIES]) > 5:
                errors[ENTITIES] = "too_many_entities"
            if not errors:
                data = {KEY: key, ENTITIES: values[ENTITIES]}
                if step == "reconfigure":
                    return self.async_update_reload_and_abort(self._get_reconfigure_entry(), data_updates=data)
                return self.async_create_entry(title="SvitloBot", data=data)
        current = {**defaults, **(values or {})}
        key_field = vol.Required(KEY)
        if step == "reconfigure":
            key_field = vol.Optional(KEY, description={"suggested_value": current[KEY]})
        fields = {
            key_field:
                selector.TextSelector(selector.TextSelectorConfig(type=selector.TextSelectorType.PASSWORD)),
            vol.Required(ENTITIES, default=current.get(ENTITIES, [])):
                selector.EntitySelector(selector.EntitySelectorConfig(multiple=True)),
        }
        return self.async_show_form(
            step_id=step,
            data_schema=vol.Schema(fields),
            errors=errors,
            description_placeholders=KEY_HELP_MARKUP.copy(),
        )
