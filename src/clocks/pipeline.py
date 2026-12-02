# Imports
import pandas as pd

from clocks.training_data import center_data, clean_samples
from clocks.lodo import lodo_splits
from clocks.hyperparameter_tuning import clock_mortality_hyperparameters_LODO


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

folds = lodo_splits(test_samples, train_samples)

nan_before = exprs.isna().mean().mean() * 100
nan_after = centered_exprs.isna().mean().mean() * 100
print(f"Proportion of NAs before centering: {nan_before} \nProportion of NAs after centering: {nan_after}")

# Run pipeline
sel_folds = ["GSE108379", "GSE101657"]

df = clock_mortality_hyperparameters_LODO(
    test_samples,
    centered_exprs,
    folds,
    "/data/home/joao.alves21/storage/results",
    sel_folds
)

