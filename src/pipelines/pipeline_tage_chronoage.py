# Runs tAge for the chronological clock (LODO) on the predictions in the results folder
import pandas as pd
from pathlib import Path

from clocks.tage import tage_LODO_chronoage

results = Path(__file__).resolve().parents[2] / "results"

pred_lodo = pd.read_csv(results / "predictions_age_LODO.csv")

tage_LODO_chronoage(pred_lodo, results)
