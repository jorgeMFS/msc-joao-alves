"""Leave one intervention out.

O rótulo do relógio de mortalidade é o Expected_Hazard.log10 publicado,
sem ser reconstruído em cada fold. Cada rótulo vem da curva de sobrevivência
do grupo da própria amostra (espécie, estirpe, sexo e intervenção), e as
amostras da família F e das que partilham componente com ela já saem do treino.
"""
import numpy as np
import pandas as pd


def loio_splits(sample_table, train_samples):

    folds = sample_table[["Source", "Family", "Component1", "Component2"]].drop_duplicates()
    folds = folds[(folds["Family"] != "Control") & (folds["Source"] != "GSE219203")]

    test_fold = {}
    train_fold= {}
    folds_final = {}

    valid_datasets = []
    
    for source in sample_table["Source"].unique():
    
        dataset = sample_table[sample_table["Source"] == source]
    
        has_controls = (dataset["Intervention"] == "Control").any()
        has_treated = (dataset["Intervention"] != "Control").any()
    
        if has_controls and has_treated:
            valid_datasets.append(source)

    train_samples_ids = set(train_samples["Sample"])

    for row in range(len(folds)):
        dataset = folds.iloc[row]["Source"]
        family = folds.iloc[row]["Family"]
        comp1 = folds.iloc[row]["Component1"]
        comp2 = folds.iloc[row]["Component2"]

        test_fold[row] = sample_table[(sample_table["Source"] == dataset) & 
                                      (sample_table["Family"] == family) &
                                      ((sample_table["Source"] == dataset) & (sample_table["Family"] == "Control"))]

        train_fold[row] = sample_table[~(
            (sample_table["Source"] == dataset) |
            (sample_table["Family"] == family) |
            (sample_table["Component1"] == comp1) |
            (sample_table["Component1"] == comp2) |
            (sample_table["Component2"] == comp1) |
            (sample_table["Component2"] == comp2)
            )]

        test_idx = sample_table.index.get_indexer(test_fold[row].index)

        if dataset in valid_datasets:

            train_idx = sample_table.index.get_indexer(
                train_fold[row].index[
                    train_fold[row]["Sample"].isin(train_samples_ids)
                ]
            )

            folds_final[(dataset, family)] = (train_idx, test_idx)

    return folds_final
