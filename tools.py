import requests
import yfinance as yf

# ----------------------------
# COUNTRY → CURRENCY MAPPING
# ----------------------------
COUNTRY_CURRENCY = {
    "Japan": ("Japanese Yen", "JPY"),
    "India": ("Indian Rupee", "INR"),
    "United States": ("US Dollar", "USD"),
    "US": ("US Dollar", "USD"),
    "South Korea": ("South Korean Won", "KRW"),
    "China": ("Chinese Yuan", "CNY"),
    "UK": ("British Pound Sterling", "GBP"),
    "United Kingdom": ("British Pound Sterling", "GBP"),
}

# ----------------------------
# STOCK EXCHANGE + INDEX DATA (Yahoo Finance tickers)
# Notes:
# - TOPIX index is not always reliably available via yfinance,
#   so we use a TOPIX ETF proxy ticker 1306.T (NEXT FUNDS TOPIX ETF).
# ----------------------------
COUNTRY_STOCK_DATA = {
    "Japan": {
        "exchange": "Tokyo Stock Exchange",
        "hq": "Tokyo Stock Exchange, Tokyo, Japan",
        "indices": {
            "Nikkei 225": "^N225",
            "TOPIX (ETF proxy: 1306.T)": "1306.T",
        },
    },
    "India": {
        "exchange": "Bombay Stock Exchange / NSE",
        "hq": "Bombay Stock Exchange, Mumbai, India",
        "indices": {
            "Sensex": "^BSESN",
            "Nifty 50": "^NSEI",
        },
    },
    "United States": {
        "exchange": "New York Stock Exchange",
        "hq": "New York Stock Exchange, New York, USA",
        "indices": {
            "S&P 500": "^GSPC",
            "Dow Jones": "^DJI",
            "NASDAQ": "^IXIC",
        },
    },
    "US": {
        "exchange": "New York Stock Exchange",
        "hq": "New York Stock Exchange, New York, USA",
        "indices": {
            "S&P 500": "^GSPC",
            "Dow Jones": "^DJI",
            "NASDAQ": "^IXIC",
        },
    },
    "South Korea": {
        "exchange": "Korea Exchange",
        "hq": "Korea Exchange, Busan, South Korea",
        "indices": {
            "KOSPI": "^KS11",
        },
    },
    "China": {
        "exchange": "Shanghai Stock Exchange",
        "hq": "Shanghai Stock Exchange, Shanghai, China",
        "indices": {
            "SSE Composite": "000001.SS",
        },
    },
    "UK": {
        "exchange": "London Stock Exchange",
        "hq": "London Stock Exchange, London, UK",
        "indices": {
            "FTSE 100": "^FTSE",
        },
    },
    "United Kingdom": {
        "exchange": "London Stock Exchange",
        "hq": "London Stock Exchange, London, UK",
        "indices": {
            "FTSE 100": "^FTSE",
        },
    },
}


def normalize_country(country: str) -> str:
    c = (country or "").strip()
    if c.lower() in ["usa", "u.s.", "u.s.a", "united states of america"]:
        return "United States"
    if c.lower() in ["u.k.", "england", "great britain", "britain"]:
        return "United Kingdom"
    return c.title() if c else c


# ----------------------------
# GET OFFICIAL CURRENCY
# ----------------------------
def get_currency(country: str):
    country = normalize_country(country)
    return COUNTRY_CURRENCY.get(country, None)


# ----------------------------
# GET REAL-TIME EXCHANGE RATES (NO KEY)
# Uses ExchangeRate-API open endpoint:
# https://open.er-api.com/v6/latest/{BASE}
# ----------------------------
def get_exchange_rates(base_currency: str):
    base_currency = (base_currency or "").strip().upper()
    if not base_currency:
        return {"error": "Base currency is empty"}

    url = f"https://open.er-api.com/v6/latest/{base_currency}"
    try:
        res = requests.get(url, timeout=20)
    except Exception as e:
        return {"error": f"Exchange rate request failed: {e}"}

    if res.status_code != 200:
        return {"error": f"Exchange rate API failed: HTTP {res.status_code}"}

    data = res.json()
    rates = data.get("rates", {}) or {}

    # Return only what the lab needs
    wanted = {}
    for sym in ["USD", "INR", "GBP", "EUR"]:
        wanted[sym] = rates.get(sym, "Data unavailable")

    return wanted


# ----------------------------
# GET STOCK INDEX VALUES (Yahoo Finance via yfinance)
# ----------------------------
def get_index_values(country: str):
    country = normalize_country(country)
    stock_info = COUNTRY_STOCK_DATA.get(country)
    if not stock_info:
        return None

    results = {}
    for index_name, ticker in stock_info["indices"].items():
        try:
            t = yf.Ticker(ticker)
            hist = t.history(period="1d")
            if hist is not None and not hist.empty:
                latest_close = float(hist["Close"].iloc[-1])
                results[index_name] = round(latest_close, 2)
            else:
                results[index_name] = "Data unavailable"
        except Exception:
            results[index_name] = "Data unavailable"

    return results


def get_stock_exchange_info(country: str):
    country = normalize_country(country)
    return COUNTRY_STOCK_DATA.get(country, None)


# ----------------------------
# GOOGLE MAPS PIN (NO KEY)
# ----------------------------
def get_maps_link(location: str):
    q = (location or "").strip().replace(" ", "+")
    return f"https://www.google.com/maps/search/?api=1&query={q}"

