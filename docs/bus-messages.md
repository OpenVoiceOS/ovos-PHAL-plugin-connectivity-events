# Bus messages

<!-- agent-hint
covers: bus messages that the plugin receives and sends, and the messages for each change of state
source: ovos_phal_plugin_connectivity_events/__init__.py
generated: no
verify: python3 docs/check_examples.py
see: connectivity-check.md
-->

This page lists the messages that a skill or a service can send to the plugin, or can receive from it.

## All messages

| Message | Direction | Data | When |
|---|---|---|---|
| `ovos.PHAL.internet_check` | received | none | A client asks for a check. |
| `ovos.PHAL.internet_check.response` | sent | `internet_connected`, `network_connected` | After each check, timed or requested. |
| `mycroft.network.connected` | sent | none | The network connects. |
| `mycroft.internet.connected` | sent | none | The internet connects. |
| `mycroft.network.disconnected` | sent | none | The network disconnects. |
| `mycroft.internet.disconnected` | sent | none | The internet disconnects. |
| `enclosure.notify.no_internet` | sent | none | See the table of changes. |
| `mycroft.internet.state` | sent | `state` | Each change of state. |
| `mycroft.network.state` | sent | `state` | Each change of state. |

`internet_connected` and `network_connected` are booleans.
`state` is the string `connected` or `disconnected`.

The plugin also has the standard handlers of every PHAL plugin, and they do nothing here.

## Changes of state

The plugin sends the messages of this table only when a check gives a state that differs from the previous state.
The plugin starts in the `UNKNOWN` state, so the first check always sends messages.
The [states table](connectivity-check.md#states) gives the meaning of each state.

| From | To | Event messages | `mycroft.internet.state` | `mycroft.network.state` |
|---|---|---|---|---|
| `UNKNOWN` | `NONE` | `enclosure.notify.no_internet` | disconnected | disconnected |
| `UNKNOWN` | `LIMITED` | `mycroft.network.connected` | disconnected | connected |
| `UNKNOWN` | `FULL` | `mycroft.network.connected`, `mycroft.internet.connected` | connected | connected |
| `NONE` | `LIMITED` | `mycroft.network.connected` | disconnected | connected |
| `NONE` | `FULL` | `mycroft.network.connected`, `mycroft.internet.connected` | connected | connected |
| `LIMITED` | `NONE` | `mycroft.network.disconnected`, `enclosure.notify.no_internet` | disconnected | disconnected |
| `LIMITED` | `FULL` | `mycroft.internet.connected` | connected | connected |
| `FULL` | `NONE` | `mycroft.internet.disconnected`, `mycroft.network.disconnected`, `enclosure.notify.no_internet` | disconnected | disconnected |
| `FULL` | `LIMITED` | `mycroft.internet.disconnected`, `enclosure.notify.no_internet` | disconnected | connected |

A service that starts after the plugin does not receive the earlier messages.
It can send `ovos.PHAL.internet_check` and read the response.

## Message context

Each sent message is a reply to the request message.
It keeps the context of the request, with `source` and `destination` exchanged.
A timed check uses a request that the plugin makes itself.

## A service that uses these messages

[ovos-core](https://github.com/OpenVoiceOS/ovos-core) uses them to load the skills that wait for the network or the internet.
For this, it asks for a check at start.
It loads those skills when the connection message arrives.
ovos-core 2.1.1 always does this.
From the prerelease 2.1.4a1, ovos-core does this only when `skills.use_deferred_loading` is `true`.

---
[← Prev](connectivity-check.md) · [Home](index.md)
