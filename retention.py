"""Run with Python 3.12. Optionally pass the UCI Online Retail ZIP as argv[1]."""
import io
import sys
import zipfile
from pathlib import Path
from urllib.request import urlopen

import duckdb
import pandas as pd

SOURCE = "https://archive.ics.uci.edu/static/public/352/online+retail.zip"

# First observed purchase month anchors the cohort. DISTINCT collapses invoice lines.
SQL = """
with active as (
    select distinct CustomerID as customer, date_trunc('month', InvoiceDate) as month
    from orders
    where CustomerID is not null and Quantity > 0 and UnitPrice > 0
      and not starts_with(InvoiceNo::varchar, 'C')
      and InvoiceDate < date '2011-12-01'
), relative as (
    select customer, month, min(month) over (partition by customer) as cohort
    from active
), counts as (
    select cohort, date_diff('month', cohort, month) as age, count(*) as buyers
    from relative group by all
), sizes as (
    select cohort, buyers as cohort_size from counts where age = 0
), observable as (
    select cohort, cohort_size, age
    from sizes, range(0, 12) m(age)
    where cohort + age * interval '1 month' < date '2011-12-01'
)
select cohort, age, cohort_size, coalesce(buyers, 0) as buyers,
       coalesce(buyers, 0)::double / cohort_size as retention
from observable left join counts using (cohort, age)
order by cohort, age
"""


def load(path=None):
    raw = Path(path).read_bytes() if path else urlopen(SOURCE, timeout=90).read()
    with zipfile.ZipFile(io.BytesIO(raw)) as archive:
        return pd.read_excel(io.BytesIO(archive.read("Online Retail.xlsx")), engine="calamine")


def analyze(frame):
    with duckdb.connect() as db:
        db.register("orders", frame)
        result = db.sql(SQL).df()
    assert result.loc[result.age == 0, "retention"].eq(1).all()
    assert result.retention.between(0, 1).all()
    assert not result.duplicated(["cohort", "age"]).any()
    return result


def report(result):
    import streamlit as st
    st.set_page_config(page_title="Repeat buyers", layout="wide")
    st.title("When do customers return?")
    st.caption("UCI Online Retail · Dec 2010 through Nov 2011 · Positive purchases with known customer IDs")
    age = st.slider("Months after first observed purchase", 1, 11, 1)
    observed = result[result.age == age]
    a, b, c = st.columns(3)
    a.metric("Eligible buyers", f"{observed.cohort_size.sum():,}")
    b.metric("Returning buyers", f"{observed.buyers.sum():,}")
    c.metric("Weighted retention", f"{observed.buyers.sum()/observed.cohort_size.sum():.1%}")
    st.subheader("Retention by first purchase month")
    st.caption("Blank cells are outside the observation window. Customers may skip months and return later.")
    table = result.pivot(index="cohort", columns="age", values="retention")
    table.index = table.index.strftime("%b %Y")
    st.dataframe(table.iloc[:, 1:].style.background_gradient(cmap="BuGn", axis=None, vmin=0,
                 vmax=.5).format("{:.1%}", na_rep=""), height=480)
    st.download_button("Download cohorts", result.to_csv(index=False), "cohorts.csv")


if __name__ == "__main__":
    from streamlit.runtime import exists
    if exists():
        import streamlit as st
        report(st.cache_data(analyze)(st.cache_data(load)()))
    else:
        frame = load(sys.argv[1] if len(sys.argv) > 1 else None)
        data = analyze(frame)
        print(len(frame), "source rows")
        data.to_csv("cohorts.csv", index=False)
        summary = data.groupby("age")[["buyers", "cohort_size"]].sum()
        print(summary.assign(rate=summary.buyers / summary.cohort_size))
