import time
import numpy as np, pandas as pd
from sklearn.base import BaseEstimator, TransformerMixin
from sklearn.impute import SimpleImputer
from sklearn.linear_model import ElasticNet, Ridge
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler
from clocks.lodo import lodo_splits
from clocks.training_data import center_data, clean_samples

DATA = "/projects/F202608830CPCAA0/data/"

class GeneFilter(BaseEstimator, TransformerMixin):
    def fit(self, X, y=None):
        self.mask_ = X.notna().mean(axis=0) >= 0.2
        return self
    def transform(self, X):
        return X.loc[:, self.mask_]

def pipe(est):
    return Pipeline([("gene_filter", GeneFilter()), ("imputer", SimpleImputer(strategy="median")),
                     ("scaler", StandardScaler(with_std=False)), ("estimator", est)])

exprs = pd.read_csv(f"{DATA}Expression_data_absolute_rodents_Scaled.csv", index_col=0)
table = pd.read_csv(f"{DATA}table_Zenodo_complete.csv")
table_c, exprs_c = center_data(table, exprs)
train, test = clean_samples(table_c)

splits = lodo_splits(test, train)

results = []

for FOLD, (i_tr, i_te) in splits.items():
    X_tr = exprs_c[test["Sample"].iloc[i_tr]].T
    y_tr = test["Expected_Hazard_centered"].iloc[i_tr]
    X_te = exprs_c[test["Sample"].iloc[i_te]].T

    t = time.time()
    en = pipe(ElasticNet(alpha=0.1, l1_ratio=0)).fit(X_tr, y_tr)
    t_en = time.time() - t

    t = time.time()
    rg = pipe(Ridge(alpha=0.1 * len(y_tr))).fit(X_tr, y_tr)
    t_rg = time.time() - t

    p_en, p_rg = en.predict(X_te), rg.predict(X_te)
    e = en.named_steps["estimator"]

    print(f"\nFold {FOLD}: {len(y_tr)} train, {len(p_en)} test")
    print(f"ElasticNet {e.n_iter_} of {e.max_iter} iterations, {t_en:.0f} s | Ridge {t_rg:.0f} s")
    print(f"Correlation {np.corrcoef(p_en, p_rg)[0, 1]:.5f}")
    print(f"Greatest Difference {np.abs(p_en - p_rg).max():.4f} | Ridge's Standard Deviation {p_rg.std():.4f}")

    results.append({
        "Fold": FOLD,
        "N_train": len(y_tr),
        "N_test": len(p_en),
        "ElasticNet_iterations": e.n_iter_,
        "ElasticNet_max_iterations": e.max_iter,
        "ElasticNet_time": t_en,
        "Ridge_time": t_rg,
        "Prediction_correlation": np.corrcoef(p_en, p_rg)[0, 1],
        "Greatest_difference": np.abs(p_en - p_rg).max(),
        "Ridge_prediction_std": p_rg.std()
    })

results = pd.DataFrame(results)
results.to_csv(f"{DATA}ridge_vs_elasticnet.csv", index=False)