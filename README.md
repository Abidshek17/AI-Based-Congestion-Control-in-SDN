# AI-Based Dynamic Congestion Control in Software-Defined Networks (SDN)

## 📌 Overview
Software-Defined Networking (SDN) provides centralized and programmable network control, enabling efficient traffic management.  
This project presents an **AI-based dynamic congestion control mechanism** that leverages machine learning to **detect congestion early** and **adapt routing decisions in real time**, improving overall network performance.

The system is evaluated using SDN simulation and compared against traditional rule-based routing methods.

---

## 🎯 Objectives
- Detect network congestion proactively using machine learning
- Reduce packet loss and end-to-end latency
- Improve overall network throughput
- Compare AI-based routing with traditional SDN approaches

---

## 🛠️ Technologies Used
- **Programming Language:** Python  
- **Networking:** Software-Defined Networking (SDN), OpenFlow  
- **SDN Controller:** Ryu  
- **Simulation Tool:** Mininet  
- **Concepts:** Machine Learning, Congestion Control, Adaptive Routing  

---

## 🧩 System Architecture
- **SDN Controller:** Centralized controller integrated with AI module  
- **Data Plane:** OpenFlow-enabled switches  
- **AI Engine:** Machine learning model for congestion prediction  
- **Routing Module:** Dynamically updates flow tables to mitigate congestion  

---

## ⚙️ Methodology
1. Collect real-time flow and port statistics from SDN switches  
2. Extract features such as queue length, packet loss, and link utilization  
3. Use machine learning models to predict congestion state  
4. Apply adaptive routing decisions via the SDN controller  
5. Update flow rules dynamically using OpenFlow  

---

## ▶️ How to Run the Project

### Prerequisites
- Ubuntu/Linux OS
- Python 3.x
- Mininet
- Ryu SDN Controller
- OpenFlow-enabled switches

### Execution Steps
```bash
git clone https://github.com/Abidshek17/AI-Based-Congestion-Control-in-SDN
cd AI-Based-Congestion-Control-in-SDN
sudo python controller.py
sudo mn --custom topology.py --topo mytopo --controller=remote
