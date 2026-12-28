"""Synthetic PiPower 5 and API metadata contract tests (no hardware writes)."""

import unittest
from unittest.mock import AsyncMock, patch

import aiohttp

from pironman import (
    PironmanAPIError,
    PironmanAPIInfo,
    PironmanClient,
    power_measurements,
)
from pironman.models import detect_model, resolve_model


class UltraContractTests(unittest.TestCase):
    def test_explicit_model_and_alias(self):
        for value in ("pironman5-ultra", "ultra", "ups", "Pironman 5 Ultra"):
            self.assertEqual(detect_model({"id": value}), "ultra")
        self.assertEqual(resolve_model({}, "ultra"), ("ultra", "manual"))
        self.assertIsNone(detect_model({"id": "pironman5-ultra", "model": "max"}))
        self.assertIsNone(detect_model({"peripherals": ["pipower5"]}))
        self.assertEqual(detect_model({"id": "pironman5-max"}), "max")

    def test_metadata(self):
        info = PironmanAPIInfo.from_api(
            {
                "api_version": "1.0",
                "dashboard_version": "2.0.4",
                "device_software_version": "1.4.4",
                "device_id": "pironman5-ultra",
                "schema_version": "1.0",
                "unrelated": "ignored",
            }
        )
        self.assertEqual(
            info,
            PironmanAPIInfo(
                "1.0",
                "2.0.4",
                "1.4.4",
                "pironman5-ultra",
                "1.0",
            ),
        )
        self.assertEqual(
            PironmanAPIInfo.from_api(
                {
                    "api_version": " ",
                    "schema_version": 1,
                }
            ),
            PironmanAPIInfo(None, None, None, None, None),
        )

    def test_power_and_capability(self):
        raw = {
            "battery_percentage": 0,
            "battery_voltage": 7400,
            "battery_current": -1000,
            "input_voltage": 5000,
            "input_current": 2000,
            "output_voltage": 5000,
            "output_current": 1200,
            "power_source": 1,
        }
        self.assertEqual(power_measurements(raw, supported=False), {})
        self.assertEqual(
            power_measurements(raw, supported=True),
            {
                "battery_percentage": 0,
                "battery_voltage": 7.4,
                "battery_current": -1.0,
                "input_voltage": 5.0,
                "input_current": 2.0,
                "output_voltage": 5.0,
                "output_current": 1.2,
                "power_source": "battery",
                "input_power": 10.0,
                "output_power": 6.0,
            },
        )
        self.assertEqual(
            power_measurements({"power_source": 0}, supported=True),
            {"power_source": "external"},
        )

    def test_missing_and_invalid(self):
        for value in (None, True, "5000", float("nan"), float("inf"), 10**400):
            self.assertEqual(
                power_measurements({"input_voltage": value}, supported=True), {}
            )
        self.assertEqual(
            power_measurements(
                {
                    "battery_percentage": 101,
                    "power_source": 2,
                    "output_current": -1,
                    "battery_voltage": -1,
                },
                supported=True,
            ),
            {},
        )
        self.assertEqual(
            power_measurements({"input_voltage": 0}, supported=True),
            {"input_voltage": 0.0},
        )


class ApiInfoClientTests(unittest.IsolatedAsyncioTestCase):
    async def test_optional_route(self):
        async with aiohttp.ClientSession() as session:
            client = PironmanClient("pironman.test", session)
            with patch.object(
                client,
                "_async_get_object",
                AsyncMock(return_value={"api_version": "1.0"}),
            ) as get:
                self.assertEqual((await client.async_get_api_info()).api_version, "1.0")
                get.assert_awaited_once_with("get-api-info")
            with patch.object(
                client,
                "_async_get_object",
                AsyncMock(side_effect=PironmanAPIError("get-api-info: HTTP 404")),
            ):
                with self.assertRaises(PironmanAPIError):
                    await client.async_get_api_info()
