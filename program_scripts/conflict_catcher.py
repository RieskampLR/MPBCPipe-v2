# -*- coding: utf-8 -*-
"""
conflict_catcher.py

3. subscript of MPBCpipe.py

"""

import re



def check_conflicts(args, pdat, hvdat, mdat, prdat, drdat, ddat, cat, cond):
    # -ptf needs subnamn or ATC condition for filtering
    if args.pharmafiltered is not None:
        pharma_conditions = cond.get("pdat", {})

        if "subnamn" not in pharma_conditions and "ATC" not in pharma_conditions:
            raise SystemExit(
                "Include a subnamn and/or ATC condition in your conditions JSON file, or change -ptf to -pt."
            )

    # hvdat requests in cat or cond but not provided
    if hvdat is None:                                                           # if only hdat OR vdat, hvdat is made of one
        if cat["hvdat"] or cond["hvdat"]:
            raise SystemExit(
                "Please provide diagnosis data, or leave the hvdat sections empty in your JSON files."
            )
        # For qdat derived cols that require hvdat:    
        requested = set(cat["qdat"]) | set(cond["qdat"])
        diagnosis_columns = {
            "G20_Discrepancy", "E11_Discrepancy",
            "G20_hvdatOnly", "E11_hvdatOnly",
            "G20_qdatOnly", "E11_qdatOnly",
            "Age_at_1st_dia_G20", "Age_at_1st_dia_E11",
            "G20_Yrs_before_incl", "E11_Yrs_before_incl",
            "G20_Yrs_after_incl", "E11_Yrs_after_incl"
            }
        diagnosis_windows = any(
            re.fullmatch(r"Diagnoses_(after|at|till)_incl_\d+y", col) for col in requested
            )
        if requested & diagnosis_columns or diagnosis_windows:
            raise SystemExit(
                "Please provide diagnosis data (-hd and/or -v) to use diagnosis-derived qdat columns."
                )

    # pdat requests in cat or cond but not provided
    if pdat is None:
        if cat["pdat"] or cond["pdat"]:
            raise SystemExit(
                "Please provide pharmacy data, or leave the pdat sections empty in your JSON files."
            )
            
    # mdat requests in cat or cond but not provided
    if mdat is None:
        if cat["mdat"] or cond["mdat"]:
            raise SystemExit(
                "Please provide metadata, or leave the mdat sections empty in your JSON files."
            )

    # prdat requests in cat or cond but not provided
    if prdat is None:
        if cat["prdat"] or cond["prdat"]:
            raise SystemExit(
                "Please provide Parkinson's registry data, or leave the prdat sections empty in your JSON files."
            )

    # drdat requests in cat or cond but not provided
    if drdat is None:
        if cat["drdat"] or cond["drdat"]:
            raise SystemExit(
                "Please provide diabetes registry data, or leave the drdat sections empty in your JSON files."
            )

    # ddat requests in cat or cond but not provided
    if ddat is None:
        if cat["ddat"] or cond["ddat"]:
            raise SystemExit(
                "Please provide death registry data, or leave the ddat sections empty in your JSON files."
            )
            
            

