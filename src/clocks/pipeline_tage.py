# Imports
import pandas as pd
from pathlib import Path

from clocks.tage import tage


pred_lodo = pd.read_csv(
    "/data/home/joao.alves21/storage/results/predictions_mortality_LODO.csv"
)

pred_loio = pd.read_csv(
    "/data/home/joao.alves21/storage/results/predictions_mortality_LOIO.csv"
)

op1 = Path("/data/home/joao.alves21/storage/results/")

op2 = Path("/data/home/joao.alves21/storage/results/")

tageLODO = tage(pred_lodo, op1, LOO= "LODO")

tageLOIO = tage(pred_loio, op2, LOO = "LOIO")

