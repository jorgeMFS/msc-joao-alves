
import numpy as np
import pandas as pd
import statsmodels.formula.api as smf
from pathlib import Path


def tage_LODO(prediction_table, output_path):

    values = []

    special_strain_dict = {
        "Ames": "Ames control",
        "Snell": "Snell, control",
        "GHRKO": "GHRKO, control",
        "Little": "Little, control",
        "Kl KO": "129Sve/C57BL/6 mix"
    }

    df = prediction_table.rename(
        columns={"Age.days": "Age"}
    ).copy()

    df = df.dropna(
        subset=[
            "Predicted_Expected_Hazard",
            "Age",
            "Tissue",
            "Family"
        ]
    ).copy()

    mask = ~(
        (df["Intervention"] == "HF") &
        (df["Source"] == "PMID 34666007") &
        (df["Strain"].isin([
            "BXD63", "BXD27", "BXD43",
            "BXD65", "BXD77", "BXD84"
        ]))
    )

    df = df[mask].copy()

    df.loc[
        (df["Source"] == "GSE149029") &
        (df["Intervention"] == "Control"),
        "Age"
    ] = 1092

    df["Treated"] = (df["Intervention"] != "Control").astype(int)

    groups = df.loc[
        df["Treated"] == 1,
        ["Source", "Strain", "Sex", "Intervention"]
    ].drop_duplicates()

    for row in groups.itertuples(index=False):

        dataset = row.Source
        strain = row.Strain
        sex = row.Sex
        intervention = row.Intervention

        if strain in special_strain_dict:

            group_df = df[
                (df["Source"] == dataset) &
                (df["Sex"] == sex) &
                (
                    (
                        (df["Strain"] == strain) &
                        (df["Intervention"] == intervention)
                    ) |
                    (
                        (df["Strain"] == special_strain_dict[strain]) &
                        (df["Intervention"] == "Control")
                    )
                )
            ].copy()

        else:

            group_df = df[
                (df["Source"] == dataset) &
                (df["Strain"] == strain) &
                (df["Sex"] == sex) &
                (
                    (df["Intervention"] == intervention) |
                    (df["Intervention"] == "Control")
                )
            ].copy()

        treated_df = group_df[
            group_df["Intervention"] == intervention
        ].copy()

        control_df = group_df[
            group_df["Intervention"] == "Control"
        ].copy()

        if treated_df.empty or control_df.empty:
            continue

        model = smf.ols(
            "Predicted_Expected_Hazard ~ Age + C(Tissue) + Treated",
            data=group_df
        ).fit()

        adjusted_hazard = model.predict(treated_df)

        t_age = model.params["Treated"]

        lifespan_effect = np.log(
            treated_df["Estimate.Lifespan.99.9th_percentile"].mean() /
            control_df["Estimate.Lifespan.99.9th_percentile"].mean()
        )

        for (_, sample), prediction in zip(
            treated_df.iterrows(),
            adjusted_hazard
        ):

            values.append({
                "Dataset": dataset,
                "Strain": strain,
                "Sex": sex,
                "Intervention": intervention,
                "Age": sample["Age"],
                "Tissue": sample["Tissue"],
                "Adjusted_Predicted_Hazard": prediction,
                "tAge": t_age,
                "Lifespan_Effect": lifespan_effect
            })

    values = pd.DataFrame(values)

    values = values.groupby(
        ["Dataset", "Strain", "Sex", "Intervention", "Age"],
        as_index=False
    ).agg({
        "Adjusted_Predicted_Hazard": "first",
        "tAge": "first",
        "Lifespan_Effect": "first"
    })

    values.to_csv(
        Path(output_path) / "tAge_LODO.csv",
        index=False
    )

