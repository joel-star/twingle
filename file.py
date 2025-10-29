import requests
import json
from requests.auth import HTTPBasicAuth

# ===== CONFIGURATION =====
CONNECT_URL = "https://dfw-vd-sdp02.dev.svbank.com:8083"
OUTPUT_FILE = "kafka_connector_status_report.txt"

# If authentication required:
AUTH = None  # Example: HTTPBasicAuth("user", "password")
# ==========================

def main():
    try:
        # --- 1️⃣ Fetch all connectors ---
        connectors_resp = requests.get(f"{CONNECT_URL}/connectors", auth=AUTH, verify=False)
        connectors_resp.raise_for_status()
        connectors = connectors_resp.json()

        if not connectors:
            print("No connectors found.")
            return

        # --- 2️⃣ Fetch plugin versions ---
        plugins_resp = requests.get(f"{CONNECT_URL}/connector-plugins", auth=AUTH, verify=False)
        plugins_resp.raise_for_status()
        plugins = plugins_resp.json()

        with open(OUTPUT_FILE, "w") as f:
            f.write(f"Kafka Connector Status Report from {CONNECT_URL}\n")
            f.write("=" * 100 + "\n\n")

            # Write plugin info
            f.write("🔌 Available Connector Plugins:\n")
            for plugin in plugins:
                f.write(f"- Class: {plugin.get('class', '')}\n")
                f.write(f"  Type: {plugin.get('type', '')}\n")
                f.write(f"  Version: {plugin.get('version', '')}\n\n")

            f.write("=" * 100 + "\n\n")
            f.write("🔗 Connector Status Summary:\n\n")

            # --- 3️⃣ For each connector, get status ---
            for connector in connectors:
                status_url = f"{CONNECT_URL}/connectors/{connector}/status"
                try:
                    status_resp = requests.get(status_url, auth=AUTH, verify=False)
                    status_resp.raise_for_status()
                    status_data = status_resp.json()
                    state = status_data.get("connector", {}).get("state", "UNKNOWN")
                    f.write(f"{connector}: {state}\n")
                except requests.exceptions.RequestException as e:
                    f.write(f"{connector}: ❌ Error fetching status - {e}\n")

        print(f"✅ Connector status report generated successfully: {OUTPUT_FILE}")

    except requests.exceptions.RequestException as e:
        print(f"❌ Error fetching connectors: {e}")

if __name__ == "__main__":
    main()
