# Hi, I'm Tanish Anand 👋

3rd year B.Tech Data Science & AI @ IIT Guwahati

I build end-to-end data systems — from raw messy data to deployed ML pipelines and interactive dashboards.

[![LinkedIn](https://img.shields.io/badge/LinkedIn-tanish28-blue?style=flat&logo=linkedin)](https://www.linkedin.com/in/tanish28)
[![Live Demo](https://img.shields.io/badge/Live-User%20Behaviour%20Intelligence-brightgreen?style=flat)](https://userbehaviorintelligence-fu4vi8vjfsvnxurefjeyen.streamlit.app)

---

## 🧠 AI / ML
- **scikit-learn, XGBoost, PyTorch** — classification, clustering, reinforcement learning
- **SHAP** — model explainability and feature importance
- **Cohort analysis, RFM scoring, K-Means, PCA**

## ⚙️ Backend
- **FastAPI, uvicorn** — REST APIs with auto-generated OpenAPI/Swagger docs
- **Docker, Docker Compose** — containerised services
- **SQLite, MySQL, PostgreSQL** — relational data modelling and SQL analytics

## 🖥️ Data & Visualisation
- **Pandas, NumPy, Matplotlib, Seaborn** — data processing and EDA
- **Streamlit** — interactive ML dashboards
- **React, Recharts, Tailwind CSS** — frontend analytics interfaces

---

## 📂 Projects

### 🔴 [User Behaviour Intelligence](https://github.com/tanish028/User_Behavior_Intelligence) · [Live](https://userbehaviorintelligence-fu4vi8vjfsvnxurefjeyen.streamlit.app)
Customer analytics pipeline on 1,067,371 retail transactions (UCI Online Retail II).
- RFM scoring → K-Means clustering (elbow + silhouette validation) → 3 actionable segments
- XGBoost churn classifier — caught data leakage from R-Score (AUC dropped from 0.996 to honest **0.778**); F-Score identified as dominant predictor via SHAP
- Cohort retention heatmap: 22.5% Month-1 retention dropping to 17.8% by Month 6
- Cluster-aware product recommendations + live churn predictor deployed on Streamlit

### 📊 [IIT Placement Intelligence Platform](https://github.com/tanish028/IIT_Placement_Intelligence_Platform) · [Live](https://iit-placement-intelligence-platform.vercel.app)
Full-stack analytics platform centralising 5 years of placement data across 13 IITs.
- 9 REST endpoints (FastAPI) serving comparisons, branch rankings, sector analytics, and trend analysis
- Two Random Forest Regressors: package prediction (**CV R²=0.87**, MAE=1.92 LPA) and placement % (**CV R²=0.79**); SHAP breakdowns and 95% confidence intervals per prediction
- React + Recharts frontend deployed on Vercel; FastAPI + MySQL backend on Render

### 🤖 [Path Planning for Mobile Robots using Q-Learning and DQN](https://github.com/tanish028/Q-Learning-based-navigation-for-mobile-robots-in-unknown-environments-)
Autonomous robot navigation in unknown grid environments using reinforcement learning.
- Implemented Basic Q-Learning, Improved Q-Learning (APF gravity field, 8-action space), and DQN (MLP, target network, 10k replay buffer in PyTorch)
- Improved Q-Learning: **100% success rate**, 44% shorter paths, 6× faster convergence vs baseline
- DQN: **96.5% success** on 40×40 grids where tabular Q-table fails entirely
- Multi-seed evaluation (mean ± std over 10 environments); reference: Wang et al. (IEEE ICIEA 2022)

### 🛸 [AEOS Satellite Scheduling under Cloud Coverage Uncertainty](https://github.com/tanish028/AEOS-Satellite-Scheduling)
Optimisation of agile Earth observation satellite scheduling under stochastic cloud coverage.
- Modelled as a Chance Constrained Programme (90% confidence profit threshold)
- Implemented Improved Simulated Annealing with Metropolis acceptance and Monte Carlo profit evaluation across 5 feasibility constraints
- **+24% to +49% improvement** over greedy baseline across instance sizes of 50–100 targets; γ=0.10 optimal
- Team of 3; reference: Han et al. (IEEE TSMC 2023)

### 🛠️ [CoverCraft](https://github.com/tanish028/covercraft)
Chrome extension for generating tailored cover letters from a job description and resume using Claude API.

---

*Open to ML, Data Science, and SDE internship opportunities.*
