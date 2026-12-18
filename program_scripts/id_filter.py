# -*- coding: utf-8 -*-
"""
id_filtering.py

5. subscript of MPBCpipe.py

"""

import pandas as pd
import re


# Helper function for regex matching for lists and single values
def match(v, x):
    if isinstance(x, list):
        return any(match(v, item) for item in x) # recursive to access nested lists and list entries
    if pd.isna(x):
        return False
    return re.search(v, str(x)) is not None


# Helper function for dealing with numeric lists (from hvdat or pdat)
def any_number(x, check):       # check is a lambda func returning True/False
    values = x if isinstance(x, list) else [x]
    return any(pd.notna(v) and check(v) for v in values) # returns True/False


def id_filter(qdat, pdat, hvdat, mdat, prdat, drdat, ddat, cond):
    
    ids_by_table = {}
      
    for table, data in (
            ("qdat", qdat),
            ("pdat", pdat),
            ("hvdat", hvdat),
            ("mdat", mdat),
            ("prdat", prdat),
            ("drdat", drdat),
            ("ddat", ddat),
            ):
        
        filters = cond[table] # calling filters for the current table from cond
        if not filters:
            continue # stops here and moves to the next table, data
            
        if table in ["pdat", "hvdat", "mdat", "prdat", "drdat", "ddat"]:
            # aggregate IDs appearing in multiple rows
            data = data.groupby("StudieID").agg(list).reset_index()
        
        for col, val in filters.items():
            
            if len(data["StudieID"]) == 0:
                print(f"There are no patients meeting your {table} conditions")
                exit()
            
            # print(len(data["StudieID"])) for viewing each filter's ID-reduction
            
            # ----------------------------range--------------------------------
            if val["type"] == "range":
                if val["values"][0] == ">=":
                    check = lambda v: v >= val["values"][1]
                elif val["values"][0] == "<=":
                    check = lambda v: v <= val["values"][1]
                elif val["values"][0] == ">":
                    check = lambda v: v > val ["values"][1]
                elif val["values"][0] == "<":
                    check = lambda v: v  < val ["values"][1]
                else:
                    check = lambda v: val["values"][0] <= v <= val["values"][1]
                
                data = data[data[col].apply(lambda x: any_number(x, check))]
                    
            # ----------------------------strings------------------------------
            elif val["type"] == "string":
                # Check for exclusions ("!")
                exclude = [v[1:] for v in val["values"] if v.startswith("!")]
                exclusion_matcher = lambda x: any(match(v, x) for v in exclude)
                excluded_ids = data.loc[data[col].apply(lambda x: exclusion_matcher(x)), "StudieID"].tolist()
                data = data[~data["StudieID"].isin(excluded_ids)]
                val["values"] = [v for v in val["values"] if not v.startswith("!")] # remove !-value leftovers
                # in case no patients left:
                if len(data["StudieID"]) == 0:
                    break
                
                if val["values"] == ["any"]:                                    # For any entry/diagnosis
                    data = data[data[col].apply(lambda x: match(r".+", x))]     # match deals with coming across NAs
                    
                elif "&" in val["values"]:
                    stripped_vals = [v for v in val["values"] if v not in ["&"] and not v.startswith("!")] # remove & and !-vals
                    data = data[data[col].apply(
                        lambda x: all(match(v, x) for v in stripped_vals))] # For all diagnoses listed
                
                elif val["values"]:
                    data = data[data[col].apply(
                        lambda x: any(match(v, x) for v in val["values"]))] # For any diagnosis listed
            
            # ----------------------------exact_numbers------------------------           
            else:
                check = lambda v: v in val["values"]
                data = data[data[col].apply(lambda x: any_number(x, check))]
                            
        
        if len(data["StudieID"]) == 0:
            print(f"There are no patients meeting your {table} conditions")
            exit()
        
        ids_by_table[table] = data["StudieID"]
    
        
    # IDs must match ALL conditions across all tables
    if not ids_by_table: # if no filters keep all IDs
        common_ids = set(qdat["StudieID"])
    else:
        common_ids = set.intersection(*(set(v) for v in ids_by_table.values()))
    
    return common_ids








