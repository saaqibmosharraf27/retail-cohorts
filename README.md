# When do customers buy again?

**23.7% of eligible shoppers returned the next calendar month.** That is 940 of 3,974 identified buyers in the [UCI Online Retail dataset](https://doi.org/10.24432/C5BW33). The largest cohort changes the headline. Excluding shoppers first seen in December 2010 lowers the rate to 19.9%.

## Retention by first observed order

Each cell counts distinct customers who purchased in that month, divided by the original cohort. Customers can skip months. The final month of the source is incomplete, so the analysis ends in November 2011.

| Cohort | Buyers | Month 1 | Month 2 | Month 3 | Month 6 |
| --- | ---: | ---: | ---: | ---: | ---: |
| Dec 2010 | 885 | 36.6% | 32.3% | 38.4% | 36.3% |
| Jan 2011 | 417 | 22.1% | 26.6% | 23.0% | 24.7% |
| Feb 2011 | 380 | 18.7% | 18.7% | 28.4% | 25.3% |
| Mar 2011 | 452 | 15.0% | 25.2% | 19.9% | 26.8% |
| Apr 2011 | 300 | 21.3% | 20.3% | 21.0% | 21.7% |
| May 2011 | 284 | 19.0% | 17.3% | 17.3% | 26.4% |
| Jun 2011 | 242 | 17.4% | 15.7% | 26.4% | — |
| Jul 2011 | 188 | 18.1% | 20.7% | 22.3% | — |
| Aug 2011 | 169 | 20.7% | 24.9% | 24.3% | — |
| Sep 2011 | 299 | 23.4% | 30.1% | — | — |
| Oct 2011 | 358 | 24.0% | — | — | — |
| Nov 2011 | 323 | — | — | — | — |

December is the beginning of the data window, so its buyers may include existing customers. The jump to 50.3% in month 11 represents that one group alone. Compare cohorts over a common horizon before attributing a change to an acquisition campaign.

## From invoices to a dashboard

[Open the Python and SQL](retention.py). DuckDB filters 541,909 line items to positive purchases with identified customers, collapses repeated customer-months, then uses a window function to find each shopper’s first observed month. A calendar grid distinguishes zero returners from months that cannot yet be observed.

The workbook contains purchases and cancellations. There are no page views or shopping-cart events, so the analysis can measure repeat buying but cannot estimate checkout abandonment.

## Run locally

Use Python 3.12 and a fresh environment. The first command installs the dependencies. The script downloads the workbook, validates the table and exports a CSV. The dashboard adds a month selector, cohort heat map and download button.

```bash
python -m pip install pandas==2.2.3 python-calamine duckdb streamlit matplotlib
python retention.py
python -m streamlit run retention.py
```

For an offline export, run `python retention.py path/to/online+retail.zip`. The script checks month-zero retention, bounds and unique cohort-month keys.

Source: Daqing Chen, *Online Retail* (2015), UCI Machine Learning Repository, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Figures are derived from the original workbook. Built with AI assistance.
