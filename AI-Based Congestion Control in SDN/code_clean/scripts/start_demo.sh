
#!/usr/bin/env bash
set -e
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT"

echo "🚀 Starting Demo: AI-Based Congestion Control in SDN"
echo "1) Bringing up containers..."
make up

echo "2) Waiting 10s for services to stabilize..."
sleep 10

echo "3) Training model (writes logs/ai_summary.json)"
python3 docker/images/backend/ai/train_model.py || true

echo "4) Generating analytics plots (util_vs_queue, loss_vs_throughput, delay_hist, roc_curve if available)"
make plots || python3 scripts/generate_plots.py || true

echo "5) Inserting Grafana snapshots into Overleaf (if exporter produced images)"
make report || true

echo "6) Building PDF report"
make pdf || true

echo "✅ Demo complete!"
echo "📊 Figures:   overleaf/figures/"
echo "📄 PDF report: overleaf/build/AI_Congestion_Report.pdf"
echo "🖥  Frontend:  http://localhost:3000"
echo "🧠 Backend:   http://localhost:5000"
