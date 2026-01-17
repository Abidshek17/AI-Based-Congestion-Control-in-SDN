
import csv
from pathlib import Path
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / 'data' / 'training' / 'network_metrics.csv'
FIG = ROOT / 'overleaf' / 'figures'
FIG.mkdir(parents=True, exist_ok=True)

u, q, loss, thr, dly, y = [], [], [], [], [], []
with open(DATA) as f:
    r=csv.DictReader(f)
    for row in r:
        u.append(float(row['link_util']))
        q.append(float(row['queue_len']))
        loss.append(float(row['packet_loss']))
        thr.append(float(row['throughput']))
        dly.append(float(row['delay']))
        y.append(int(row['congested']))

# 1) util vs queue
plt.figure()
plt.scatter(u, q, s=6)
plt.xlabel('Utilization (%)'); plt.ylabel('Queue Length')
plt.title('Utilization vs Queue')
plt.savefig(FIG/'util_vs_queue.png', bbox_inches='tight'); plt.close()

# 2) loss vs throughput
plt.figure()
plt.scatter(loss, thr, s=6)
plt.xlabel('Packet Loss (%)'); plt.ylabel('Throughput (Mbps)')
plt.title('Loss vs Throughput')
plt.savefig(FIG/'loss_vs_throughput.png', bbox_inches='tight'); plt.close()

# 3) delay distribution
plt.figure()
plt.hist(dly, bins=30)
plt.xlabel('Delay (ms)'); plt.ylabel('Count')
plt.title('Delay Distribution')
plt.savefig(FIG/'delay_hist.png', bbox_inches='tight'); plt.close()

print("Saved plots to", FIG)


# 4) ROC curve & feature importance (if model is available)
try:
    import pickle, numpy as np
    from sklearn.metrics import roc_curve, auc
    MODEL = ROOT / 'docker' / 'images' / 'backend' / 'ai' / 'model' / 'model.pkl'
    if MODEL.exists():
        with open(MODEL,'rb') as f: clf = pickle.load(f)
        import csv
        X=[]; Y=[]
        with open(DATA) as f:
            r=csv.DictReader(f)
            for row in r:
                util=float(row['link_util']); queue=float(row['queue_len']); bw = 0.6*util + 0.4*queue
                X.append([util,queue,bw]); Y.append(int(row['congested']))
        X=np.array(X); Y=np.array(Y)
        if hasattr(clf, "predict_proba"):
            proba = clf.predict_proba(X)[:,1]
            fpr, tpr, _ = roc_curve(Y, proba)
            roc_auc = auc(fpr, tpr)
            plt.figure()
            plt.plot(fpr, tpr, lw=2, label=f'ROC curve (area = {roc_auc:.2f})')
            plt.plot([0,1],[0,1], lw=1, linestyle='--')
            plt.xlabel('False Positive Rate'); plt.ylabel('True Positive Rate'); plt.title('ROC Curve')
            plt.legend(loc='lower right')
            plt.savefig(FIG/'roc_curve.png', bbox_inches='tight'); plt.close()
        # feature importance
        if hasattr(clf, "feature_importances_"):
            imp = clf.feature_importances_
            names = ['util','queue','bw']
            plt.figure()
            plt.bar(names, imp)
            plt.ylabel('Importance'); plt.title('Feature Importance')
            plt.savefig(FIG/'feature_importance.png', bbox_inches='tight'); plt.close()
except Exception as e:
    print("Skip ROC/importance:", e)
