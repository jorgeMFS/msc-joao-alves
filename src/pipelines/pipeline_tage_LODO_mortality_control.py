# Runs tAge for LODO Mortality Control on the predictions in the results folder
import pandas as pd
from pathlib import Path

from clocks.tage import tage_LODO_mortality_control

results = Path(__file__).resolve().parents[2] / "results"

pred_lodo_mortality_control = pd.read_csv(results / "predictions_mortality_LODO_control.csv")

tage_LODO_mortality_control(pred_lodo_mortality_control, results)

