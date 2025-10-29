import streamlit as st
import requests
import json
from requests.auth import HTTPBasicAuth

st.set_page_config(page_title="Kafka Connect Fetcher", page_icon="🧩", layout="centered")

st.title("🧩 Kafka Connectors Fetcher")

# --- Input Section ---
st.subheader("🔧 Configuration")
connect_url = st.text_input("Kafka Connect URL", "https://dfw-vd-sdp02.dev.svbank.com:8083")
output_file = st.text_input("Output file path", "sandbox_connectors.txt")
use_auth = st.checkbox("Use Authentication")

auth = None
if use_auth:
    username = st.text_input("Username", "")
    password = st.text_input("Password", "", type="password")
    if username and password:
        auth = HTTPBasicAuth(username, password)

# --- Fetch Button ---
if st.button("Fetch Connectors"):
    try:
        st.write("⏳ Fetching connectors...")

        response = requests.get(f"{connect_url}/connectors", auth=auth, verify=False)
        response.raise_for_status()
        connectors = response.json()

        if not connectors:
            st.warning("No connectors found.")
        else:
            with open(output_file, "w") as f:
                f.write(f"Kafka Connectors from {connect_url}\n")
                f.write("=" * 80 + "\n\n")

                for connector in connectors:
                    f.write(f"Connector Name: {connector}\n")

                    config_url = f"{connect_url}/connectors/{connector}/config"
                    config_resp = requests.get(config_url, auth=auth, verify=False)
                    config_resp.raise_for_status()
                    config = config_resp.json()

                    f.write("Configuration:\n")
                    f.write(json.dumps(config, indent=4))
                    f.write("\n" + "-" * 80 + "\n\n")

            st.success(f"✅ All connector details saved to '{output_file}'")

            with open(output_file, "r") as file:
                content = file.read()
                st.text_area("📄 Output Preview", content, height=300)

    except requests.exceptions.RequestException as e:
        st.error(f"❌ Error fetching connectors: {e}")
