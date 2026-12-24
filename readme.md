# ovos-PHAL-plugin-connectivity-events

<!-- agent-hint
covers: what the plugin does, install, configuration keys, one bus example
source: ovos_phal_plugin_connectivity_events/__init__.py, pyproject.toml
generated: no
verify: python3 docs/check_examples.py
see: docs/index.md
-->

This [OpenVoiceOS](https://github.com/OpenVoiceOS) PHAL plugin checks the network and internet connection of a device.
It reports the result on the messagebus, so that other services can react without their own checks.

PHAL (Platform/Hardware Abstraction Layer) is the OpenVoiceOS service that loads plugins for the platform.

## Install

```bash
uv pip install ovos-PHAL-plugin-connectivity-events
```

Install it in the environment that runs [ovos-PHAL](https://github.com/OpenVoiceOS/ovos-PHAL), then restart ovos-PHAL.
The `extras` install group of ovos-PHAL also includes this plugin.

Version 0.1.3 requires `ovos-plugin-manager` below 3 and `ovos-bus-client` below 2.
A prerelease accepts `ovos-plugin-manager` 3 and `ovos-bus-client` 2, so use this command for those versions:

```bash
uv pip install --prerelease=allow ovos-PHAL-plugin-connectivity-events
```

## Configuration

ovos-PHAL loads the plugin without a configuration entry. Add an entry to `mycroft.conf` to change a value:

```json
{
  "PHAL": {
    "ovos-phal-plugin-connectivity-events": {
      "check_interval": 60,
      "disable_scheduled_checks": false
    }
  }
}
```

| Key | Default | Effect |
|---|---|---|
| `check_interval` | `60` | Seconds from the end of one timed check to the start of the next. A value of `0` gives 60. |
| `disable_scheduled_checks` | `false` | `true` stops the check at start and the timed checks. The plugin still checks on request. |
| `enabled` | `true` | `false` tells ovos-PHAL not to load the plugin. |

Write the plugin name in lowercase, as in the example.
ovos-PHAL reads the entry point name, so `enabled: false` under a name with capital letters does not stop the plugin.

The test addresses are in the `network_tests` section of `mycroft.conf`.
See [How a check works](docs/connectivity-check.md).

## Example

This script asks a running plugin for a check and prints the two results:

```python
from ovos_bus_client import MessageBusClient
from ovos_bus_client.message import Message

bus = MessageBusClient()
bus.run_in_thread()
reply = bus.wait_for_response(Message("ovos.PHAL.internet_check"), timeout=10)
if reply is None:
    print("no answer")
else:
    print(reply.data["internet_connected"], reply.data["network_connected"])
```

The timeout is 10 seconds because the DNS test alone can wait 6 seconds when a network drops the packets.

## Documentation

| Page | What you get there |
|---|---|
| [How a check works](docs/connectivity-check.md) | The tests, the states, the test addresses and the limits |
| [Bus messages](docs/bus-messages.md) | The request, the response and the messages for each change of state |
| [OVOS technical manual: PHAL](https://openvoiceos.github.io/beta-technical-manual/phal/) | The PHAL services, plugin loading and the plugin list |

## Related projects

- [ovos-PHAL](https://github.com/OpenVoiceOS/ovos-PHAL): the service that loads this plugin.
- [ovos-plugin-manager](https://github.com/OpenVoiceOS/ovos-plugin-manager): plugin discovery and the `PHALPlugin` base class.
- [ovos-bus-client](https://github.com/OpenVoiceOS/ovos-bus-client): the messagebus client.

## License

Apache-2.0. See [LICENSE](LICENSE).
