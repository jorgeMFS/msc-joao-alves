import numpy as np
import pandas as pd
import statsmodels.formula.api as smf
from pathlib import Path

def tage_LODO(prediction_table, output_path):

    values = {}
    groups = {}
    special_strains = ["Ames", "Snell", "GHRKO", "Little, Kl KO"]

    df = prediction_table.rename(columns={"Age.days": "Age"}).copy()

    df = df.dropna(
        subset=["Predicted_Expected_Hazard", "Age", "Tissue", "Family"]
    ).copy()

    df["Treated"] = pd.NA

    for row in range(len(df)):

        dataset = df["Source"].iloc[row]
        strain = df["Strain"].iloc[row]
        sex = df["Sex"].iloc[row]
        intervention = df["Intervention"].iloc[row]

        if df["Intervention"].iloc[row] == "Control":
            df["Treated"].iloc[row] = 0
        else:
            df["Treated"].iloc[row] = 1

        key = (dataset, strain, sex, intervention)

        groups[key] = []

    for key, _ in groups.items():

        dataset = key[0]
        strain = key[1]
        sex = key[2]
        intervention = key[3]

        group_df = df[
            (df["Source"] == dataset) &
            (df["Strain"] == strain) &
            (df["Sex"] == sex)]

        treated_df = group_df[group_Df["Intervention"] == intervention]
        control_df = group_df[group_Df["Intervention"] == "Control"]

        model = smf.ols(
            "Predicted_Expected_Hazard ~ Age + C(Tissue) + Treated",
            data=df
            ).fit()

        df["Adjusted_Predicted_Hazard"][key] = model.predict(df[key])
        df["tAge"][key] = model.params["Treated"]
        df["Lifespan_Effect"] = np.log(treated_df["Estimate.Lifespan.99.9th_percentile"].mean() / control_df["Estimate.Lifespan.99.9th_percentile"].mean())

        if key in groups and key != NA:
            groups[key].append(df["Adjusted_tAge"].iloc[row])
        else:
            groups[key] = [df["Adjusted_tAge"].iloc[row]]

    for key, items in groups.items():

        if key[2] not in special_strains:
            if key[3] == 1:
                values[key] = np.mean(items) - np.mean(groups[*key[:3],0])
        elif key[2] in special_strains and key[2] != "Kl KO":
            control_strain = f"{key[2]} control"
            values[key] = np.mean(items) - np.mean(groups[key[0], control_strain, key[2:4]])
        elif key[2] == "Kl KO":
            values[key] = np.mean(items) - np.mean(np.concatenate([
                                                groups[key[0], "129Sve", key[2:4]],
                                                groups[key[0], "C57BL", key[2:4]],
                                                groups[key[0], "6 mix", key[2:4]]
                                            ]))


    pd.Series(df).rename_axis(
        ["Dataset", "Strain", "Sex", "Treated"]
    ).to_csv(
        Path(output_path) / f"tage_LODO.csv",
        header=["Mean_Expected_Predicted_Hazard"]
    )
