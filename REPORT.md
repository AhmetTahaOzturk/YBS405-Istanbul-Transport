# Project Report – Public Transport Usage Patterns in Istanbul

**Data:** İBB Hourly Public Transport Data Set, March 2024 (1–21 Mar) and July 2024 (1–11 Jul): 18.5 M raw rows, 219.9 M validations over 32 full days. **Tools:** Python (pandas, matplotlib), Power BI, GitHub.

## Key findings
1. **Two commuter peaks on weekdays.** Weekday ridership peaks at 08:00 (~680 k validations/day) and 17:00–18:00 (~674 k / 670 k). Weekends have one broad afternoon peak (17:00, ~445 k) and no morning rush. (charts/01)
2. **Weekends are about 29 % quieter.** Average daily validations: Mon–Fri 7.25–7.60 M, Sat 5.96 M, Sun 4.60 M; Friday is the busiest day, Sunday the quietest. (charts/02)
3. **Road and rail carry almost everything.** Road 54.0 %, rail 43.5 %, marine 2.5 % of validations. (charts/03, 04)
4. **Busiest lines:** Metrobus "34" (21.5 M), Marmaray (19.0 M), M2 (14.4 M), T1 (10.5 M), M1 (10.5 M), M4, M5, M7, T4, 34A. Rail and BRT lines dominate the top 10. (charts/05)
5. **Summer is lighter.** Average weekday ridership fell from 7.88 M (March) to 6.61 M (July), −16 %; weekend fell from 5.42 M to 4.87 M, −10 %. The weekday drop is larger, consistent with school and holiday effects. (charts/08)

## Limitations
- The published monthly files for these months stop mid-month (March at 22 Mar, July at 12 Jul), so the study uses the complete days available, not full months; the March and July comparison covers different parts of each month.
- Only two months were analysed; a full-year trend would need more files.
- The `town` column does not look like the district where the trip happened (Bakırköy holds ~31 % of all validations), so district results (charts/06) should be treated as indicative only and are not used in the conclusions.
- A validation is not a unique person; transfers count each boarding.

## Links (fill in)
- GitHub repository: <add link>
- Power BI public view: <add link>
