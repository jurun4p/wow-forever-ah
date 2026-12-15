from pathlib import Path

DEPLOY_DIR = Path(r"D:\Project\AhStock\deploy")

REQUIREMENTS_TXT = """fastapi>=0.115.0
uvicorn[standard]>=0.30.0
requests>=2.32.0
python-dotenv>=1.0.1
"""

ENV_OCI_EXAMPLE = """BNET_CLIENT_ID=your_real_client_id_here
BNET_CLIENT_SECRET=your_real_client_secret_here
WOW_REGION=us
WOW_RULESET_ID=2
WOW_LOCALE=en_US
POLL_INTERVAL_SECONDS=900
MARKET_DB_PATH=/opt/ahstock/forever_market.db
SAVE_JSON=0
"""

FETCHER_SERVICE = """[Unit]
Description=WoW Forever Auction House Fetcher
After=network-online.target
Wants=network-online.target

[Service]
Type=simple
User=ubuntu
Group=ubuntu
WorkingDirectory=/opt/ahstock
EnvironmentFile=/opt/ahstock/.env
Environment=PYTHONUNBUFFERED=1
ExecStart=/opt/ahstock/.venv/bin/python /opt/ahstock/forever_ah_fetcher.py
Restart=always
RestartSec=15
KillSignal=SIGTERM
TimeoutStopSec=30
StandardOutput=journal
StandardError=journal

[Install]
WantedBy=multi-user.target
"""

DASHBOARD_SERVICE = """[Unit]
Description=WoW Forever AH Market Dashboard (FastAPI)
After=network-online.target ahstock-fetcher.service
Wants=network-online.target

[Service]
Type=simple
User=ubuntu
Group=ubuntu
WorkingDirectory=/opt/ahstock
EnvironmentFile=/opt/ahstock/.env
Environment=PYTHONUNBUFFERED=1
ExecStart=/opt/ahstock/.venv/bin/uvicorn market_dashboard:app --host 127.0.0.1 --port 8000
Restart=always
RestartSec=5
KillSignal=SIGTERM
TimeoutStopSec=20
StandardOutput=journal
StandardError=journal

[Install]
WantedBy=multi-user.target
"""


def main() -> None:
    DEPLOY_DIR.mkdir(parents=True, exist_ok=True)
    (DEPLOY_DIR / "requirements.txt").write_text(REQUIREMENTS_TXT.strip() + "\n", encoding="utf-8")
    (DEPLOY_DIR / ".env.oci.example").write_text(ENV_OCI_EXAMPLE.strip() + "\n", encoding="utf-8")
    (DEPLOY_DIR / "ahstock-fetcher.service").write_text(FETCHER_SERVICE.strip() + "\n", encoding="utf-8")
    (DEPLOY_DIR / "ahstock-dashboard.service").write_text(DASHBOARD_SERVICE.strip() + "\n", encoding="utf-8")

    print("OCI deployment files created:")
    for file_path in sorted(DEPLOY_DIR.iterdir()):
        print(f"  - {file_path}")


if __name__ == "__main__":
    main()