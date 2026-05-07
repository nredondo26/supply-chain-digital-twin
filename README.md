# 🌎 Supply Chain Digital Twin (SCDT): Enterprise Edition

> **High-Fidelity Agent-Based Simulation for Global Logistics & Resilience Analytics.**

The **Supply Chain Digital Twin (SCDT)** is a professional-grade simulation platform designed to model, analyze, and optimize complex global supply chains. Built with Python, Mesa 3.3, and Streamlit, it provides a real-time 3D environment to simulate disruptions, financial performance, and logistical strategies.

---

## 🚀 Core Features

### 🔹 Global Agent-Based Engine
*   **Intelligent Nodes**: Advanced modeling of Suppliers, Factories, and Warehouses with localized production rates and storage limits.
*   **Dynamic Logistics**: Real-time carriers moving across a 3D global map using geodesic coordinates.
*   **Multimodal Transport**: Toggle between **Air (Express)** and **Sea (Economy)** to optimize the trade-off between speed and cost.

### 🧪 Resilience & Chaos Engineering
*   **Stress Testing**: Manually block/unblock nodes to simulate port strikes, factory failures, or geopolitical crises.
*   **Chaos Engine (IA)**: An automated disruption engine that triggers random external events to test the "antifragility" of your network.
*   **Impact Reporting**: Automated generation of commercial reports detailing units lost and financial impact.

### 💰 Financial Intelligence
*   **Real-time P&L**: Live tracking of Revenue, Transport Costs, and Holding Costs.
*   **Net Profit Analytics**: Visualization of margins to identify inefficiencies in the supply chain.

### 🏗️ Network Designer
*   **Dynamic Customization**: Add new nodes anywhere in the world via the interactive UI.
*   **Scenario Management**: Reset and redesign networks from scratch to compare "What-If" scenarios.

---

## 🛠️ Technology Stack
*   **Core**: Python 3.10+
*   **Simulation**: [Mesa 3.3](https://mesa.readthedocs.io/) (Agent-Based Modeling)
*   **UI/Frontend**: [Streamlit](https://streamlit.io/)
*   **3D Geospatial**: [Pydeck](https://pydeck.gl/)
*   **Data Science**: Pandas, NumPy, Plotly

---

## 📦 Installation & Setup

1. **Clone the repository**:
   ```bash
   git clone https://github.com/nredondo26/supply-chain-digital-twin.git
   cd supply-chain-digital-twin
   ```

2. **Create virtual environment**:
   ```bash
   python -m venv .venv
   source .venv/bin/activate  # In Windows: .venv\Scripts\activate
   ```

3. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

4. **Launch the platform**:
   ```bash
   streamlit run src/visualization/dashboard.py
   ```

---

## 💼 Business Use Cases
*   **Risk Management**: Quantify the dollar impact of a potential port closure.
*   **Logistics Optimization**: Compare the ROI of switching from sea to air for critical components.
*   **Infrastructure Planning**: Simulate the impact of opening a new distribution center in a specific region.

---

## 📄 License
This project is licensed under the **MIT License** - see the [LICENSE](LICENSE) file for details.

---
**Developed by [Nelson Redondo](https://github.com/nredondo26) - 2026**
