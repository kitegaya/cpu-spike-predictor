# CPU Spike Predictor

A machine learning model that predicts whether CPU usage will exceed its median
in the next 5 minutes, using real‑time metrics from Prometheus and Node Exporter.

## Tools
- Python (pandas, scikit‑learn)
- Prometheus & Node Exporter
- Jupyter Notebook

## How to Run
1. Clone the repository.
2. Create a virtual environment: `python3 -m venv venv && source venv/bin/activate`
3. Install dependencies: `pip install -r requirements.txt`
4. Ensure Prometheus is running and scrape your metrics.
5. Open `spike_predictor.ipynb` and run all cells.

## Results
- Accuracy: 76%
- Precision (Spike): 0.76
- Recall (Spike): 0.71
- Model saved as `spike_predictor.pkl`