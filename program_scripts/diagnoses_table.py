# -*- coding: utf-8 -*-
"""
diagnoses_table.py

7. subscript of MPBCpipe.py

"""

import pandas as pd
import numpy as np

def generate_diagnoses_table(qdat, hvdat, dia_cols, qdat_cols, passed_ids):  
    
    # Pivot dates into ID-rows
    id_to_dias = hvdat.melt(id_vars=["StudieID", "INDATUM"],        # sets identifier var
                             value_vars=dia_cols,      # cols to pivot by id_vars
                             value_name="diagnosis"     # new col name
                             ).dropna(subset=["diagnosis"])[["StudieID", "diagnosis", "INDATUM"]].drop_duplicates()
                            # drop nan's and duplicates
    
    # Only filtered IDs
    id_to_dias = id_to_dias[id_to_dias["StudieID"].isin(passed_ids)]
    
    # groupby object for group in grouped func
    grouped = id_to_dias.groupby(["StudieID","diagnosis"])
    
    # Collect diagnosis cases info
    dias_info_rows = []
    for [stu_id, dia], group in grouped:
        dates = sorted(group["INDATUM"].tolist())   # all visit dates in order
        count = len(dates)               # number of this diagnosis received
        dias_info_rows.append([stu_id, dia, count] + dates)
    
    # To table format
    diagnosis_summary = pd.DataFrame(dias_info_rows)
    # Col headers
    diagnosis_summary.columns = ["StudieID", "diagnosis", "number_of_times_diagnosed"] + list(diagnosis_summary.columns[3:])
    
    # Time frame column
    # Get date col names
    diagnosis_cols = diagnosis_summary.columns.tolist()
    for i in range(3, len(diagnosis_summary.columns)):
        diagnosis_cols[i] = f'Date_{i-2}'
    # Add to table
    diagnosis_summary.columns = diagnosis_cols
    date_cols = diagnosis_summary.columns[3:]
    diagnosis_summary[date_cols] = diagnosis_summary[date_cols].apply(pd.to_datetime, errors='coerce')
    diagnosis_summary["min_date"] = diagnosis_summary[date_cols].min(axis=1)
    diagnosis_summary["max_date"] = diagnosis_summary[date_cols].max(axis=1)
    # Find min max and add
    for col in list(date_cols) + ["min_date", "max_date"]:
        diagnosis_summary[col] = diagnosis_summary[col].dt.strftime("%Y-%m-%d")
    diagnosis_summary.insert(3, "span", np.nan)
    # Add col for span and rm min max cols
    diagnosis_summary["span"] = diagnosis_summary["min_date"] + " - " + diagnosis_summary["max_date"]
    diagnosis_summary = diagnosis_summary.drop(columns=["min_date", "max_date"])
    
    # Add Inclusion_Year col
    qdat_cut = qdat[["StudieID", "Inclusion_Year"]].drop_duplicates()
    diagnosis_summary = diagnosis_summary.merge(qdat_cut, on="StudieID", how="left")

    # Phenoconv cols
    # Pheno_G20 (from qdat)
    diagnosis_summary = diagnosis_summary.merge(qdat[["StudieID", "PHENO"]], on='StudieID', how='left').rename(columns={'PHENO': 'Pheno_G20'})
    
    # Adding conversion cols to diagnoses table
    conv_cols = [
        col for col in (
            "G20_Discrepancy", "G20_hvdatOnly", "G20_qdatOnly",
            "E11_Discrepancy", "E11_hvdatOnly", "E11_qdatOnly"
            ) if col in qdat.columns
        ]
    if conv_cols:
        diagnosis_summary = diagnosis_summary.merge(
            qdat[["StudieID"] + conv_cols],
            on="StudieID", 
            how="left"
        )
    
    # Adding user requested cols from qdat
    if qdat_cols:
        diagnosis_summary = diagnosis_summary.merge(
            qdat[["StudieID"] + qdat_cols].rename(
                columns={c: f"Pheno_{c}" for c in qdat_cols}
                ),
            on="StudieID",
            how="left"
            )
    
    # Change column order
    col_order = ["StudieID", "Inclusion_Year", "diagnosis", "Pheno_G20"]
    col_order += [f"Pheno_{col}" for col in (qdat_cols or [])]
    col_order += conv_cols
    col_order += ["number_of_times_diagnosed", "span"]
    col_order += list(date_cols)
    diagnosis_summary = diagnosis_summary[col_order]
    
    return diagnosis_summary.astype(object).fillna("")





