# Analyzing Public Transport Usage Patterns in Istanbul Using Hourly Ridership Data
YBS405 Big Data Management – Piri Reis University
Team: Ahmet Taha Öztürk (20210305033), Onur Gök (20200305015)

## Data
IBB Open Data Portal – "Hourly Public Transport Data Set" (İstanbulkart validations):
https://data.ibb.gov.tr/dataset/hourly-public-transport-data-set
Columns used: transition_date, transition_hour, transport_type_id (1 road, 2 rail, 3 marine), line_name, town, product_kind, number_of_passage, number_of_passenger.
Months analysed: March 2024 and July 2024 (raw CSVs are 1+ GB each and are NOT in this repo; download them from the link above).

## How to run
```
pip install -r requirements.txt
python analyze.py hourly_transportation_202403.csv hourly_transportation_202407.csv
```
The script reads the files in 2M-row chunks, cleans them, writes small tables to `data_aggregated/` (import these into Power BI) and charts to `charts/`; the numbers are written to `findings.txt`.

## Cleaning / transformation
- dropped rows with missing key fields, hour outside 0–23, or passengers ≤ 0 (1 row of 18.5M)
- trimmed line/district names, upper-cased district names
- kept only days with ≥ 22 hours of data (the published files end mid-month, see limitations)
- added mode name, weekday, weekday/weekend flag; aggregated to date × hour × mode

## Power BI dashboard
Import `data_aggregated/hourly_by_mode.csv` (date, hour, mode, day type, passengers) plus `line_totals.csv`, `town_totals.csv`, `prod_totals.csv`. Suggested pages: (1) hourly profile with day-type slicer, (2) mode share + mode by hour, (3) top lines, (4) fare type. Publish to web and add the public link to the report.

## Findings
See REPORT.md.
