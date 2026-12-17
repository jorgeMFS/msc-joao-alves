from sklearn.linear_model import ElasticNet
from sklearn.impute import SimpleImputer
from sklearn.model_selection import GridSearchCV, GroupKFold
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import Pipeline
from sklearn.base import BaseEstimator, TransformerMixin
from sklearn.exceptions import ConvergenceWarning
import pandas as pd
import numpy as np
from pathlib import Path
import time, os, warnings
os.environ["PYTHONWARNINGS"] = "ignore"


def clock_mortality_hyperparameters_LODO(sample_table, exprs, folds, output_path, selected_folds=None):

    warnings.filterwarnings("ignore", category=ConvergenceWarning)

    def did_not_converge(est, X, y):
        en = est.named_steps["estimator"]
        return float(en.n_iter_ >= en.max_iter)

    output_path = Path(output_path)

    output_file = output_path / "hyperparameters_mortality_LODO.csv"

    if output_file.exists():
        df = pd.read_csv(output_file)
    else:
        df = pd.DataFrame(columns=["Dataset", "Alpha", "L1 Ratio", "Non Converged", "Non Converged (Best)", "Failed Fits", "Refit Non Converged"])

    class GeneFilter(BaseEstimator, TransformerMixin):

        def fit(self, X, y=None):
            self.mask_ = X.notna().mean(axis=0) >= 0.2
            return self

        def transform(self, X):
            return X.loc[:, self.mask_]


    pipeline = Pipeline([
        ("gene_filter", GeneFilter()),
        ("imputer", SimpleImputer(strategy="median")),
        ("scaler", StandardScaler(with_mean=True, with_std=False)),
        ("estimator", ElasticNet())
        ])

    grid = {
        "estimator__alpha": np.logspace(-5, 2, 15),
        "estimator__l1_ratio": [0, 0.1, 0.25, 0.5, 0.75, 0.9, 1]
    }

    for dataset, fold in folds.items():

        start = time.time()

        if selected_folds is not None and dataset not in selected_folds:
            continue

        if dataset in df["Dataset"].values:
            continue

        train_idx = fold[0]

        groups_train = sample_table["Source"].iloc[train_idx]

        X_train = exprs[sample_table["Sample"].iloc[train_idx]].T

        y_train = sample_table["Expected_Hazard_centered"].iloc[train_idx]

        search = GridSearchCV(
            pipeline,
            grid,
            cv=GroupKFold(n_splits=5),
            scoring={"r2": "r2", "no_convergence": did_not_converge},
            refit="r2",
            n_jobs=int(os.environ.get("SLURM_CPUS_PER_TASK", 1))
        )

        search.fit(X_train, y_train, groups=groups_train)

        elapsed_time = time.time() - start

        splits = np.array([search.cv_results_[f"split{k}_test_no_convergence"] for k in range(5)])
        n_fails = int(np.isnan(splits).sum())
        n_no_convergence = int(np.nansum(splits))
        no_convergence_chosen = int(np.nansum(splits[:, search.best_index_]))
        en_final = search.best_estimator_.named_steps["estimator"]
        refit_no_convergence = int(en_final.n_iter_ >= en_final.max_iter)

        data = pd.DataFrame({
            "Dataset": [dataset],
            "Alpha": [search.best_params_["estimator__alpha"]],
            "L1 Ratio": [search.best_params_["estimator__l1_ratio"]],
            "Non Converged": [n_no_convergence],
            "Non Converged (Best)": [no_convergence_chosen],
            "Failed Fits": [n_fails],
            "Refit Non Converged": [refit_no_convergence]
        })

        df = pd.concat([df, data], ignore_index=True)

        df.to_csv(output_file, index=False, encoding="utf-8")

        print(f"Fold {dataset}: {elapsed_time:.2f} seconds")

    return df





def clock_mortality_hyperparameters_LOIO(sample_table, exprs, folds, output_path, lodo_folds, lodo_hyperparameters, selected_folds=None):

    warnings.filterwarnings("ignore", category=ConvergenceWarning)

    def did_not_converge(est, X, y):
        en = est.named_steps["estimator"]
        return float(en.n_iter_ >= en.max_iter)

    output_path = Path(output_path)

    output_file = output_path / "hyperparameters_mortality_LOIO.csv"

    if output_file.exists():
        df = pd.read_csv(output_file)
    else:
        df = pd.DataFrame(columns=["Dataset", "Family", "Alpha", "L1 Ratio", "Non Converged", "Non Converged (Best)", "Failed Fits", "Refit Non Converged"])

    class GeneFilter(BaseEstimator, TransformerMixin):

        def fit(self, X, y=None):
            self.mask_ = X.notna().mean(axis=0) >= 0.2
            return self

        def transform(self, X):
            return X.loc[:, self.mask_]


    pipeline = Pipeline([
        ("gene_filter", GeneFilter()),
        ("imputer", SimpleImputer(strategy="median")),
        ("scaler", StandardScaler(with_mean=True, with_std=False)),
        ("estimator", ElasticNet())
        ])

    grid = {
        "estimator__alpha": np.logspace(-5, 2, 15),
        "estimator__l1_ratio": [0, 0.1, 0.25, 0.5, 0.75, 0.9, 1]
    }

    for (dataset, family), fold in folds.items():

        if selected_folds is not None and dataset not in selected_folds:
            continue

        if ((df["Dataset"] == dataset) & (df["Family"] == family)).any():
            continue

        start = time.time()

        train_idx = fold[0]

        lodo_train_idx = lodo_folds[dataset][0]

        if np.array_equal(np.sort(train_idx), np.sort(lodo_train_idx)):

            hp = lodo_hyperparameters[
                lodo_hyperparameters["Dataset"] == dataset
            ].iloc[0]

            data = pd.DataFrame({
                "Dataset": [dataset],
                "Family": [family],
                "Alpha": [hp["Alpha"]],
                "L1 Ratio": [hp["L1 Ratio"]],
                "Non Converged": [np.nan],
                "Non Converged (Best)": [np.nan],
                "Failed Fits": [np.nan],
                "Refit Non Converged": [np.nan]
            })

            df = pd.concat([df, data], ignore_index=True)
            df.to_csv(output_file, index=False, encoding="utf-8")

            continue

        groups_train = sample_table["Source"].iloc[train_idx]

        X_train = exprs[sample_table["Sample"].iloc[train_idx]].T

        y_train = sample_table["Expected_Hazard_centered"].iloc[train_idx]

        search = GridSearchCV(
            pipeline,
            grid,
            cv=GroupKFold(n_splits=5),
            scoring={"r2": "r2", "no_convergence": did_not_converge},
            refit="r2",
            n_jobs=int(os.environ.get("SLURM_CPUS_PER_TASK", 1))
        )

        search.fit(X_train, y_train, groups=groups_train)

        cv_results = pd.DataFrame(search.cv_results_)

        cv_results["Dataset"] = dataset
        cv_results["Family"] = family

        cv_results.to_csv(
            output_path / f"cv_results_LOIO_{dataset}_{family}.csv",
            index=False,
            encoding="utf-8"
        )

        elapsed_time = time.time() - start

        splits = np.array([search.cv_results_[f"split{k}_test_no_convergence"] for k in range(5)])
        n_fails = int(np.isnan(splits).sum())
        n_no_convergence = int(np.nansum(splits))
        no_convergence_chosen = int(np.nansum(splits[:, search.best_index_]))
        en_final = search.best_estimator_.named_steps["estimator"]
        refit_no_convergence = int(en_final.n_iter_ >= en_final.max_iter)

        data = pd.DataFrame({
                "Dataset": [dataset],
                "Family": [family],
                "Alpha": [search.best_params_["estimator__alpha"]],
                "L1 Ratio": [search.best_params_["estimator__l1_ratio"]],
                "Non Converged": [n_no_convergence],
                "Non Converged (Best)": [no_convergence_chosen],
                "Failed Fits": [n_fails],
                "Refit Non Converged": [refit_no_convergence]
            })

        df = pd.concat([df, data], ignore_index=True)

        df.to_csv(output_file, index=False, encoding="utf-8")

        print(f"Fold {dataset} - {family}: {elapsed_time:.2f} seconds")

    return df







def clock_chronoage_hyperparameters_LODO(sample_table, exprs, folds, output_path, selected_folds=None):

    warnings.filterwarnings("ignore", category=ConvergenceWarning)

    def did_not_converge(est, X, y):
        en = est.named_steps["estimator"]
        return float(en.n_iter_ >= en.max_iter)

    output_path = Path(output_path)

    output_file = output_path / "hyperparameters_chronoage_LODO.csv"

    if output_file.exists():
        df = pd.read_csv(output_file)
    else:
        df = pd.DataFrame(columns=["Dataset", "Alpha", "L1 Ratio", "Non Converged", "Non Converged (Best)", "Failed Fits", "Refit Non Converged"])

    class GeneFilter(BaseEstimator, TransformerMixin):

        def fit(self, X, y=None):
            self.mask_ = X.notna().mean(axis=0) >= 0.2
            return self

        def transform(self, X):
            return X.loc[:, self.mask_]


    pipeline = Pipeline([
        ("gene_filter", GeneFilter()),
        ("imputer", SimpleImputer(strategy="median")),
        ("scaler", StandardScaler(with_mean=True, with_std=False)),
        ("estimator", ElasticNet())
        ])

    grid = {
        "estimator__alpha": np.logspace(-5, 2, 15),
        "estimator__l1_ratio": [0, 0.1, 0.25, 0.5, 0.75, 0.9, 1]
    }

    for dataset, fold in folds.items():

        start = time.time()

        if selected_folds is not None and dataset not in selected_folds:
            continue

        if dataset in df["Dataset"].values:
            continue

        train_idx = fold[0]

        groups_train = sample_table["Source"].iloc[train_idx]

        X_train = exprs[sample_table["Sample"].iloc[train_idx]].T

        y_train = sample_table["Age_centered"].iloc[train_idx]

        search = GridSearchCV(
            pipeline,
            grid,
            cv=GroupKFold(n_splits=5),
            scoring={"r2": "r2", "no_convergence": did_not_converge},
            refit="r2",
            n_jobs=int(os.environ.get("SLURM_CPUS_PER_TASK", 1))
        )

        search.fit(X_train, y_train, groups=groups_train)

        elapsed_time = time.time() - start

        splits = np.array([search.cv_results_[f"split{k}_test_no_convergence"] for k in range(5)])
        n_fails = int(np.isnan(splits).sum())
        n_no_convergence = int(np.nansum(splits))
        no_convergence_chosen = int(np.nansum(splits[:, search.best_index_]))
        en_final = search.best_estimator_.named_steps["estimator"]
        refit_no_convergence = int(en_final.n_iter_ >= en_final.max_iter)

        data = pd.DataFrame({
            "Dataset": [dataset],
            "Alpha": [search.best_params_["estimator__alpha"]],
            "L1 Ratio": [search.best_params_["estimator__l1_ratio"]],
            "Non Converged": [n_no_convergence],
            "Non Converged (Best)": [no_convergence_chosen],
            "Failed Fits": [n_fails],
            "Refit Non Converged": [refit_no_convergence]
        })

        df = pd.concat([df, data], ignore_index=True)

        df.to_csv(output_file, index=False, encoding="utf-8")

        print(f"Fold {dataset}: {elapsed_time:.2f} seconds")

    return df
