# Runs tAge for LODO and LOIO on the predictions in the results folder
import pandas as pd
from pathlib import Path

from clocks.tage import tage_LODO, tage_LOIO

results = Path(__file__).resolve().parents[2] / "results"

pred_lodo = pd.read_csv(results / "predictions_mortality_LODO.csv")
pred_loio = pd.read_csv(results / "predictions_mortality_LOIO.csv")

tage_LODO(pred_lodo, results)
tage_LOIO(pred_loio, results)

