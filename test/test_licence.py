"""The built distribution publishes its SPDX license expression."""

from importlib.metadata import metadata


def test_wheel_declares_licence_expression():
    package = metadata("ovos_phal_plugin_connectivity_events")

    assert package["License-Expression"] == "Apache-2.0"
