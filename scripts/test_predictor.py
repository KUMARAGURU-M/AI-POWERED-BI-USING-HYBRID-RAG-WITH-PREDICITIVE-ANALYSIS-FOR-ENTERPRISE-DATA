import sys
import os

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from app.ml.predictor import predict_demand

prediction = predict_demand(
    product_name="Webcam Pro",
    future_month=12,
    future_quarter=4
)

print(f"📈 Predicted demand for Webcam Pro: {prediction} units")
