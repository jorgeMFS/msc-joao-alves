
import numpy as np
import pandas as pd
import statsmodels.formula.api as smf
from pathlib import Path

path = Path(__file__).resolve().parents[2]


def tage_LODO(prediction_table, output_path):

    # Lifespan comes from table_Zenodo_complete.csv and not from the prediction file, so that
    # predictions made before a metadata fix (the GSE149029 controls) give the same result.
    lifespan_table = pd.read_csv(path / "results" / "table_Zenodo_complete.csv", usecols=["Sample", "Estimate.Lifespan.99.9th_percentile"])
    prediction_table = prediction_table.drop(columns="Estimate.Lifespan.99.9th_percentile").merge(lifespan_table, on="Sample", how="left")

    values = []

    special_strain_dict = {
        "Ames": "Ames control",
        "Snell": "Snell control",
        "GHRKO": "GHRKO control",
        "Little": "Little control",
        "Klotho deficiency": "129Sve/C57BL/6 mix"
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
        (df["Family"] == "HF") &
        (df["Source"] == "PMID 34666007") &
        (df["Strain"].isin([
            "BXD63", "BXD27", "BXD43",
            "BXD65", "BXD77", "BXD84", "BXD48"
        ]))
    )

    df = df[mask].copy()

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
                "Family": treated_df["Family"].iloc[0],
                "Tissue": sample["Tissue"],
                "n_treated": len(treated_df),
                "n_ctrl": len(control_df),
                "tAge": t_age,
                "Lifespan_Effect": lifespan_effect
            })

    values = pd.DataFrame(values)
    values = values.drop_duplicates(
    subset=["Dataset", "Strain", "Sex", "Intervention"]
)
    
    family_mean = values.groupby("Family", as_index=False).agg(
        n_groups=("tAge", "size"), tAge=("tAge", "mean"), Lifespan_Effect=("Lifespan_Effect", "mean"))
    
    values.to_csv(
        Path(output_path) / "tage_LODO.csv",
        index=False
    )

    family_mean.to_csv(
        Path(output_path) / "family_mean_LODO.csv",
        index=False
    )







def tage_LOIO(prediction_table, output_path):

    # Lifespan comes from table_Zenodo_complete.csv and not from the prediction file, so that
    # predictions made before a metadata fix (the GSE149029 controls) give the same result.
    lifespan_table = pd.read_csv(path / "results" / "table_Zenodo_complete.csv", usecols=["Sample", "Estimate.Lifespan.99.9th_percentile"])
    prediction_table = prediction_table.drop(columns="Estimate.Lifespan.99.9th_percentile").merge(lifespan_table, on="Sample", how="left")

    values = []

    special_strain_dict = {
        "Ames": "Ames control",
        "Snell": "Snell control",
        "GHRKO": "GHRKO control",
        "Little": "Little control",
        "Klotho deficiency": "129Sve/C57BL/6 mix"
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
        (df["Family"] == "HF") &
        (df["Source"] == "PMID 34666007") &
        (df["Strain"].isin([
            "BXD63", "BXD27", "BXD43",
            "BXD65", "BXD77", "BXD84", "BXD48"
        ]))
    )

    df = df[mask].copy()

    df["Treated"] = (df["Intervention"] != "Control").astype(int)

    for (dataset, family), pair_df in df.groupby(
        ["LOIO_Dataset", "LOIO_Family"]):


        groups = pair_df.loc[
            pair_df["Treated"] == 1,
            ["Source", "Strain", "Sex", "Intervention"]
        ].drop_duplicates()

        for row in groups.itertuples(index=False):

            dataset = row.Source
            strain = row.Strain
            sex = row.Sex
            intervention = row.Intervention

            if strain in special_strain_dict:

                group_df = pair_df[
                    (pair_df["Source"] == dataset) &
                    (pair_df["Sex"] == sex) &
                    (
                        (
                            (pair_df["Strain"] == strain) &
                            (pair_df["Intervention"] == intervention)
                        ) |
                        (
                            (pair_df["Strain"] == special_strain_dict[strain]) &
                            (pair_df["Intervention"] == "Control")
                        )
                    )
                ].copy()

            else:

                group_df = pair_df[
                    (pair_df["Source"] == dataset) &
                    (pair_df["Strain"] == strain) &
                    (pair_df["Sex"] == sex) &
                    (
                        (pair_df["Intervention"] == intervention) |
                        (pair_df["Intervention"] == "Control")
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
                    "Family": treated_df["Family"].iloc[0],
                    "Tissue": sample["Tissue"],
                    "n_treated": len(treated_df),
                    "n_ctrl": len(control_df),
                    "tAge": t_age,
                    "Lifespan_Effect": lifespan_effect
                })

    values = pd.DataFrame(values)
    values = values.drop_duplicates(
    subset=["Dataset", "Strain", "Sex", "Intervention"]
)

    family_mean = values.groupby("Family", as_index=False).agg(
        n_groups=("tAge", "size"), tAge=("tAge", "mean"), Lifespan_Effect=("Lifespan_Effect", "mean"))

    values.to_csv(
        Path(output_path) / "tage_LOIO.csv",
        index=False
    )

    family_mean.to_csv(
        Path(output_path) / "family_mean_LOIO.csv",
        index=False
    )


def tage_LODO_chronoage(prediction_table, output_path):

    # Chronological clock, as in the preregistration: same groups, same model and same
    # aggregation as tage_LODO, applied to Predicted_Age instead of Predicted_Expected_Hazard.

    # Lifespan comes from table_Zenodo_complete.csv and not from the prediction file, so that
    # predictions made before a metadata fix (the GSE149029 controls) give the same result.
    lifespan_table = pd.read_csv(path / "results" / "table_Zenodo_complete.csv", usecols=["Sample", "Estimate.Lifespan.99.9th_percentile"])
    prediction_table = prediction_table.drop(columns="Estimate.Lifespan.99.9th_percentile").merge(lifespan_table, on="Sample", how="left")

    values = []

    special_strain_dict = {
        "Ames": "Ames control",
        "Snell": "Snell control",
        "GHRKO": "GHRKO control",
        "Little": "Little control",
        "Klotho deficiency": "129Sve/C57BL/6 mix"
    }

    df = prediction_table.rename(
        columns={"Age.days": "Age"}
    ).copy()

    df = df.dropna(
        subset=[
            "Predicted_Age",
            "Age",
            "Tissue",
            "Family"
        ]
    ).copy()

    mask = ~(
        (df["Family"] == "HF") &
        (df["Source"] == "PMID 34666007") &
        (df["Strain"].isin([
            "BXD63", "BXD27", "BXD43",
            "BXD65", "BXD77", "BXD84", "BXD48"
        ]))
    )

    df = df[mask].copy()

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
            "Predicted_Age ~ Age + C(Tissue) + Treated",
            data=group_df
        ).fit()

        adjusted_age = model.predict(treated_df)

        t_age = model.params["Treated"]

        lifespan_effect = np.log(
            treated_df["Estimate.Lifespan.99.9th_percentile"].mean() /
            control_df["Estimate.Lifespan.99.9th_percentile"].mean()
        )

        for (_, sample), prediction in zip(
            treated_df.iterrows(),
            adjusted_age
        ):

            values.append({
                "Dataset": dataset,
                "Strain": strain,
                "Sex": sex,
                "Intervention": intervention,
                "Family": treated_df["Family"].iloc[0],
                "Tissue": sample["Tissue"],
                "n_treated": len(treated_df),
                "n_ctrl": len(control_df),
                "tAge": t_age,
                "Lifespan_Effect": lifespan_effect
            })

    values = pd.DataFrame(values)
    values = values.drop_duplicates(
    subset=["Dataset", "Strain", "Sex", "Intervention"]
)
    
    family_mean = values.groupby("Family", as_index=False).agg(
        n_groups=("tAge", "size"), tAge=("tAge", "mean"), Lifespan_Effect=("Lifespan_Effect", "mean"))
    
    values.to_csv(
        Path(output_path) / "tage_LODO_chronoage.csv",
        index=False
    )

    family_mean.to_csv(
        Path(output_path) / "family_mean_LODO_chronoage.csv",
        index=False
    )




def tage_LODO_mortality_control(prediction_table, output_path):

    # Lifespan comes from table_Zenodo_complete.csv and not from the prediction file.
    lifespan_table = pd.read_csv(
        path / "results" / "table_Zenodo_complete.csv",
        usecols=["Sample", "Estimate.Lifespan.99.9th_percentile"]
    )
    prediction_table = prediction_table.drop(
        columns="Estimate.Lifespan.99.9th_percentile"
    ).merge(lifespan_table, on="Sample", how="left")

    values = []

    special_strain_dict = {
        "Ames": "Ames control",
        "Snell": "Snell control",
        "GHRKO": "GHRKO control",
        "Little": "Little control",
        "Klotho deficiency": "129Sve/C57BL/6 mix"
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
        (df["Family"] == "HF") &
        (df["Source"] == "PMID 34666007") &
        (df["Strain"].isin([
            "BXD63", "BXD27", "BXD43",
            "BXD65", "BXD77", "BXD84", "BXD48"
        ]))
    )

    df = df[mask].copy()

    df["Treated"] = (df["Intervention"] != "Control").astype(int)

    for (repetition, lodo_dataset, lodo_family), pair_df in df.groupby(
        ["Repetition", "LODO_Dataset", "LODO_Family"]
    ):

        groups = pair_df.loc[
            pair_df["Treated"] == 1,
            ["Source", "Strain", "Sex", "Intervention"]
        ].drop_duplicates()

        for row in groups.itertuples(index=False):

            dataset = row.Source
            strain = row.Strain
            sex = row.Sex
            intervention = row.Intervention

            if strain in special_strain_dict:

                group_df = pair_df[
                    (pair_df["Source"] == dataset) &
                    (pair_df["Sex"] == sex) &
                    (
                        (
                            (pair_df["Strain"] == strain) &
                            (pair_df["Intervention"] == intervention)
                        ) |
                        (
                            (pair_df["Strain"] == special_strain_dict[strain]) &
                            (pair_df["Intervention"] == "Control")
                        )
                    )
                ].copy()

            else:

                group_df = pair_df[
                    (pair_df["Source"] == dataset) &
                    (pair_df["Strain"] == strain) &
                    (pair_df["Sex"] == sex) &
                    (
                        (pair_df["Intervention"] == intervention) |
                        (pair_df["Intervention"] == "Control")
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

            t_age = model.params["Treated"]

            lifespan_effect = np.log(
                treated_df["Estimate.Lifespan.99.9th_percentile"].mean() /
                control_df["Estimate.Lifespan.99.9th_percentile"].mean()
            )

            for _, sample in treated_df.iterrows():

                values.append({
                    "Repetition": repetition,
                    "LODO_Dataset": lodo_dataset,
                    "LODO_Family": lodo_family,
                    "Dataset": dataset,
                    "Strain": strain,
                    "Sex": sex,
                    "Intervention": intervention,
                    "Family": treated_df["Family"].iloc[0],
                    "Tissue": sample["Tissue"],
                    "n_treated": len(treated_df),
                    "n_ctrl": len(control_df),
                    "tAge": t_age,
                    "Lifespan_Effect": lifespan_effect
                })

    values = pd.DataFrame(values)

    values = values.drop_duplicates(
        subset=[
            "Repetition",
            "LODO_Dataset",
            "LODO_Family",
            "Dataset",
            "Strain",
            "Sex",
            "Intervention"
        ]
    )
    

    family_mean = values.groupby(
        ["Repetition", "Family"], as_index=False
    ).agg(
        n_groups=("tAge", "size"),
        tAge=("tAge", "mean"),
        Lifespan_Effect=("Lifespan_Effect", "mean")
    )

    values.to_csv(
        Path(output_path) / "tage_LODO_mortality_control.csv",
        index=False
    )

    family_mean.to_csv(
        Path(output_path) / "family_mean_LODO_mortality_control.csv",
        index=False
    )
