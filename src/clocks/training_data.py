import numpy as np

def center_data(sample_table, exprs):

    centered_sample_table = sample_table.copy()
    centered_sample_table["Expected_Hazard_centered"] = centered_sample_table["Expected_Hazard.log10"]

    centered_exprs = exprs.copy()

    for source, tissue in centered_sample_table[["Source", "Tissue"]].drop_duplicates().itertuples(index=False, name=None):

        control_mask = (
            (centered_sample_table["Source"] == source) &
            (centered_sample_table["Tissue"] == tissue) &
            (centered_sample_table["Intervention"] == "Control") &
            (centered_sample_table["Expected_Hazard.log10"].notna())
        )

        control_mask_exprs_exception = (
            (centered_sample_table["Source"] == source) &
            (centered_sample_table["Tissue"] == tissue) &
            (centered_sample_table["Intervention"] == "Control")
        )

        control_list = centered_sample_table.loc[control_mask, "Sample"]
        control_list_exception = centered_sample_table.loc[control_mask_exprs_exception, "Sample"]

        group_mask_samples = (
            (centered_sample_table["Source"] == source) &
            (centered_sample_table["Tissue"] == tissue)
        )

        group_list = centered_sample_table.loc[group_mask_samples, "Sample"]

        if control_mask.any():
            control_median_samples = np.nanmedian(
                centered_sample_table.loc[control_mask, "Expected_Hazard.log10"]
            )
        
            centered_sample_table.loc[group_mask_samples, "Expected_Hazard_centered"] = (
                centered_sample_table.loc[group_mask_samples, "Expected_Hazard.log10"] - control_median_samples
            )

        if len(control_list) > 0:
            control_median_exprs = np.nanmedian(
                centered_exprs.loc[:, control_list], axis = 1
            )

            centered_exprs.loc[:, group_list] = (
                centered_exprs.loc[:, group_list].sub(control_median_exprs, axis=0)
            )

        elif len(control_list_exception) > 0:
            control_median_exprs = np.nanmedian(
                centered_exprs.loc[:, control_list_exception], axis = 1
            )

            centered_exprs.loc[:, group_list] = (
                centered_exprs.loc[:, group_list].sub(control_median_exprs, axis=0)
            )

    return centered_sample_table, centered_exprs



def clean_samples(sample_table):
    keep = ~sample_table["Expected_Hazard.log10"].isna()
    
    keep = (
        keep &
        ~sample_table["Source"].isin(["GSE219203", "GSE149029"]) &
        ~((sample_table["Source"] == "GSE124772") & (sample_table["Tissue"] == "Liver"))
    )
    
    train_samples = sample_table.loc[keep].reset_index(drop=True)

    test_samples = sample_table[~((sample_table["Source"] == "GSE124772") & (sample_table["Tissue"] == "Liver"))]

    return train_samples, test_samples



def center_data_chronological(sample_table, exprs):

    # Relógio cronológico, o alvo é a idade normalizada pelo tempo de vida máximo da espécie,
    # e a expressão e o alvo são centrados na mediana de todos os controlos do mesmo dataset e tecido
    # (aqui os controlos não precisam de ter Expected_Hazard)

    target = "Age.Chronological.Normalized_by_species_max_lifespan"

    centered_sample_table = sample_table.copy()
    centered_sample_table["Age_centered"] = centered_sample_table[target]

    centered_exprs = exprs.copy()

    for source, tissue in centered_sample_table[["Source", "Tissue"]].drop_duplicates().itertuples(index=False, name=None):

        group_mask_samples = (
            (centered_sample_table["Source"] == source) &
            (centered_sample_table["Tissue"] == tissue)
        )

        control_mask = group_mask_samples & (centered_sample_table["Intervention"] == "Control")

        if not control_mask.any():
            continue

        control_list = centered_sample_table.loc[control_mask, "Sample"]
        group_list = centered_sample_table.loc[group_mask_samples, "Sample"]

        centered_sample_table.loc[group_mask_samples, "Age_centered"] = (
            centered_sample_table.loc[group_mask_samples, target]
            - np.nanmedian(centered_sample_table.loc[control_mask, target])
        )

        control_median_exprs = np.nanmedian(centered_exprs.loc[:, control_list], axis=1)

        centered_exprs.loc[:, group_list] = (
            centered_exprs.loc[:, group_list].sub(control_median_exprs, axis=0)
        )

    return centered_sample_table, centered_exprs



def clean_samples_chronological(sample_table):

    # Teste igual ao do relógio de mortalidade, treino só com controlos (todos, com ou sem Expected_Hazard)

    test_samples = sample_table[
        ~((sample_table["Source"] == "GSE124772") & (sample_table["Tissue"] == "Liver"))
    ]

    train_samples = test_samples[test_samples["Intervention"] == "Control"].reset_index(drop=True)

    return train_samples, test_samples

