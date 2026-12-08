# Imports
import pandas as pd
from pathlib import Path

from src.clocks.tage import tage


pred_lodo = pd.read_csv(
    "C:/Users/João Alves/Desktop/Thesis/msc-joao-alves/results/predictions_mortality_LODO.csv"
)

pred_loio = pd.read_csv(
    "C:/Users/João Alves/Desktop/Thesis/msc-joao-alves/results/predictions_mortality_LOIO.csv"
)

op1 = Path("C:/Users/João Alves/Desktop/Thesis/msc-joao-alves/results/")

op2 = Path("C:/Users/João Alves/Desktop/Thesis/msc-joao-alves/results/")

tageLODO = tage(pred_lodo, op1, LOO= "LODO")

#tageLOIO = tage(pred_loio, op2, LOO = "LOIO")

