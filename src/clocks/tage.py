import numpy as np
import pandas as pd

def tage(prediction_table, output_path, LOO="LODO"):

    dict = {}
    values = {}

    for row in range(len(prediction_table)):

        if pd.isna(prediction_table["Predicted_Expected_Hazard"][row]):
            continue

        dataset = prediction_table["Source"][row]
        strain = prediction_table["Strain"][row]
        sex = prediction_table["Sex"][row]

        if (dataset, strain, sex) in dict.keys():
            dict[(dataset, strain, sex)].append(prediction_table["Predicted_Expected_Hazard"][row])
        else:
            dict[(dataset, strain, sex)] = [prediction_table["Predicted_Expected_Hazard"][row]]

    for items in dict.items():
        values[items[0]] = np.mean(items[1])

    if LOO == "LODO":
        pd.Series(values).rename_axis(["Dataset", "Strain", "Sex"]).to_csv(output_path / "tage_LODO.csv", header=["Mean_Expected_Predicted_Hazard"])
    if LOO == "LOIO":
        pd.Series(values).rename_axis(["Dataset", "Strain", "Sex"]).to_csv(output_path / "tage_LOIO.csv", header=["Mean_Expected_Predicted_Hazard"])
    