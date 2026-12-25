# How a check works

<!-- agent-hint
covers: the two tests, check times, connectivity states, network_tests keys, limits
source: ovos_phal_plugin_connectivity_events/__init__.py, ovos_utils/network_utils.py (ovos-utils)
generated: no
verify: python3 docs/check_examples.py
see: bus-messages.md
-->

This page tells you how the plugin decides that a device is online, and where that decision can be wrong.

## The two tests

A check first opens a TCP connection to port 53 of a DNS server. It does not resolve a name.
Then it sends an HTTP HEAD request to a web address.

```mermaid
flowchart TD
    A[Check] --> B{"Port 53 of a DNS server opens?"}
    B -- no --> N[NONE]
    B -- yes --> C{"A web address answers?"}
    C -- no --> L[LIMITED]
    C -- yes --> F[FULL]
```

Each test has a primary address and a secondary address. The second address is used only when the first one fails.
Each DNS connection waits at most 3 seconds. The HTTP request sets no timeout.
Any HTTP response is a success, whatever its status code.

## When a check runs

The plugin runs one check when it starts.
After that check, and after each timed check, it waits `check_interval` seconds.
Then it runs the next timed check.
It also runs a check for each `ovos.PHAL.internet_check` message.
With `disable_scheduled_checks`, only the message starts a check.

## States

The plugin keeps one state. The names and numbers follow the connectivity states of NetworkManager.

| State | Value | A check gives this state | Network | Internet |
|---|---|---|---|---|
| `UNKNOWN` | 0 | no, it is the state before the first check | disconnected | disconnected |
| `NONE` | 1 | yes | disconnected | disconnected |
| `PORTAL` | 2 | no | connected | disconnected |
| `LIMITED` | 3 | yes | connected | disconnected |
| `FULL` | 4 | yes | connected | connected |

## Test addresses

The tests come from `ovos_utils.network_utils` in [ovos-utils](https://github.com/OpenVoiceOS/ovos-utils/blob/dev/ovos_utils/network_utils.py).
That module reads these keys from the top-level `network_tests` section of `mycroft.conf`.
The defaults are the values of `_DEFAULT_TEST_CONFIG` in that module:

| Key | Default | Used by |
|---|---|---|
| `dns_primary` | `1.1.1.1` | DNS test |
| `dns_secondary` | `8.8.8.8` | DNS test |
| `web_url` | `http://nmcheck.gnome.org/check_network_status.txt` | HTTP test |
| `web_url_secondary` | `https://checkonline.home-assistant.io/online.txt` | HTTP test |

To test against your own servers, set these four keys.

## Limits

- The plugin does not detect a captive portal. A portal that lets the two tests pass gives `FULL`.
- A network that blocks TCP port 53 to the two DNS servers gives `NONE`, even when web access works. Set `dns_primary` to a server that the network permits.
- One failed check changes the state. The next timed check comes after the full `check_interval`. See [issue #10](https://github.com/OpenVoiceOS/ovos-PHAL-plugin-connectivity-events/issues/10).
- Each check writes two lines to the debug log. See [issue #16](https://github.com/OpenVoiceOS/ovos-PHAL-plugin-connectivity-events/issues/16).

---
[← Prev](index.md) · [Home](index.md) · [Next →](bus-messages.md)
