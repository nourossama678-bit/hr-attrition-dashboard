# 👥 Executive HR Dashboard — Employee Attrition

Interactive BI dashboard built with **Streamlit** and **Plotly** to answer one question:
**why do employees leave, and where should HR act first?**

🔗 **Live app:** _add your Streamlit Cloud URL here_

## Features
- 4 sidebar filters (department, gender, age range, overtime) with empty-state handling
- 5 KPI cards with deltas vs the overall workforce
- 4 interactive Plotly views: trend, comparison, relationship (heatmap + box plot), drill-down (sunburst)
- Automated insight callout that updates with the filters
- Download the filtered data as CSV

## Dataset
IBM HR Analytics Employee Attrition & Performance (Kaggle):
https://www.kaggle.com/datasets/pavansubhasht/ibm-hr-analytics-attrition-dataset
Saved as `data/HR_Analytics.csv`.

## Run locally
```bash
pip install -r requirements.txt
streamlit run app.py
```

## Project structure
```
├── app.py
├── data/HR_Analytics.csv
├── requirements.txt
├── .streamlit/config.toml   # custom theme
└── README.md
```

## Tech stack
Python · Streamlit · Pandas · Plotly
