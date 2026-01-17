
# AI-Based Congestion Control in SDN — Final v13 (Docker One-Click)

## 1) Configure email (optional but recommended)
Edit `docker/images/backend/.env` and set:
- SMTP_USER = your Gmail (e.g., adityakumarmaurya03@gmail.com)
- SMTP_PASS = Gmail App Password (16 chars)
- ALERT_TO  = destination email

## 2) Start whole stack (one click)
```bash
chmod +x scripts/make_up.sh scripts/make_down.sh scripts/mininet_demo.sh
./scripts/make_up.sh
```

Services:
- Backend:    http://localhost:5000
- Frontend:   http://localhost:3000
- Prometheus: http://localhost:9090
- Grafana:    http://localhost:3001

## 3) Run Mininet (in container)
```bash
./scripts/mininet_demo.sh
# in the Mininet shell you can run iperf3 etc.
```

## 4) Stop everything
```bash
./scripts/make_down.sh
```

## 5) Overleaf report
Open `overleaf/main.tex`. The scaffold includes 25+ sections. Replace placeholders with your content. Figures can be dropped into `overleaf/figures/` (Grafana exports can be mounted from backend if desired).

## Notes
- This stack is fully containerized; no host Python/Node setup needed.
- Email alerts are supported via Gmail SMTP (app password required).


---
## v13.1 Enhancements
- 🖼️ **Auto Grafana exports** (hourly) to `overleaf/figures/` (file name: `grafana_dashboard_YYYY-MM-DD_HH-MM.png`).
- 🧑‍💻 **Policy Editor UI** added (tab in the frontend) with propose/approve workflow.
- 🎛️ **Demo Mode**: enabled by default; generates synthetic spikes for clear demos and email alerts.
- Toggle via `docker/images/backend/.env` (DEMO_MODE, AUTO_EXPORT_GRAFANA, RENDER_INTERVAL_MIN).

### Run (Docker)
```bash
chmod +x scripts/make_up.sh scripts/make_down.sh scripts/mininet_demo.sh
./scripts/make_up.sh
# Frontend -> Policy tab for editing. Overleaf figures auto-populate hourly.
```


---
## v13.3 Final
- ✅ Backend: `/policy_list?status=pending|active|archived|approved`
- ✅ Frontend: Pending list table with click-to-approve
- ✅ Makefile: `make up`, `make down`, `make report`, `make logs`
- ✅ Overleaf: `make report` auto-inserts latest Grafana figures

### One-liners
```bash
make up
# ... use the app ...
make report   # inject figures into Overleaf
make down
```


---
## v13.4 Final (Publication-Ready + Analytics)
- 📚 Dataset added: `data/training/network_metrics.csv`
- 🤖 Training updates: `docker/images/backend/ai/train_model.py` now writes `logs/ai_summary.json`
- 📈 Plots generator: `scripts/generate_plots.py` → saves PNGs under `overleaf/figures/`
- 🔐 JWT endpoints: `/login_jwt`, `/refresh` (non-breaking, old auth still works)
- 🧠 Frontend "AI Insights" tab shows model metrics & figure list
- 🛠️ Makefile target `make plots`

### Typical workflow
```bash
make up
python3 docker/images/backend/ai/train_model.py   # train + save summary
make plots                                        # generate figures
make report                                       # inject Grafana figures to Overleaf
# (add your plots in the results chapter manually or via Overleaf)
make down
```


---
## v13.4.1 Patch (JWT-secured + Auto-PDF)
- 🔐 JWT-only enforcement (legacy sessions disabled). Use `/login_jwt` + `Authorization: Bearer <token>`.
- 📄 Auto-compile Overleaf to PDF: `make pdf` → `overleaf/build/AI_Congestion_Report.pdf`.
- 📈 Extra plots: ROC curve + feature importance (if model available).
- 🧾 LaTeX snippet auto-generated: `overleaf/chapters/auto/ai_summary.tex` (inserted into results chapter).

### Demo flow
```
make up
python3 docker/images/backend/ai/train_model.py
make plots
make report
make pdf
make down
```


---
## v13.4.2 (Demo & Report Ready)
- 🧪 One-click demo: `make demo` (or `bash scripts/start_demo.sh`)
- 🖼 Auto-update Overleaf figure list: `python3 scripts/update_overleaf_figures.py`
- 📄 Precompiled placeholder PDF at `overleaf/build/AI_Congestion_Report.pdf` (build full report with `make pdf`)
- 📂 Demo dataset: `data/demo/demo_flows.csv`
- 🧰 New Make targets: `demo`, `pdf-all`

### Quick demo
```bash
make demo
```
This:
1) starts containers
2) trains model
3) generates plots
4) injects Grafana figures
5) compiles the PDF
6) prints endpoints & locations
