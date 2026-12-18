# -*- coding: utf-8 -*-
"""
main_table.py

6. subscript of MPBCpipe.py

"""


import pandas as pd
import numpy as np


def generate_main_table(qdat, pdat, hvdat, mdat, prdat, drdat, ddat, cat, passed_ids, sortby):
    
    # Filter for cats
    # collect info for the cats for filtered IDs from each table
    
    filtered_tables = {}
    for table, data in (
            ("qdat", qdat),
            ("pdat", pdat),
            ("hvdat", hvdat),
            ("mdat", mdat),
            ("prdat", prdat),
            ("drdat", drdat),
            ("ddat", ddat),
            ):
        if data is None:
            continue
        selected_cats = ["StudieID"] + [c for c in cat[table] if c != "StudieID"] # cat cols
        filtered = data[data["StudieID"].isin(passed_ids)] # keep only cond filtered IDs
        filtered_tables[table] = filtered[selected_cats]


    # merge to one table
    # Aggregate by StudieID
    pdat_agg = filtered_tables["pdat"].groupby("StudieID", as_index=False).agg(list) if "pdat" in filtered_tables else None
    hvdat_agg = filtered_tables["hvdat"].groupby("StudieID", as_index=False).agg(list) if "hvdat" in filtered_tables else None
    qdat_agg = filtered_tables["qdat"].groupby("StudieID", as_index=False).agg(list) if "qdat" in filtered_tables else None
    mdat_agg = filtered_tables["mdat"].groupby("StudieID", as_index=False).agg(list) if "mdat" in filtered_tables else None
    prdat_agg = filtered_tables["prdat"].groupby("StudieID", as_index=False).agg(list) if "prdat" in filtered_tables else None
    drdat_agg = filtered_tables["drdat"].groupby("StudieID", as_index=False).agg(list) if "drdat" in filtered_tables else None
    ddat_agg = filtered_tables["ddat"].groupby("StudieID", as_index=False).agg(list) if "ddat" in filtered_tables else None

     
    main_table = None
    for df in [pdat_agg, hvdat_agg, qdat_agg, mdat_agg, prdat_agg, drdat_agg, ddat_agg]:
        if df is not None:
            main_table = df if main_table is None else main_table.merge(df, on="StudieID", how="outer")


    # Remove duplicates in fields and nans
    for col in main_table.columns:
        new_val = []
        for val in main_table[col]:
            if isinstance(val, float) and pd.isna(val):
                new_val.append(val)
            elif isinstance(val, list):
                val_flat = [y for x in val for y in (x if isinstance(x, (list, np.ndarray)) else [x])] # ensures next line's iteration iterates over each list entry if nested
                val_cleaned = [x for x in val_flat if not pd.isna(x)]  # remove nans cause they mess with sorting
                new_val.append(sorted(set(val_cleaned), key=str))
            else:
                new_val.append(val)
        main_table[col] = new_val

    # Reformat cols to non-lists
    for col in main_table.columns:
        main_table[col] = main_table[col].apply(lambda x: ", ".join(map(str, x)) if isinstance(x, list) else x)       
    # Fix entry formats
    for col in main_table.columns:
        try: # for numerics
            main_table[col] = pd.to_numeric(main_table[col]).convert_dtypes()
        except ValueError: # for strings
            pass
    

    # sort main_table
    if len(sortby) > 0:
        main_table = main_table.sort_values(by=sortby)

    
    return main_table



