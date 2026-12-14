# filename: ble_exceptions.py
# Copyright (c) 2026 Jonathon Maes. All rights reserved.
# Proprietary and Confidential. Intellectual Property of Jonathon Maes / JMWWE.

import logging
from typing import Dict, Any

logger = logging.getLogger("GordonBLEHandler")

class BLEParsingException(Exception):
    pass

class MalformedPayloadException(BLEParsingException):
    pass

class SignalSaturationException(BLEParsingException):
    pass

class BLEPacketValidator:
    @staticmethod
    def validate_advertising_frame(packet: Dict[str, Any]) -> bool:
        required_fields = ["mac", "rssi", "adv_data"]
        if not all(field in packet for field in required_fields):
            raise MalformedPayloadException("Incomplete BLE frame payload dropped.")

        if packet["rssi"] > 0 or packet["rssi"] < -120:
            raise SignalSaturationException(
                f"Anomalous RSSI bound variance intercepted: {packet['rssi']} dBm"
            )

        return True

    @staticmethod
    def capture_exception_vector(exc: BLEParsingException, raw_frame: Dict[str, Any]) -> Dict[str, Any]:
        error_payload = {
            "exception_type": exc.__class__.__name__,
            "message": str(exc),
            "offending_payload": raw_frame,
            "remediation_action": "DROP_AND_LOG"
        }
        logger.error(f"BLE Core Exception Isolated: {error_payload['message']}")
        return error_payload
