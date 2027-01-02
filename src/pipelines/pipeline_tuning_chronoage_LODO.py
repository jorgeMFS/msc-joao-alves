# Imports
import pandas as pd

from clocks.training_data import center_data_chronological, clean_samples_chronological
from clocks.lodo import lodo_splits
from clocks.hyperparameter_tuning import clock_chronoage_hyperparameters_LODO

results = Path(__file__).resolve().parents[2] / "results"

data = Path(__file__).resolve().parents[2] / "data" / "raw"

# Load data
exprs = pd.read_csv(data / "Expression_data_absolute_rodents_Scaled.csv",
    index_col=0
)

sample_table = pd.read_csv(results / "table_Zenodo_complete.csv")

# Prepare data
centered_sample_table, centered_exprs = center_data_chronological(sample_table, exprs)

train_samples, test_samples = clean_samples_chronological(centered_sample_table)

folds = lodo_splits(test_samples, train_samples)



df = clock_chronoage_hyperparameters_LODO(
    test_samples,
    centered_exprs,
    folds,
    results,
)

