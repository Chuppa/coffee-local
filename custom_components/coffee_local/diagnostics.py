"""Non-identifying status bytes help verify model-specific alarm mappings."""
FIELD_KEYS = (
    'status_code', 'status_name', 'action_code', 'action_name', 'accessory_code',
    'accessory_name', 'progress_percent', 'is_busy', 'is_idle',
    'is_watertank_empty', 'is_watertank_open', 'is_waste_container_full',
    'is_waste_container_missing',
)
MONITOR_KEYS = ('direction', 'request_id', 'answer_required', 'accessory',
                'switches', 'alarms', 'status', 'action', 'progress')
CONNECTION_KEYS = ('ready', 'registered', 'keys_ready', 'monitor_age_seconds', 'last_error')
COUNTER_KEYS = (
    'callback_disconnects', 'registration_failures', 'invalid_monitors',
    'last_registration_seconds', 'slow_registrations',
    'status_fresh_at_registration_failure', 'monitor_age_at_registration_failure',
)


def connection_attributes(connection):
    """Share only documented status fields with diagnostics and state history."""
    result = {key: connection[key] for key in CONNECTION_KEYS
              if key in connection and isinstance(connection[key], (str, int, float, type(None)))}
    counters = connection.get('diagnostics')
    if isinstance(counters, dict):
        result['diagnostics'] = {key: counters[key] for key in COUNTER_KEYS
                                 if key in counters and isinstance(counters[key], (int, float, type(None)))}
    return result


def command_attributes(receipt):
    if not isinstance(receipt, dict):
        return None
    return {key: receipt[key] for key in ('id', 'command', 'state')
            if isinstance(receipt.get(key), str)}


async def async_get_config_entry_diagnostics(hass, entry):
    c = entry.runtime_data
    fields = c.data.get('fields', {})
    monitor = c.data.get('monitor', {})
    return {
        'power_request': {key: (c.data.get('power_control', {}).get('request') or {}).get(key) for key in ('on', 'state', 'attempts')},
        'bridge_version': c.data.get('bridge_version'),
        'model': c.data['device'].get('model'),
        'connection': connection_attributes(c.data['connection']),
        'last_update_success': c.last_update_success,
        'fields': {key: fields[key] for key in FIELD_KEYS if key in fields},
        'monitor': {key: monitor[key] for key in MONITOR_KEYS if key in monitor},
        'alarm_readings_trusted': fields.get('status_code') not in (None, 0),
    }
