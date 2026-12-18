# MPBCPipe

Version: 2.00  
Date: 07.08.2026  
Author: Lea Rachel Rieskamp, Translational Neurogenetics Lab, Lund University  

------------------------------------------------------------------------------------------------------------------------------------------------------

# Table of contents

1. [Overview](#overview)
2. [Supported input datasets](#supported-input-datasets)
3. [Requirements](#requirements)
4. [Usage](#usage)
5. [Command line arguments](#command-line-arguments)
6. [Flag details & examples](#flag-details--examples)
7. [Output files](#output-files)
8. [JSON configuration files](#json-configuration-files)
9. [Categories JSON file](#categories-json-file)
10. [Conditions JSON file](#conditions-json-file)
11. [Additionally generated columns](#additionally-generated-columns)
12. [Pharmacy summary table](#pharmacy-summary-table)
13. [Diagnosis summary table](#diagnosis-summary-table)
14. [Error handling](#error-handling)
15. [Important notes](#important-notes)

------------------------------------------------------------------------------------------------------------------------------------------------------

# Overview

MPBCpipe.py is a flexible Python pipeline for filtering, combining, stratifying, and summarising clinical and registry data used in Parkinson's disease research.  
The script integrates questionnaire, diagnosis, pharmacy, metadata, and mortality datasets and enables users to:

- Identify individuals matching user-defined conditions
- Generate filtered output tables with user-defined columns
- Combine information across datasets
- Generate additional columns with information derived from cross-table analysis
- Produce optional diagnosis summary tables
- Produce optional pharmacy summary tables
- Export all results as .tsv, .xlsx, and ID list files

The program is currently used in the Translational Neurogenetics Lab at Lund University for:
- General cohort inspection
- Phenotype stratification
- Longitudinal diagnosis analyses
- Cross-table validation and consistency checks
- Polygenic risk score analyses
- Medication analyses

------------------------------------------------------------------------------------------------------------------------------------------------------

# Supported input datasets

The pipeline currently supports the following datasets:

- QuestionnaireData_N1864_FINAL_CLEANED_210621	(Questionnaire / phenotype data, qdat)
- UT_R_LMED_14691_2021							(Medication collections registry, pdat )
- UT_R_PAR_SV_14691_2021						(Hospital diagnosis registry, hdat )  
- UT_R_PAR_OV_14691_2021						(Outpatient/doctoral visit diagnosis registry, vdat)  

Support for the following optional datasets is provisional until the files are received and can be tested:
- MPBC_Analyses_info_2026.csv					(Data availability metadata, mdat)
- Filename to be confirmed						(Parkinson’s registry, prdat)
- Filename to be confirmed						(Diabetes registry, drdat)
- Filename to be confirmed						(Death registry, ddat)

For efficiency purposes the abbreviations in parentheses are used in the script and throughout this README.  
hvdat refers to the combined vdat and hdat data.

------------------------------------------------------------------------------------------------------------------------------------------------------

# Requirements

## Python packages

- pandas
- numpy
- openpyxl

Install with:
```bash 
pip install pandas numpy openpyxl
```

------------------------------------------------------------------------------------------------------------------------------------------------------

# Usage

## Basic command
```bash
python MPBCpipe.py -q qdat.csv -cat categories.json -cond conditions.json
```
## Full example
```bash
python MPBCpipe.py \
-q qdat.csv \
-p pdat.txt \
-hd hdat.txt \
-v vdat.txt \
-m mdat.csv \
-pr prdat.csv \
-dr drdat.csv \
-d ddat.txt \
-cat categories.json \
-cond conditions.json
```
## Example with optional flags and example flag arguments
```bash
python MPBCpipe.py \
-q qdat.csv \
-p pdat.txt \
-hd hdat.txt \
-v vdat.txt \
-cat categories.json \
-cond conditions.json \
-o PD_patients \
-s Age_Diagnosis StudieID \
-pt after \
-dt Diabetes
```
------------------------------------------------------------------------------------------------------------------------------------------------------

# Command line arguments

## Required arguments
``` -cat, --categories    ``` JSON file specifying output columns/categories  
``` -cond, --conditions   ``` JSON file specifying filtering conditions

## Input data files
``` -q, --qdat    ``` Questionnaire dataset  
### Optional:  
``` -p, --pdat    ``` Pharmacy dataset  
``` -hd, --hdat    ``` Hospital diagnosis dataset  
``` -v, --vdat    ``` Doctoral/outpatient diagnosis dataset  
```-m, --mdat    ``` Data availability metadata  
```-pr, --prdat    ``` Parkinson’s registry dataset  
```-dr, --drdat    ``` Diabetes registry dataset  
```-d, --ddat    ``` Death registry dataset  

## Optional output & processing flags

``` -o, --output    ``` Prefix added to all generated output files  
``` -s, --sort    ``` Columns to sort the final output table by  
``` -pt, --pharma    ``` Generate pharmacy summary table  
``` -ptf, --pharmafiltered    ``` Generate filtered pharmacy summary table  
``` -dt, --diagnosis    ``` Generate diagnosis summary table  

------------------------------------------------------------------------------------------------------------------------------------------------------

# Flag details & examples

## -o

Adds a prefix to all output files.  
Example: ``` -o Parkinsons_subset    ```   
Produces files such as:  
Parkinsons_subset_filtered_table.tsv  
Parkinsons_subset_ids_list.tsv

## -s

Sorts the final output table vertically by one or more columns.  
Syntax: ``` -s column1 column2 column3    ```  
The first column is the primary sort variable, the second is the secondary sort variable, etc.  
Example: ``` -s Age_Diagnosis StudieID    ```  
Important: Sort columns must also be included in the categories JSON file.

## -pt

Generates a pharmacy summary table (described in further detail under [Pharmacy summary table](#pharmacy-summary-table)).  
Optional arguments:  
``` upto ```  
``` at ```  
``` after ```  
These define filtering relative to inclusion year.
Example: ``` -pt after    ``` 

## -ptf

Same as -pt, but restricts the displayed output to pharmacy entries matching the requested subnamn and/or ATC conditions.  
Example: ``` -ptf after ```  
Important: At least one subnamn or ATC condition must be specified in the conditions JSON file.  
Important: ```-pt``` and ```-ptf``` cannot be used simultaneously.

## -dt

Generates a diagnosis summary table (described in further detail under [Diagnosis summary table](#diagnosis-summary-table)).  
Optional arguments can specify qdat diagnosis columns to be included.  
Example: ```-dt Diabetes    ```  
Example with multiple arguments: ``` -dt Diabetes Depression    ```  

------------------------------------------------------------------------------------------------------------------------------------------------------

# Output files

The pipeline generates the following output files as .tsv and excel files:

- Main filtered output table: filtered_table.tsv/xlsx
- Included patient IDs: ids_list.tsv/xlsx  

Optional outputs:  

- Pharmacy summary table: pharma_summary_table.tsv/xlsx
- Diagnosis summary table: diagnosis_summary_table.tsv/xlsx  

------------------------------------------------------------------------------------------------------------------------------------------------------

# JSON configuration files

The pipeline requires two JSON files:

categories.json  
conditions.json

Their structuring and use are described in the following below.  
Example files are provided on GitHub and can be adjusted easily.

------------------------------------------------------------------------------------------------------------------------------------------------------

# Categories JSON file

The categories JSON defines which columns should appear in the final output table.
The file contains a simple dictionary with dataset names as keys and lists of column names as items:

## Basic structure
```
{
  "qdat": [],
  "pdat": [],
  "hvdat": [],
  "mdat": [],
  "prdat": [],
  "drdat": [],
  "ddat": []
}
``` 
qdat: Questionnaire data  
pdat: Medication collections data  
hvdat: In- and outpatient data  
mdat: Data availability metadata  
prdat: Parkinson’s registry data  
drdat: Diabetes registry data  
ddat: Death registry data

## Example:
```
{
  "qdat":
  ["StudieID",
  "Diagnoses_till_incl_1y"],

  "pdat":
  ["ATC",
  "produkt"],

  "hvdat":
  ["hdia",
  "all_diagnoses"],
  
  "mdat": [],
  "prdat": [],
  "drdat": [],
  "ddat": []
}
```
## Important Notes

Always include all dataset keys shown in the basic structure. If no columns are requested from a table, leave its list empty (```[]```).  
"StudieID" is included automatically and does not need to be listed.  
The file can contain additional column names (not present in the original data sets).  
These are generated by the program based on data stratification within and across tables (described in detail under [Additionally generated columns](#additionally-generated-columns)).

------------------------------------------------------------------------------------------------------------------------------------------------------

# Conditions JSON file

The conditions JSON defines which individuals are included in the final output table.  
The file contains nested dictionaries with dataset names as top-level keys with dictionaries as items.  
These nested dictionaries contain column names as keys and again dictionaries as items,  
which contain "type" as a key with a string as the item followed by "values" as a key and a list as the item.  
The nesting represents the structure:  
dataset --> column/category --> condition imposed on it

## Basic structure
```
{
  "qdat": {},
  "pdat": {},
  "hvdat": {},
  "mdat": {},
  "prdat": {},
  "drdat": {},
  "ddat": {}
}
```
qdat: Questionnaire data  
pdat: Medication collections data  
hvdat: In- and outpatient data  
mdat: Data availability metadata  
prdat: Parkinson’s registry data  
drdat: Diabetes registry data  
ddat: Death registry data  

Always include all dataset keys shown in the basic structure. If no conditions apply to a table, leave its dictionary empty (```{}```).  
If no conditions are required leave the dictionary empty as seen in the basic structure above.

## Condition setting format

To set a condition the user needs to specify the "type" of condition under the key "type".  
Supported types are:  
```string```  
```range```  
```values```  

Example:
```
{
  "type": "range",
  "values": [5, 10]
}
```
For datasets with multiple rows per patient, numeric filters include a patient if any of their entries matches the condition. For a range, the same value must meet both limits.

### Values conditions

Used for numerical values filtering, e.g., to include individuals at specific Hoehn&Yahr stages.

Basic example:
```
{
  "Hoehn_Yahr": {
    "type": "values",
	"values": [3, 5]
  }
}
```
Filters for all individuals that have Hoehn&Yahr stage of 3 OR 5.

### Range conditions

Used for numerical range filtering, e.g., to include any individuals within an age range.

Basic example:
```
{
  "type": "range",
  "values": [20, 40]
}
```
Where the outer limit values, 20 and 40, are included in the selected range.

#### Supported operators:
```>=```  
```<=```  
```>```  
```<```  
Example:
```
{
  "Age_Diagnosis": {
    "type": "range",
    "values": ["<=", 40]
  }
}
```
Filters for all individuals that received their diagnosis at 40 or younger.

### String conditions

Used for text matching, e.g., diagnosis or medication codes.  
Capable of regex matching.  
Patterns match anywhere within an entry, e.g., "Levodopa" also matches longer entries containing that text.  
Use "^Levodopa$" for an exact match or "^N06A" to match entries starting with N06A.

Basic example:
```
{
  "hvdat": {
    "all_diagnoses": {
      "type": "string",
      "values": ["G20"]
    }
  }
}
```
Filters for individuals having "G20" in "all_diagnoses" (an hvdat column).

#### Match to exclude:

Individuals can also be EXCLUDED from the final table by matching a condition.  
To exclude if a string is matched, begin the string with: "!"  
Example:``` ["!G20"]```  
Filters for individuals NOT having G20.

#### Multiple match conditions:

Match any - Example:```["G20", "E11"]```  
Filters for all individuals containing G20 AND/OR E11.

Match both - Example:```["&", "G20", "E11"]```  
Filters for all individuals containing G20 AND E11.  
If all entries must match, begin the list with: "&"  

Complex combination - Example:```["&", "G20", "^E", "!E11"]```  
Filters for all individuals that have G20 AND have any diagnosis starting with E, but NOT E11.

#### Special Conditions:

any:  
Include patients with at least one recorded entry.  
Example:
```
{
  "produkt": {
    "type": "string",
    "values": ["any"]
  }
}
```
## Example condition JSON
```
{
  "qdat": {
  },
  "pdat": {
    "ATC": {
      "type": "string",
      "values": ["^C05"]
    }
  },
  "hvdat": {
    "all_diagnoses": {
      "type": "string",
      "values": ["G20"]
    }
  },
  "mdat": {},
  "prdat": {},
  "drdat": {},
  "ddat": {}
}
```
------------------------------------------------------------------------------------------------------------------------------------------------------

# Additionally generated columns

The pipeline can generate additional derived columns when diagnosis data (hdat and/or vdat) is provided.  
The columns can be requested by simply including them in the categories or conditions JSON file.  
Presented below: Columns, their content, and under which key to include in the JSON file.

## Diagnosis related
```all_diagnoses```					All diagnoses an individual received combined into one column; hvdat  
```G20_Yrs_before_incl```			Years between inclusion and the closest G20 diagnosis before; qdat  
```E11_Yrs_before_incl```			Same for E11; qdat  
```G20_Yrs_after_incl```			Years between inclusion and the closest G20 diagnosis after; qdat  
```E11_Yrs_after_incl```			Same for E11; qdat  
```Diagnoses_at_incl_Ny```			Diagnoses within N years before or after the inclusion year; qdat  
```Diagnoses_till_incl_Ny```		Diagnoses recorded up to inclusion year+N inclusive; qdat  
```Diagnoses_after_incl_Ny```		Diagnoses recorded after inclusion year+N; qdat

For the years between inclusion and last/next diagnosis, the gaps are calculated using whole calendar years as no exact inclusion dates are available.  
```0``` indicates inclusion and diagnosis occurred within the same year and their order is unknown.  
```NA``` indicates no matching diagnosis was found on that side.  

For the latter three listed above, replace N with a non-negative integer, for example: ```Diagnoses_at_incl_1y```  
qdat inclusion years vary by individual. The program automatically adjusts for this for each individual.  
The diagnoses listed are based on hdat and vdat, not questionnaire answers.

## G20 and E11 discrepancies
```G20_Discrepancy``` / ```E11_Discrepancy```		Questionnaire and registry data disagree;	qdat  
```G20_hvdatOnly``` 	/ ```E11_hvdatOnly```		Diagnosis in hvdat but not in qdat;			qdat  
```G20_qdatOnly``` 	/ ```E11_qdatOnly```			Diagnosis in qdat but not in hvdat;			qdat

The program can compare G20 (Parkinsons) and E11 (Diabetes) diagnoses for an individual in qdat to the doctoral diagnoses in hvdat.  
In qdat, G20 is represented by "PHENO", E11 by "Diabetes".  
In the output table 1 indicates that the named condition is met, 0 that it is not.  

Deviations can occur for several reasons including:
- An individuals self-perception varies from doctorally "approved" diagnoses
- An individual is aware of a condition but has not been to a medical professional to receive an official diagnosis
- A diagnosis can be present before inclusion in the questionnaire (hence appearing among the hvdat diagnoses) but is no longer present at the time of inclusion (hence not stated by the individual as such)
- A diagnosis is only given after inclusion in qdat. The individual might have only noticed or developed the condition at a later state.
- An individual has received the diagnosis doctorally but not within the time span covered by the hvdat data set.

Example for filtering for G20_Discrepancy in the conditions JSON file:
```
{
  "qdat": {
    "G20_Discrepancy": {
      "type": "values",
      "values": [1]
    }
  },
  "pdat": {},
  "hvdat": {},
  "mdat": {},
  "prdat": {},
  "drdat": {},
  "ddat": {}
}
```
------------------------------------------------------------------------------------------------------------------------------------------------------

# Pharmacy summary table

The optionally generated pharmacy summary table:
- Gives a medication-focussed overview of the filtered data
- Displays each medication (based on substance name ("subnamn")) collected by an individual from the pharmacy in a separate row, together with information on the number of collections, each collection date, and the overall time span of these

## Filtering medications displayed

The user can request the table to list all or list only the medications that the cohort was filtered by using subnamn and/or ATC.  
```-pt``` table displays all medications the filtered individuals collected at the pharmacy    
```-ptf``` table displays only the medications matching the requested subnamn and/or ATC conditions  
If both conditions (subnamn & ATC) are specified, a medication is displayed if either or both match.  

E.g., if the data was filtered for only individuals that received Levodopa and/or Metformin,  
```-pt``` generates a table showing all medications these individuals received,  
```-ptf``` generates a table with only the Levodopa and Metformin rows for these individuals

## Filtering relative to inclusion year in qdat

The pharmacy table can also be filtered to include only medications collected before, around, or after the year an individual was included in qdat.

Modes:
- all (default):	All available pharmacy data is included
- upto:	Only includes medication collections occurring up to inclusion +1 year
- at: Only includes medication collections occurring at inclusion +-1 year
- after: Only includes medication collections occurring after the inclusion year

Example:  ```-ptf upto```  

------------------------------------------------------------------------------------------------------------------------------------------------------

# Diagnosis summary table

The optionally generated diagnosis summary table:
- Gives a diagnosis-focussed overview of the filtered data
- Compares questionnaire diagnoses with diagnosis registry data
- Displays each diagnosis an individual received in a separate row, together with information on  
  deviations from qdat, selected qdat columns, number of times diagnosed, each diagnosis date, the overall time span of these

## Additionally displayed qdat columns

The user can display specific additional diagnoses columns from qdat by adding the column header after the -dt flag in the command line.  
Pheno_G20 is always included. When generated, G20 and E11 discrepancy columns are included automatically.

Example:
```-dt Depression Asthma```  
Will include the Depression and the Asthma columns from qdat in the final diagnosis summary table.

------------------------------------------------------------------------------------------------------------------------------------------------------

# Error handling

The script checks for:
- Empty results (no individuals meeting the user-defined filtering conditions)
- Missing required datasets
- Conditions or categories referencing unavailable datasets
- Simultaneous use of ```-pt``` and ```-ptf```
- Use of ```-ptf``` without a subnamn or ATC condition
- No pharmacy entries remaining after patient selection and time filtering

The program prints user-friendly error messages with explanations and/or instructions for how to meet the requirements.

Examples:  
Using ```-pt``` without pdat  
Using diagnosis-derived columns without diagnosis data  
Using both ```-pt``` and ```-ptf```  

------------------------------------------------------------------------------------------------------------------------------------------------------

# Important notes

- Always include all dataset keys shown in the basic structures of both JSON files. Keep unused sections empty (```[]``` for categories JSON, ```{}``` for conditions JSON).
- Column names must match the input or generated column names exactly, including capitalisation.
- hdat and vdat are automatically merged into hvdat.

------------------------------------------------------------------------------------------------------------------------------------------------------
