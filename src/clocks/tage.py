import numpy as np
import pandas as pd
import statsmodels.formula.api as smf
from pathlib import Path

def tage(prediction_table, output_path, LOO="LODO"):

    values = {}
    groups = {}

    df = prediction_table.rename(columns={"Age.days": "Age"}).copy()

    df = df.dropna(
        subset=["Predicted_Expected_Hazard", "Age", "Tissue", "Family"]
    ).copy()

    model = smf.ols(
        "Predicted_Expected_Hazard ~ C(Family) + Age + C(Tissue)",
        data=df
    ).fit()

    df_pred = df.copy()
    df_pred["Age"] = df["Age"].mean()
    df_pred["Tissue"] = df["Tissue"].mode()[0]

    df_pred["Adjusted_tAge"] = model.predict(df_pred)

    for row in range(len(df_pred)):

        dataset = df_pred["Source"].iloc[row]
        strain = df_pred["Strain"].iloc[row]
        sex = df_pred["Sex"].iloc[row]

        key = (dataset, strain, sex)

        if key in groups:
            groups[key].append(df_pred["Adjusted_tAge"].iloc[row])
        else:
            groups[key] = [df_pred["Adjusted_tAge"].iloc[row]]

    for key, items in groups.items():
        values[key] = np.mean(items)

    pd.Series(values).rename_axis(
        ["Dataset", "Strain", "Sex"]
    ).to_csv(
        Path(output_path) / f"tage_{LOO}.csv",
        header=["Mean_Expected_Predicted_Hazard"]
    )

    return model