# Smart E-Commerce Intelligence & Customer Analytics Platform

Interactive Streamlit analytics for sales, customers, products, forecasting, churn screening, relationship maps, digital twins, anomaly detection and simplified data exploration.

## One-click Windows launch

1. Download the [project ZIP](https://github.com/Sukhwinder17/smart-ecommerce-intelligence/archive/refs/heads/main.zip) and extract all files.
2. Double-click **RUN.bat** in the extracted repository root (or **run.bat** inside the project folder).
3. On first run, the launcher checks for Python 3.11–3.13 and attempts to install Python 3.11 through winget if necessary. It creates a local virtual environment and installs requirements. Internet access and permission to install software are required. If winget is unavailable, install Python from https://www.python.org/downloads/ and retry.
4. Streamlit starts and opens your browser. If the browser does not open, follow the local URL printed in the terminal. Keep the terminal open while using the application.
5. On later launches, installed dependencies are reused. Changes to requirements trigger dependency installation automatically.

No VS Code, Git or Node.js is required for the standard Python dashboard. The optional Aceternity React shader still requires a separate Node.js build; the default CSS cloud effect works without it.

## macOS and Linux

Install Python 3.11–3.13 with pip and venv support first, then run `sh run.sh` from the extracted repository root. The launcher handles the virtual environment and Python dependencies. On Linux, install the appropriate python3-venv package if required.

## Dataset

Upload a compatible CSV, XLSX or ZIP via the dashboard. A real example dataset is available at https://archive.ics.uci.edu/dataset/502/online+retail+ii. The dataset is not bundled; upload it or place it in data/raw/ inside the project folder.

## Updating

If you cloned the repository, run `git pull origin main`, then launch again. If you downloaded a ZIP, download a new ZIP for updates and retain your data separately.

## Limitations

Churn screening and next-purchase estimates are heuristics, sales forecasting uses a moving-average baseline, and anomaly flags are not proof of fraud. Advanced ML training and full database integration remain incomplete.
