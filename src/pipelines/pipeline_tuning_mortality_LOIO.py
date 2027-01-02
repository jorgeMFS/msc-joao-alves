# Imports
import pandas as pd

from clocks.training_data import center_data, clean_samples
from clocks.loio import loio_splits
from clocks.lodo import lodo_splits
from clocks.hyperparameter_tuning import clock_mortality_hyperparameters_LOIO

results = Path(__file__).resolve().parents[2] / "results"

data = Path(__file__).resolve().parents[2] / "data" / "raw"

# Load data
exprs = pd.read_csv(data / "Expression_data_absolute_rodents_Scaled.csv",
    index_col=0
)

sample_table = pd.read_csv(results / "table_Zenodo_complete.csv")

lodo_hyperparameters = pd.read_csv(results / "hyperparameters_mortality_LODO.csv")

# Prepare data
centered_sample_table, centered_exprs = center_data(sample_table, exprs)

train_samples, test_samples = clean_samples(centered_sample_table)

folds = loio_splits(test_samples, train_samples)
lodo_folds = lodo_splits(test_samples, train_samples)


nan_before = exprs.isna().mean().mean() * 100
nan_after = centered_exprs.isna().mean().mean() * 100
print(f"Proportion of NAs before centering: {nan_before} \nProportion of NAs after centering: {nan_after}")

# Run pipeline

df = clock_mortality_hyperparameters_LOIO(
    test_samples,
    centered_exprs,
    folds,
    results,
    lodo_folds,
    lodo_hyperparameters
)

