# Imports
import pandas as pd

from clocks.training_data import center_data, clean_samples
from clocks.loio import loio_splits
from clocks.lodo import lodo_splits
from clocks.hyperparameter_tuning import clock_chronoage_hyperparameters_LODO


# Load data
exprs = pd.read_csv(
    "/data/home/joao.alves21/storage/data/Expression_data_absolute_rodents_Scaled.csv",
    index_col=0
)

sample_table = pd.read_csv(
    "/data/home/joao.alves21/storage/data/table_Zenodo_complete.csv"
)

# Prepare data
centered_sample_table, centered_exprs = center_data(sample_table, exprs)

train_samples, test_samples = clean_samples(centered_sample_table)

folds = loio_splits(test_samples, train_samples)
lodo_folds = lodo_splits(test_samples, train_samples)



df = clock_chronoage_hyperparameters_LODO(
    test_samples,
    centered_exprs,
    folds,
    "/data/home/joao.alves21/storage/results",
)

