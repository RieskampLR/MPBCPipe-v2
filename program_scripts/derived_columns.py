# -*- coding: utf-8 -*-
"""
derived_columns.py

4. subscript of MPBCpipe.py

"""

import pandas as pd
import re



def all_diagnoses(hvdat, dia_cols):
    hvdat["all_diagnoses"] = hvdat[dia_cols].values.tolist()
    hvdat["all_diagnoses"] = hvdat["all_diagnoses"].apply(set)
    hvdat["all_diagnoses"] = hvdat["all_diagnoses"].apply(list)

    # Remove missing and empty entries
    hvdat["all_diagnoses"] = hvdat["all_diagnoses"].apply(
        lambda x: [i for i in x if pd.notna(i) and i != ""]
    )

    return hvdat



def age_at_1st_diagnosis(qdat, hvdat, cat, cond):
    requested = set(cat.get("qdat", [])) | set(cond.get("qdat", {}))
    # G20
    if "Age_at_1st_dia_G20" in requested:
        # Visits with G20 diagnosis
        G20_visits = hvdat[hvdat["all_diagnoses"].apply(
            lambda row: any(dia.startswith("G20") for dia in row)
            )] # contains hvdat rows where the check returned True
        # Min age for each ID
        age_G20 = G20_visits.groupby("StudieID")["ALDER"].min()
        # Add to qdat
        qdat["Age_at_1st_dia_G20"] = qdat["StudieID"].map(age_G20)
    # E11
    if "Age_at_1st_dia_E11" in requested:
        E11_visits = hvdat[hvdat["all_diagnoses"].apply(
            lambda row: any(dia.startswith("E11") for dia in row)
            )]
        age_E11 = E11_visits.groupby("StudieID")["ALDER"].min()
        qdat["Age_at_1st_dia_E11"] = qdat["StudieID"].map(age_E11)
        
    return qdat



def conversions(qdat, hvdat, cat, cond):
    requested = set(cat.get("qdat", [])) | set(cond.get("qdat", {}))
    conditions = pd.DataFrame({"StudieID": qdat["StudieID"]})
    # G20 in qdat True False assignments:
    conditions["G20_qdat"] = qdat["PHENO"] == 1
    # G20 in hvdat True False assignments:
    G20_hvdat = hvdat.groupby("StudieID")["all_diagnoses"].agg(
        lambda x: x.explode().str.contains("G20", na=False).any()
        )   
    conditions["G20_hvdat"] = conditions["StudieID"].map(G20_hvdat).fillna(False).astype(bool)  
    # E11 in qdat True False assignments:
    conditions["E11_qdat"] = qdat["Diabetes"] == 1
    # E11 in hvdat True False assignments:
    E11_hvdat = hvdat.groupby("StudieID")["all_diagnoses"].agg(
        lambda x: x.explode().str.contains("E11", na=False).any()
        )   
    conditions["E11_hvdat"] = conditions["StudieID"].map(E11_hvdat).fillna(False).astype(bool)   
    
    if "G20_Discrepancy" in requested:
        conv_cond = (conditions["G20_qdat"] == False) & (conditions["G20_hvdat"] == True) | (conditions["G20_qdat"] == True) & (conditions["G20_hvdat"] == False)
        # Add to conditions df
        conditions["G20_Discrepancy"] = conv_cond.astype(int)
        # Add to qdat data table
        qdat = qdat.merge(conditions[["StudieID", "G20_Discrepancy"]], on="StudieID", how="left")        
    if "G20_hvdatOnly" in requested:
        conv_cond = (conditions["G20_qdat"] == False) & (conditions["G20_hvdat"] == True)
        conditions["G20_hvdatOnly"] = conv_cond.astype(int)
        qdat = qdat.merge(conditions[["StudieID", "G20_hvdatOnly"]], on="StudieID", how="left")        
    if "G20_qdatOnly" in requested:
        conv_cond = (conditions["G20_qdat"] == True) & (conditions["G20_hvdat"] == False)
        conditions["G20_qdatOnly"] = conv_cond.astype(int)
        qdat = qdat.merge(conditions[["StudieID", "G20_qdatOnly"]], on="StudieID", how="left")
          
    if "E11_Discrepancy" in requested:
        conv_cond = (conditions["E11_qdat"] == False) & (conditions["E11_hvdat"] == True) | (conditions["E11_qdat"] == True) & (conditions["E11_hvdat"] == False)
        conditions["E11_Discrepancy"] = conv_cond.astype(int)
        qdat = qdat.merge(conditions[["StudieID", "E11_Discrepancy"]], on="StudieID", how="left")    
    if "E11_hvdatOnly" in requested:
        conv_cond = (conditions["E11_qdat"] == False) & (conditions["E11_hvdat"] == True)
        conditions["E11_hvdatOnly"] = conv_cond.astype(int)
        qdat = qdat.merge(conditions[["StudieID", "E11_hvdatOnly"]], on="StudieID", how="left")
    if "E11_qdatOnly" in requested:
        conv_cond = (conditions["E11_qdat"] == True) & (conditions["E11_hvdat"] == False)
        conditions["E11_qdatOnly"] = conv_cond.astype(int)
        qdat = qdat.merge(conditions[["StudieID", "E11_qdatOnly"]], on="StudieID", how="left")
        
    return qdat



def diagnosis_year_gaps(qdat, hvdat, cat, cond):
    requested = set(cat.get("qdat", [])) | set(cond.get("qdat", {}))
    
    # G20
    if "G20_Yrs_before_incl" in requested or "G20_Yrs_after_incl" in requested:
        year = qdat.set_index("StudieID")["Inclusion_Year"].astype("Int64")         # assigns inclusion year to StudieID
        visit_year = hvdat["INDATUMA"].astype("string").str[:4].astype("Int64")     # series containing the years for the visits
        incl_year = hvdat["StudieID"].map(year)                                     # get incl year for the StudieID via "year"
        
        # Visits with G20 diagnosis
        G20_visits = hvdat[hvdat["all_diagnoses"].apply(                        # contains hvdat rows where the check returned True
            lambda row: any(dia.startswith("G20") for dia in row)
            )]
        G20_visits = G20_visits.assign(year_gap=visit_year - incl_year)         # calculates & adds gap in yrs between visit and incl
        gaps = G20_visits["year_gap"]                                           # series (keeps row index)
        ids = G20_visits["StudieID"]
        
        if "G20_Yrs_before_incl" in requested:
            G20_Yrs_before = gaps.where(gaps <= 0).groupby(ids).max().abs()
            # Add to qdat
            qdat["G20_Yrs_before_incl"] = qdat["StudieID"].map(G20_Yrs_before)
        if "G20_Yrs_after_incl" in requested:
            G20_Yrs_after = gaps.where(gaps >= 0).groupby(ids).min()
            qdat["G20_Yrs_after_incl"] = qdat["StudieID"].map(G20_Yrs_after)
    # E11
    if "E11_Yrs_before_incl" in requested or "E11_Yrs_after_incl" in requested:
        year = qdat.set_index("StudieID")["Inclusion_Year"].astype("Int64")    
        visit_year = hvdat["INDATUMA"].astype("string").str[:4].astype("Int64")
        incl_year = hvdat["StudieID"].map(year)                                
        
        # Visits with E11 diagnosis
        E11_visits = hvdat[hvdat["all_diagnoses"].apply(                       
            lambda row: any(dia.startswith("E11") for dia in row)
            )]
        E11_visits = E11_visits.assign(year_gap=visit_year - incl_year)        
        gaps = E11_visits["year_gap"]                                          
        ids = E11_visits["StudieID"]
        
        if "E11_Yrs_before_incl" in requested:
            E11_Yrs_before = gaps.where(gaps <= 0).groupby(ids).max().abs()
            # Add to qdat
            qdat["E11_Yrs_before_incl"] = qdat["StudieID"].map(E11_Yrs_before)
        if "E11_Yrs_after_incl" in requested:
            E11_Yrs_after = gaps.where(gaps >= 0).groupby(ids).min()
            qdat["E11_Yrs_after_incl"] = qdat["StudieID"].map(E11_Yrs_after)
    
    return qdat




def diagnosis_vs_inclusion(qdat, hvdat, dia_cols, timing, years, col):
    # Assign patient's inclusion year and match visits
    year = qdat.set_index("StudieID")["Inclusion_Year"].astype("Int64")         # assigns inclusion year to StudieID
    visit_year = hvdat["INDATUMA"].astype("string").str[:4].astype("Int64")     # series containing the years for the visits
    incl_year = hvdat["StudieID"].map(year)                                     # get incl year for the StudieID via "year"

    # Select the requested time frame
    if timing == "after":
        mask = visit_year > incl_year + years
    elif timing == "at":
        mask = (visit_year - incl_year).abs() <= years
    elif timing == "till":
        mask = visit_year <= incl_year + years

    # Get diagnoses from matching visits
    result = hvdat.loc[mask, ["StudieID"] + dia_cols].copy()                    # pd frame with dias for visits within the timing condition
                                                                                # rows where mask is False are excluded from result
    if result.empty:                                                            # in case no visits left after filter
        qdat[col] = ""
        return qdat
    
    # Combine diagnosis fields into one column
    result[col] = (
        result[dia_cols]
        .fillna("")
        .astype(str)
        .agg(",".join, axis=1)
        .str.replace(r"(,+)", ",", regex=True)
        .str.strip(",")
    )
    result = result[["StudieID", col]]

    # Combine visits into one row per patient
    result = result.groupby("StudieID", as_index=False).agg({col: ",".join})

    # Remove duplicates and empty entries; keep diagnoses as lists
    result[col] = result[col].apply(
        lambda entry: list(set(dia for dia in entry.split(",") if dia))
    )

    # Add the generated column to qdat
    qdat = qdat.merge(result, on="StudieID", how="left")

    return qdat



def generate_derived_columns(qdat, hvdat, cat, cond, dia_cols):                 # func with calling framework for column generations
    if hvdat is not None:
        # Columns user-requested for output or filtering
        qdat_cols = set(cat.get("qdat", [])) | set(cond.get("qdat", {}))            # generates a set across cat & cond
    
        # All diagnoses per visit
        hvdat = all_diagnoses(hvdat, dia_cols)
        
        # Age at first diagnosis (G20 & E11)
        qdat = age_at_1st_diagnosis(qdat, hvdat, cat, cond)
            
        # Conversions
        qdat = conversions(qdat, hvdat, cat, cond)
        
        # Difference between inclusion and last/next diagnosis
        qdat = diagnosis_year_gaps(qdat, hvdat, cat, cond)
            
        # Diagnoses relative to inclusion
        for col in sorted(qdat_cols):
            match = re.fullmatch(r"Diagnoses_(after|at|till)_incl_(\d+)y", col)     # searching for presence of vs incl time cols
    
            if match:
                # extract timing and years
                timing = match.group(1)                                             # assigning after/at/till & years to variables
                years = int(match.group(2))
    
                qdat = diagnosis_vs_inclusion(
                    qdat, hvdat, dia_cols, timing, years, col
                )

    return qdat, hvdat


