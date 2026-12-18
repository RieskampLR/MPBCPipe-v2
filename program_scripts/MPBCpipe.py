#!/usr/bin/python3
# -*- coding: utf-8 -*-

"""
MPBCpipe.py

Description:
    

User-defined functions: None
Non-standard modules: None

Procedure:
    
Input: 
Output: 

Usage: python MPBCpipe.py -q qdat.csv -p pdat.csv -hd hdat.csv -v vdat.csv -cat cats.json -cond conds.json
With additional datasets: python MPBCpipe.py -q qdat.csv -p pdat.csv -hd hdat.csv -v vdat.csv -m mdat.csv -pr prdat.csv -dr drdat.csv -d ddat.txt -cat cats.json -cond conds.json

Version: 2.00
Date: 2026-10-12
Author: Lea Rachel Rieskamp

"""


# Imports

from input_setup import parse_arguments, setup_flags
from data_loader import load_data
from conflict_catcher import check_conflicts
from derived_columns import generate_derived_columns
from id_filter import id_filter
from main_table import generate_main_table
from diagnoses_table import generate_diagnoses_table
from pharma_table import generate_pharma_table


# 1. Setup

args = parse_arguments()                                                        # get command line arguments
sortby, pt_time_filter = setup_flags(args)                                      # read and check flag inputs


# 2. Data load & preprocessing
## load data
## csv to tsv, standardise formats, column names and IDs
## merge hdat and vdat into hvdat

qdat, pdat, hdat, vdat, hvdat, mdat, prdat, drdat, ddat, cat, cond, dia_cols = load_data(args)    # returns data as pd frames (or None if not present)

                                                                                # jsons as dictionaries
# 3. Data conflict catches

check_conflicts(args, pdat, hvdat, mdat, prdat, drdat, ddat, cat, cond)


# 4. Derived columns
## Generate columns based on categories JSON

qdat, hvdat = generate_derived_columns(qdat, hvdat, cat, cond, dia_cols)        # generated cols are assigned to the table they most relate to


# 5. Filtering
## Find IDs matching all conditions, including derived-column filters

passed_ids = id_filter(qdat, pdat, hvdat, mdat, prdat, drdat, ddat, cond)

if not passed_ids:
    print("There are no patients meeting all your conditions.")
    exit()


# 6. Table generators
## Main
main_table = generate_main_table(qdat, pdat, hvdat, mdat, prdat, drdat, ddat, cat, passed_ids, sortby)

## Diagnosis
if args.diagnosis is not None:
    diagnoses_table = generate_diagnoses_table(
        qdat, hvdat, dia_cols, args.diagnosis, passed_ids
        )

## Pharma
if args.pharma is not None or args.pharmafiltered is not None:
    pharma_table = generate_pharma_table(
        qdat, pdat, passed_ids, cond,
        filtered=args.pharmafiltered is not None, # turns in True / False
        incl_filter=pt_time_filter
        )


# 7. Export
# Save generated tables

prefix = f"{args.output}_" if args.output else ""

# Main table
main_table.to_csv(f"{prefix}filtered_table.tsv", sep="\t", index=False, na_rep="NA")
main_table.to_excel(f"{prefix}filtered_table.xlsx", index=False, na_rep="NA")

# IDs list
main_table[["StudieID"]].to_csv(f"{prefix}ids_list.tsv", index=False, header=False)
main_table[["StudieID"]].to_excel(f"{prefix}ids_list.xlsx", index=False, header=False)

# Diagnoses table
if args.diagnosis is not None:
    diagnoses_table.to_csv(f"{prefix}diagnosis_summary_table.tsv", sep="\t", index=False, na_rep="NA")
    diagnoses_table.to_excel(f"{prefix}diagnosis_summary_table.xlsx", index=False, na_rep="NA")

# Pharma table
if args.pharma is not None or args.pharmafiltered is not None:
    pharma_table.to_csv(f"{prefix}pharma_summary_table.tsv", sep="\t", index=False, na_rep="NA")
    pharma_table.to_excel(f"{prefix}pharma_summary_table.xlsx", index=False, na_rep="NA")





