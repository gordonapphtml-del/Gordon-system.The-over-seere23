# filename: monitoring_engine.py
# Copyright (c) 2026 Jonathon Maes. All rights reserved.
# Proprietary and Confidential. Intellectual Property of Jonathon Maes / JMWWE.

import os
import asyncio
import httpx
import logging

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
logger = logging.getLogger("GordonTelemetryMonitor")

class GordonMeshMonitor:
    def __init__(self, target_url: str, auth_token: str):
        self.target_url = target_url.rstrip("/")
        self.headers = {"X-Gordon-Auth-Token": auth_token}
        self.is_running = False

    async def poll_mesh_diagnostics(self):
        self.is_running = True
        logger.info("Starting API status monitor.")

        async with httpx.AsyncClient() as client:
            while self.is_running:
                try:
                    response = await client.get(f"{self.target_url}/api/status", headers=self.headers, timeout=5.0)
                    if response.status_code == 200:
                        data = response.json()
                        logger.info(
                            "API status | State: %s | Service: %s",
                            data.get("status"),
                            data.get("service"),
                        )
                    else:
                        logger.warning("API status request returned HTTP %s", response.status_code)
                except httpx.RequestError as exc:
                    logger.error("API request failed: %s", exc)

                await asyncio.sleep(5)

    def terminate_monitor_loop(self):
        logger.info("Stopping API status monitor.")
        self.is_running = False

if __name__ == "__main__":
    token = os.getenv("GORDON_AUTH_TOKEN")
    if not token:
        raise SystemExit("Set GORDON_AUTH_TOKEN to the API token before starting the monitor.")
    target_url = os.getenv("GORDON_API_URL", "http://127.0.0.1:8000")
    monitor = GordonMeshMonitor(target_url=target_url, auth_token=token)
    try:
        asyncio.run(monitor.poll_mesh_diagnostics())
    except KeyboardInterrupt:
        monitor.terminate_monitor_loop()
