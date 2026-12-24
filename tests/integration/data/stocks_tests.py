"""Integration tests for stock data. These don't need credentials."""

import pytest

from robinhood_client.common.exceptions import RobinhoodAPIError
from robinhood_client.common.schema import Instrument
from robinhood_client.data.requests import (
    InstrumentSearchRequest,
    InstrumentsRequest,
    StockEarningsRequest,
    StockFundamentalsRequest,
    StockHistoricalsRequest,
    StockQuotesRequest,
    StockRatingsRequest,
)
from robinhood_client.data.stocks import StocksDataClient

UNKNOWN = "ZZZZNOTREAL"


@pytest.fixture(scope="module")
def stocks_client():
    """Fixture that provides a StocksDataClient that isn't logged in."""
    return StocksDataClient()


def test_get_quotes(stocks_client: StocksDataClient):
    request = StockQuotesRequest(symbols=["msft", UNKNOWN, "AAPL"])
    quotes = stocks_client.get_quotes(request)
    assert [quote.symbol for quote in quotes] == ["MSFT", "AAPL"]
    assert all(quote.last_trade_price > 0 for quote in quotes)


def test_get_quotes_all_unknown(stocks_client: StocksDataClient):
    assert stocks_client.get_quotes(StockQuotesRequest(symbols=[UNKNOWN])) == []


def test_get_fundamentals(stocks_client: StocksDataClient):
    request = StockFundamentalsRequest(symbols=["SPY", UNKNOWN, "AAPL"])
    fundamentals = stocks_client.get_fundamentals(request)
    assert [stock.symbol for stock in fundamentals] == ["SPY", "AAPL"]
    assert "Apple" in fundamentals[1].description


def test_get_historicals(stocks_client: StocksDataClient):
    request = StockHistoricalsRequest(
        symbols=["MSFT", UNKNOWN, "AAPL"], interval="day", span="month"
    )
    historicals = stocks_client.get_historicals(request)
    assert [stock.symbol for stock in historicals] == ["MSFT", "AAPL"]
    assert all(stock.historicals for stock in historicals)


def test_get_historicals_unsupported_combination(stocks_client: StocksDataClient):
    request = StockHistoricalsRequest(
        symbols=["AAPL"], interval="5minute", span="5year"
    )
    with pytest.raises(RobinhoodAPIError, match="not a valid choice"):
        stocks_client.get_historicals(request)


def test_get_earnings(stocks_client: StocksDataClient):
    earnings = stocks_client.get_earnings(StockEarningsRequest(symbol="AAPL"))
    assert earnings
    assert all(quarter.symbol == "AAPL" for quarter in earnings)


def test_get_ratings(stocks_client: StocksDataClient):
    ratings = stocks_client.get_ratings(StockRatingsRequest(symbol="AAPL"))
    assert ratings.summary.num_buy_ratings > 0


def test_get_instruments(stocks_client: StocksDataClient):
    request = InstrumentsRequest(symbols=["MSFT", UNKNOWN, "AAPL"])
    instruments = stocks_client.get_instruments(request)
    assert [instrument.symbol for instrument in instruments] == ["MSFT", "AAPL"]


def test_search_instruments(stocks_client: StocksDataClient):
    result = stocks_client.search_instruments(InstrumentSearchRequest(query="apple"))
    assert all(isinstance(instrument, Instrument) for instrument in result.results)
    assert "AAPL" in [instrument.symbol for instrument in result.results]
