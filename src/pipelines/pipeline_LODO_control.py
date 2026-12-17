import pandas as pd

from clocks.training_data import center_data, clean_samples
from clocks.lodo_mortality_control import lodo_control_mortality
from clocks.lodo import lodo_splits
from clocks.loio import loio_splits


# Load data
exprs = pd.read_csv(
    "/data/home/joao.alves21/storage/data/Expression_data_absolute_rodents_Scaled.csv",
    index_col=0
)

sample_table = pd.read_csv(
    "/data/home/joao.alves21/storage/data/table_Zenodo_complete.csv"
)

hyperparameters = pd.read_csv("/data/home/joao.alves21/storage/results/hyperparameters_mortality_LODO.csv")

centered_sample_table, centered_exprs = center_data(sample_table, exprs)

train_samples, test_samples = clean_samples(centered_sample_table)

lodo =  lodo_splits(test_samples, train_samples)
loio = loio_splits(test_samples, train_samples)

predictions = lodo_control_mortality(
    test_samples,
    centered_exprs,
    lodo,
    loio,
    hyperparameters,
    "/data/home/joao.alves21/storage/results",
)

