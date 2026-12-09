# Corre o tAge do LODO e do LOIO a partir do repositorio
import pandas as pd
from pathlib import Path

from clocks.tage import tage_LODO, tage_LOIO

results = Path(__file__).resolve().parents[2] / "results"

pred_lodo = pd.read_csv(results / "predictions_mortality_LODO.csv")
pred_loio = pd.read_csv(results / "predictions_mortality_LOIO.csv")

tage_LODO(pred_lodo, results)
tage_LOIO(pred_loio, results)

