# Stock Data

`StocksDataClient` retrieves stock market data. Robinhood currently serves all of it without authentication, so calling `login()` first is optional.

```python
from robinhood_client import StockQuotesRequest, StocksDataClient

client = StocksDataClient()
quotes = client.get_quotes(StockQuotesRequest(symbols=["AAPL", "MSFT"]))
```

| Method | Request | Returns |
| --- | --- | --- |
| `get_quotes` | `StockQuotesRequest(symbols)` | `list[StockQuote]` |
| `get_historicals` | `StockHistoricalsRequest(symbols, interval, span, bounds)` | `list[StockHistoricals]` |
| `get_fundamentals` | `StockFundamentalsRequest(symbols)` | `list[StockFundamentals]` |
| `get_earnings` | `StockEarningsRequest(symbol)` | `list[StockEarnings]` |
| `get_ratings` | `StockRatingsRequest(symbol)` | `StockRatings` |
| `get_instruments` | `InstrumentsRequest(symbols)` | `list[Instrument]` |
| `search_instruments` | `InstrumentSearchRequest(query)` | `PaginatedResult[Instrument]` |

## Symbols

Symbols can be in any case, and duplicates are removed. Requests with many symbols are split into batches that Robinhood accepts.

Methods that take several symbols return results in the order requested. Unknown symbols are left out and logged as a warning, so match results by their `symbol` rather than by position.

## Numbers and dates

Prices, volumes and ratios are `Decimal`, which keeps the exact value Robinhood sent. Convert them with `float()` if you need to, for example to use them with a charting library.

Dates are `date` and times are `datetime` in UTC. Robinhood sends some times in nanoseconds, which are cut off to microseconds.

## Historical prices

Robinhood only accepts some combinations of `interval` and `span`. With the default `regular` bounds, these work:

| Interval | Spans |
| --- | --- |
| `5minute`, `10minute` | `day`, `week` |
| `hour` | `day`, `week`, `month`, `3month` |
| `day` | `week`, `month`, `3month`, `year`, `5year` |
| `week` | `month`, `3month`, `year`, `5year` |
| `month` | `3month`, `year`, `5year` |

The other bounds are `extended`, `trading`, `24_5` and `24_7`. They accept different combinations. For example, `15second` bars are available for a span of `hour` with `extended`, `24_5` and `24_7`.

## Errors

A failed request raises `RobinhoodAPIError`, which has the HTTP response, if there was one, in `response`. `get_earnings` and `get_ratings` also raise it when the symbol is unknown.

```python
from robinhood_client import RobinhoodAPIError, StockHistoricalsRequest

try:
    client.get_historicals(
        StockHistoricalsRequest(symbols=["AAPL"], interval="5minute", span="5year")
    )
except RobinhoodAPIError as error:
    print(error)  # ... "5year" is not a valid choice. ... (Status: 400)
```
