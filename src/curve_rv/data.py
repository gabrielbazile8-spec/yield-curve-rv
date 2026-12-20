"""Official euro-area rates from the ECB Data Portal (no API key needed)."""
from __future__ import annotations

from io import StringIO

import pandas as pd
import requests

API = "https://data-api.ecb.europa.eu/service/data"
MATURITIES = ["3M", "6M", "1Y", "2Y", "3Y", "5Y", "7Y", "10Y", "15Y", "20Y", "30Y"]


def _get(key: str) -> pd.Series:
    resp = requests.get(f"{API}/{key}?format=csvdata&detail=dataonly", timeout=180)
    resp.raise_for_status()
    df = pd.read_csv(StringIO(resp.text))
    s = pd.Series(df["OBS_VALUE"].to_numpy(dtype=float), index=pd.to_datetime(df["TIME_PERIOD"].astype(str)))
    return s.dropna().sort_index()


def aaa_spot(maturity: str) -> pd.Series:
    """Euro-area AAA government spot rate (Svensson model), daily, %."""
    return _get(f"YC/B.U2.EUR.4F.G_N_A.SV_C_YM.SR_{maturity}").rename(maturity)


def aaa_curve() -> pd.DataFrame:
    return pd.concat([aaa_spot(m) for m in MATURITIES], axis=1)


def ten_year(country: str) -> pd.Series:
    """Long-term (10y) government bond yield used for EMU convergence, monthly, %."""
    return _get(f"IRS/M.{country}.L.L40.CI.0000.EUR.N.Z").rename(country)


def source_urls() -> dict[str, str]:
    return {
        "AAA curve (YC)": "https://data.ecb.europa.eu/data/datasets/YC",
        "10y yields (IRS)": "https://data.ecb.europa.eu/data/datasets/IRS",
    }
