# -*- coding: utf-8 -*-
"""
conflict_catcher.py

3. subscript of MPBCpipe.py

"""


def check_conflicts(args, pdat, hvdat, cat, cond):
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

    # pdat requests in cat or cond but not provided
    if pdat is None:
        if cat["pdat"] or cond["pdat"]:
            raise SystemExit(
                "Please provide pharmacy data, or leave the pdat sections empty in your JSON files."
            )

