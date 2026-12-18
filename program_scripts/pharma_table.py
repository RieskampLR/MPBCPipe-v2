# -*- coding: utf-8 -*-
"""
pharma_table.py

8. subscript of MPBCpipe.py

"""    
    
import pandas as pd
import numpy as np


def generate_pharma_table(qdat, pdat, passed_ids, cond, filtered, incl_filter):
    
    # groupby object for group in grouped func
    grouped = pdat[pdat["StudieID"].isin(passed_ids)].groupby(["StudieID","subnamn"])
    
    # Inclusion year dictionary
    incl_map = qdat.set_index("StudieID")["Inclusion_Year"].to_dict() # Get incl year (item) for each ID (key) in dic
    
    # Collect pick up cases info
    substance_info_rows = []
    for (stu_id, prod), group in grouped:
        incl_year = incl_map.get(stu_id)
        atc = group["ATC"].iloc[0]
        # upto+1 incl_year filter
        if incl_filter == "upto":
            group = group[pd.to_datetime(group["EDATUM"]) <= pd.to_datetime(f"{incl_year+1}-12-31")] # exclude all dates out of range
        # at+-1 incl_year filter
        elif incl_filter == "at":
            group = group[(pd.to_datetime(group["EDATUM"]) >= pd.to_datetime(f"{incl_year-1}-01-01")) &
                          (pd.to_datetime(group["EDATUM"]) <= pd.to_datetime(f"{incl_year+1}-12-31"))]
        # after incl_year filter
        elif incl_filter == "after": 
            group = group[pd.to_datetime(group["EDATUM"]) > pd.to_datetime(f"{incl_year}-12-31")] 
        dates = sorted(group["EDATUM"].tolist())   # all pickup dates for this ID+substance in order
        count = len(dates)               # number of pickups
        substance_info_rows.append([stu_id, prod, atc, count] + dates)  
    
    # If no subnamn or ATC matches
    if not any(row[3] > 0 for row in substance_info_rows):
        print("No patients have pickups matching the -pt/-ptf filters. Change or remove.")
        exit()
    
    # Collect diagnosis cases info
    pharma_summary = pd.DataFrame(substance_info_rows)
    # Col headers
    pharma_summary.columns = ["StudieID", "subnamn", "ATC", "number_of_pickups"] + list(pharma_summary.columns[4:])
    pharma_summary = pharma_summary[pharma_summary["number_of_pickups"] != 0]
    
    # Time frame column
    # Get date col names
    pharma_cols = pharma_summary.columns.tolist()
    for i in range(4, len(pharma_summary.columns)):
        pharma_cols[i] = f'Date_{i-3}'
    # Add to table
    pharma_summary.columns = pharma_cols
    date_cols = pharma_summary.columns[4:]
    pharma_summary[date_cols] = pharma_summary[date_cols].apply(pd.to_datetime, errors='coerce')
    pharma_summary = pharma_summary.copy() # fixing scattered table change memory blocks into 1
    pharma_summary["min_date"] = pharma_summary[date_cols].min(axis=1)
    pharma_summary["max_date"] = pharma_summary[date_cols].max(axis=1)
    # Find min max and add
    for col in list(date_cols) + ["min_date", "max_date"]:
        pharma_summary[col] = pharma_summary[col].dt.strftime("%Y-%m-%d")
    pharma_summary.insert(3, "span", np.nan)
    # Add col for span and rm min max cols
    pharma_summary["span"] = pharma_summary["min_date"] + " - " + pharma_summary["max_date"]
    pharma_summary = pharma_summary.drop(columns=["min_date", "max_date"])
    
    # Replace NA with blanks
    pharma_summary = pharma_summary.fillna('')
    
    # Filter option for displayed subnamn entries
    if (filtered
        and cond["pdat"].get("subnamn", {}).get("values") != ["any"]
        and cond["pdat"].get("ATC", {}).get("values") != ["any"]
        ):
        # in case only !-meds were stated:
        if (not cond["pdat"].get("subnamn", {}).get("values")
            and not cond["pdat"].get("ATC", {}).get("values")
            ):
            pass
        else:
            pharma_summary = pharma_summary[
                (pharma_summary["subnamn"].str.contains(
                    "|".join(cond["pdat"]["subnamn"]["values"]), regex=True, na=False
                ) if cond["pdat"].get("subnamn", {}).get("values") else False)
                |  # OR (keep a row if subnamn or ATC matches)
                (pharma_summary["ATC"].str.contains(
                    "|".join(cond["pdat"]["ATC"]["values"]), regex=True, na=False
                ) if cond["pdat"].get("ATC", {}).get("values") else False)
            ]
    
    if pharma_summary.empty:
        print("No patients have pickups matching the -pt/-ptf filters. Change or remove.")
        exit()
            
    if incl_filter is not None:
        # Add incl year col
        pharma_summary = pharma_summary.merge(qdat[["StudieID", "Inclusion_Year"]], on="StudieID", how="left")
        pharma_summary.insert(1, "Inclusion_Year", pharma_summary.pop("Inclusion_Year"))      
    
    
    return pharma_summary    
    
    
    