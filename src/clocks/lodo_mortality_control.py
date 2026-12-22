
from sklearn.exceptions import ConvergenceWarning
import numpy as np
from sklearn.linear_model import ElasticNet
from sklearn.impute import SimpleImputer
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import Pipeline
from sklearn.base import BaseEstimator, TransformerMixin
from pathlib import Path
import pandas as pd
import warnings


def lodo_control_mortality(sample_table, exprs, lodo_splits, loio_splits, hyperparameters, output_path):

    output_path = Path(output_path)

    class GeneFilter(BaseEstimator, TransformerMixin):

        def fit(self, X, y=None):
            self.mask_ = X.notna().mean(axis=0) >= 0.2
            return self

        def transform(self, X):
            return X.loc[:, self.mask_]

    n_lost = {}
    additional_info = {"Dataset": [], "Family": [], "n_lost": []}

    for (dataset, family), (loio_train, loio_test) in loio_splits.items():
        lodo_train, lodo_test = lodo_splits[dataset]
        n_lost[(dataset, family)] = len(lodo_train) - len(loio_train)

        additional_info["Dataset"].append(dataset)
        additional_info["Family"].append(family)
        additional_info["n_lost"].append(n_lost[(dataset, family)])

    predictions_list = []
    non_convergence = []

    cached_predictions = {}

    for seed in range(10):
        rng = np.random.default_rng(seed)

        for (dataset, family), (loio_train, loio_test) in loio_splits.items():

            lodo_train, lodo_test = lodo_splits[dataset]

            eligible = np.intersect1d(lodo_train, loio_train)

            eligible = eligible[
                sample_table.iloc[eligible]["Intervention"].to_numpy() != "Control"
            ]

            remove_idx = rng.choice(
                eligible,
                size=n_lost[(dataset, family)],
                replace=False
            )

            train_control = lodo_train[
                ~np.isin(lodo_train, remove_idx)
            ]

            if n_lost[(dataset, family)] == 0 and (dataset, family) in cached_predictions:

                y_pred = cached_predictions[(dataset, family)]

            else:

                hp_fold = hyperparameters[
                    hyperparameters["Dataset"] == dataset
                ]

                alpha = hp_fold["Alpha"].iloc[0]
                l1_ratio = hp_fold["L1 Ratio"].iloc[0]

                pipeline = Pipeline([
                    ("gene_filter", GeneFilter()),
                    ("imputer", SimpleImputer(strategy="median")),
                    ("scaler", StandardScaler(with_mean=True, with_std=False)),
                    ("estimator", ElasticNet(alpha=alpha, l1_ratio=l1_ratio))
                ])

                X_train = exprs[sample_table["Sample"].iloc[train_control]].T
                X_test = exprs[sample_table["Sample"].iloc[loio_test]].T

                y_train = sample_table["Expected_Hazard_centered"].iloc[train_control]

                with warnings.catch_warnings(record=True) as caught_warnings:
                    warnings.simplefilter("always", ConvergenceWarning)

                    pipeline.fit(X_train, y_train)

                n_non_converged = sum(
                    issubclass(w.category, ConvergenceWarning)
                    for w in caught_warnings
                )

                non_convergence.append({
                    "Dataset": dataset,
                    "Family": family,
                    "Repetition": seed,
                    "Non_converged": n_non_converged
                })

                y_pred = pipeline.predict(X_test)

                if n_lost[(dataset, family)] == 0:
                    cached_predictions[(dataset, family)] = y_pred.copy()

            fold_predictions = sample_table.iloc[loio_test].copy()

            fold_predictions["LOIO_Dataset"] = dataset
            fold_predictions["LOIO_Family"] = family
            fold_predictions["Repetition"] = seed
            fold_predictions["Predicted_Expected_Hazard"] = y_pred
            

            predictions_list.append(fold_predictions)

    predictions = pd.concat(predictions_list, ignore_index=True)

    predictions.to_csv(
        output_path / "predictions_mortality_LODO_control.csv",
        index=False,
        encoding="utf-8"
    )

    pd.DataFrame(non_convergence).to_csv(
        output_path / "non_convergence_LODO_control.csv",
        index=False
    )

    pd.DataFrame(additional_info).to_csv(
        output_path / "additional_info_mortality_LODO_control.csv",
        index=False,
        encoding="utf-8"
    )

    return predictions