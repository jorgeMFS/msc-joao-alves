from sklearn.linear_model import ElasticNet
from sklearn.impute import SimpleImputer
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import Pipeline
from sklearn.base import BaseEstimator, TransformerMixin
from sklearn.exceptions import ConvergenceWarning
from pathlib import Path
import pandas as pd
import numpy as np
import warnings


def transcriptomic_clock_mortality_LODO(sample_table, exprs, folds, hyperparameters, output_path):

    output_path = Path(output_path)

    non_convergence = {}

    predictions = sample_table.copy()
    predictions["Predicted_Expected_Hazard"] = pd.NA

    class GeneFilter(BaseEstimator, TransformerMixin):

        def fit(self, X, y=None):
            self.mask_ = X.notna().mean(axis=0) >= 0.2
            return self

        def transform(self, X):
            return X.loc[:, self.mask_]

    for dataset, fold in folds.items():

        hp_fold = hyperparameters[hyperparameters["Dataset"]==dataset]
        alpha = hp_fold["Alpha"].iloc[0]
        l1_ratio = hp_fold["L1 Ratio"].iloc[0]

        pipeline = Pipeline([
            ("gene_filter", GeneFilter()),
            ("imputer", SimpleImputer(strategy="median")),
            ("scaler", StandardScaler(with_mean=True, with_std=False)),
            ("estimator", ElasticNet(alpha=alpha, l1_ratio = l1_ratio))
            ])

        train_idx = fold[0]
        test_idx = fold[1]

        X_train = exprs[predictions["Sample"].iloc[train_idx]].T
        X_test = exprs[predictions["Sample"].iloc[test_idx]].T

        y_train = predictions["Expected_Hazard_centered"].iloc[train_idx]

        with warnings.catch_warnings(record=True) as caught_warnings:
            warnings.simplefilter("always", ConvergenceWarning)

            pipeline.fit(X_train, y_train)

        non_convergence[dataset] = sum(
            issubclass(w.category, ConvergenceWarning)
            for w in caught_warnings
        )

        y_pred = pipeline.predict(X_test)

        predictions.loc[
            predictions.index[test_idx],
            "Predicted_Expected_Hazard"
        ] = y_pred
        

    predictions.to_csv(output_path / "predictions_mortality_LODO.csv", index=False, encoding = "utf-8")

    pd.DataFrame(
        non_convergence.items(), columns=["Dataset", "Non_converged"]).to_csv(
        output_path / "non_convergence_LODO.csv",
        index=False
    )

    return predictions






def transcriptomic_clock_mortality_LOIO(sample_table, exprs, folds, hyperparameters, output_path):

    output_path = Path(output_path)

    non_convergence = {}

    all_predictions = []

    class GeneFilter(BaseEstimator, TransformerMixin):

        def fit(self, X, y=None):
            self.mask_ = X.notna().mean(axis=0) >= 0.2
            return self

        def transform(self, X):
            return X.loc[:, self.mask_]

    for (dataset, family), fold in folds.items():

        hp_fold = hyperparameters[(hyperparameters["Dataset"] == dataset) & (hyperparameters["Family"] == family)]
        alpha = hp_fold["Alpha"].iloc[0]
        l1_ratio = hp_fold["L1 Ratio"].iloc[0]

        pipeline = Pipeline([
            ("gene_filter", GeneFilter()),
            ("imputer", SimpleImputer(strategy="median")),
            ("scaler", StandardScaler(with_mean=True, with_std=False)),
            ("estimator", ElasticNet(alpha=alpha, l1_ratio = l1_ratio))
            ])

        train_idx = fold[0]
        test_idx = fold[1]

        X_train = exprs[sample_table["Sample"].iloc[train_idx]].T
        X_test = exprs[sample_table["Sample"].iloc[test_idx]].T

        y_train = sample_table["Expected_Hazard_centered"].iloc[train_idx]

        with warnings.catch_warnings(record=True) as caught_warnings:
            warnings.simplefilter("always", ConvergenceWarning)

            pipeline.fit(X_train, y_train)

        non_convergence[(dataset, family)] = sum(
            issubclass(w.category, ConvergenceWarning)
            for w in caught_warnings
        )

        y_pred = pipeline.predict(X_test)

        fold_predictions = sample_table.iloc[test_idx].copy()
        fold_predictions["LOIO_Dataset"] = dataset
        fold_predictions["LOIO_Family"] = family
        fold_predictions["Predicted_Expected_Hazard"] = y_pred
        all_predictions.append(fold_predictions)

    predictions = pd.concat(all_predictions, ignore_index=True)

    predictions.to_csv(output_path / "predictions_mortality_LOIO.csv", index=False, encoding = "utf-8")

    pd.DataFrame([
    {"Dataset": dataset,
     "Family": family,
     "Non_converged": count
    }
    for (dataset, family), count in non_convergence.items()]).to_csv(
    output_path / "non_convergence_LOIO.csv",
    index=False
    )

    return predictions












def transcriptomic_clock_chronological_LODO(sample_table, exprs, folds, hyperparameters, output_path):

    output_path = Path(output_path)

    non_convergence = {}

    predictions = sample_table.copy()
    predictions["Predicted_Age"] = pd.NA

    class GeneFilter(BaseEstimator, TransformerMixin):

        def fit(self, X, y=None):
            self.mask_ = X.notna().mean(axis=0) >= 0.2
            return self

        def transform(self, X):
            return X.loc[:, self.mask_]

    for dataset, fold in folds.items():

        hp_fold = hyperparameters[hyperparameters["Dataset"]==dataset]
        alpha = hp_fold["Alpha"].iloc[0]
        l1_ratio = hp_fold["L1 Ratio"].iloc[0]

        pipeline = Pipeline([
            ("gene_filter", GeneFilter()),
            ("imputer", SimpleImputer(strategy="median")),
            ("scaler", StandardScaler(with_mean=True, with_std=False)),
            ("estimator", ElasticNet(alpha=alpha, l1_ratio = l1_ratio))
            ])

        train_idx = fold[0]
        test_idx = fold[1]

        X_train = exprs[predictions["Sample"].iloc[train_idx]].T
        X_test = exprs[predictions["Sample"].iloc[test_idx]].T

        y_train = predictions["Age_centered"].iloc[train_idx]

        with warnings.catch_warnings(record=True) as caught_warnings:
            warnings.simplefilter("always", ConvergenceWarning)

            pipeline.fit(X_train, y_train)

        non_convergence[dataset] = sum(
            issubclass(w.category, ConvergenceWarning)
            for w in caught_warnings
        )

        y_pred = pipeline.predict(X_test)

        predictions.loc[
            predictions.index[test_idx],
            "Predicted_Age"
        ] = y_pred
        

    predictions.to_csv(output_path / "predictions_age_LODO.csv", index=False, encoding = "utf-8")

    pd.DataFrame(
        non_convergence.items(), columns=["Dataset", "Non_converged"]).to_csv(
        output_path / "non_convergence_chronological_LODO.csv",
        index=False
    )

    return predictions
