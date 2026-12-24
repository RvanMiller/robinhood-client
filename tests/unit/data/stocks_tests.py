"""Unit tests for the StocksDataClient module."""

import json
from datetime import date, datetime, timezone
from decimal import Decimal
from unittest.mock import MagicMock, patch

import pytest
import requests
from pydantic import ValidationError

from robinhood_client.common.exceptions import RobinhoodAPIError
from robinhood_client.common.session import SessionStorage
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

BASE = "https://api.robinhood.com"


def respond(body, status=200):
    response = requests.Response()
    response.status_code = status
    response._content = json.dumps(body).encode()
    return response


def missing(*symbols):
    return respond({"missing_instruments": list(symbols)}, 404)


def quote(symbol, **overrides):
    return {
        "ask_price": "343.600000",
        "ask_size": 5,
        "venue_ask_time": "2026-12-24T13:01:31.682413489Z",
        "bid_price": "343.410000",
        "bid_size": 34,
        "venue_bid_time": "2026-12-24T13:01:31.682413489Z",
        "last_trade_price": "342.340000",
        "venue_last_trade_time": "2026-12-23T20:59:59.987102987Z",
        "last_extended_hours_trade_price": None,
        "last_non_reg_trade_price": None,
        "venue_last_non_reg_trade_time": None,
        "previous_close": "341.540000",
        "adjusted_previous_close": "341.540000",
        "previous_close_date": "2026-12-22",
        "symbol": symbol,
        "trading_halted": False,
        "has_traded": True,
        "last_trade_price_source": "nls",
        "last_non_reg_trade_price_source": "",
        "updated_at": "2026-12-24T13:01:31Z",
        "instrument": f"{BASE}/instruments/{symbol}-id/",
        "instrument_id": f"{symbol}-id",
        "state": "active",
        **overrides,
    }


def historicals(symbol, bars=1):
    bar = {
        "begins_at": "2026-12-17T00:00:00Z",
        "open_price": "326.050000",
        "close_price": "328.730000",
        "high_price": "329.900000",
        "low_price": "324.960000",
        "volume": 62634391,
        "session": "reg",
        "interpolated": False,
    }
    return {
        "quote": f"{BASE}/quotes/{symbol}-id/",
        "symbol": symbol,
        "interval": "hour",
        "span": "week",
        "bounds": "regular",
        "instrument": f"{BASE}/instruments/{symbol}-id/",
        "historicals": [bar] * bars,
        "InstrumentID": f"{symbol}-id",
    }


def instrument(symbol, **overrides):
    return {
        "id": f"{symbol}-id",
        "url": f"{BASE}/instruments/{symbol}-id/",
        "quote": f"{BASE}/quotes/{symbol}/",
        "fundamentals": f"{BASE}/fundamentals/{symbol}/",
        "splits": f"{BASE}/instruments/{symbol}-id/splits/",
        "state": "active",
        "market": f"{BASE}/markets/XNAS/",
        "name": symbol,
        "tradeable": True,
        "tradability": "tradable",
        "symbol": symbol,
        "margin_initial_ratio": "0.5000",
        "maintenance_ratio": "0.2500",
        "country": "US",
        "day_trade_ratio": "0.2500",
        "type": "stock",
        "rhs_tradability": "tradable",
        "affiliate_tradability": "tradable",
        "fractional_tradability": "tradable",
        "short_selling_tradability": "tradable",
        "default_collar_fraction": "0.05",
        "is_spac": False,
        "is_test": False,
        "ipo_access_supports_dsp": False,
        "extended_hours_fractional_tradability": False,
        "internal_halt_reason": "",
        "internal_halt_details": "",
        "internal_halt_source": "",
        "all_day_tradability": "tradable",
        "notional_estimated_quantity_decimals": 6,
        "tax_security_type": "stock",
        "reserved_buying_power_percent_queued": "0.10000000",
        "reserved_buying_power_percent_immediate": "0.05000000",
        "otc_market_tier": "",
        "car_required": False,
        "default_preset_percent_limit": "0.02",
        **overrides,
    }


@pytest.fixture
def client():
    return StocksDataClient(session_storage=MagicMock(spec=SessionStorage))


@pytest.fixture
def get():
    """Replaces the HTTP layer, so error handling in the base client is covered."""
    with patch("requests.Session.get") as mock:
        yield mock


class TestSymbols:
    def test_are_normalized_without_duplicates(self):
        request = StockQuotesRequest(symbols=[" msft", "AAPL", "MSFT"])
        assert request.symbols == ["MSFT", "AAPL"]
        assert StockEarningsRequest(symbol="brk.b ").symbol == "BRK.B"

    @pytest.mark.parametrize("symbols", [[], [""], [" "], ["AAPL,MSFT"], "AAPL"])
    def test_reject_invalid_lists(self, symbols):
        with pytest.raises(ValidationError):
            StockQuotesRequest(symbols=symbols)


class TestGetQuotes:
    def test_returns_quotes(self, client, get):
        get.return_value = respond({"results": [quote("AAPL"), quote("MSFT")]})

        quotes = client.get_quotes(StockQuotesRequest(symbols=["aapl", "msft"]))

        assert [q.symbol for q in quotes] == ["AAPL", "MSFT"]
        assert quotes[0].last_trade_price == Decimal("342.340000")
        assert quotes[0].last_extended_hours_trade_price is None
        assert quotes[0].previous_close_date == date(2026, 12, 22)
        # Python doesn't support nanoseconds, so they are cut off
        assert quotes[0].venue_ask_time == datetime(
            2026, 12, 24, 13, 1, 31, 682413, tzinfo=timezone.utc
        )
        get.assert_called_once_with(f"{BASE}/quotes/", params={"symbols": "AAPL,MSFT"})

    def test_leaves_out_and_logs_unknown_symbols(self, client, get):
        get.return_value = respond({"results": [quote("AAPL"), None, quote("MSFT")]})

        with patch("robinhood_client.data.stocks.logger") as logger:
            quotes = client.get_quotes(
                StockQuotesRequest(symbols=["AAPL", "NOPE", "MSFT"])
            )

        assert [q.symbol for q in quotes] == ["AAPL", "MSFT"]
        logger.warning.assert_called_once_with("Unknown symbols left out: %s", "NOPE")

    def test_returns_nothing_if_all_symbols_are_unknown(self, client, get):
        get.return_value = missing("NOPE")
        assert client.get_quotes(StockQuotesRequest(symbols=["NOPE"])) == []

    @pytest.mark.parametrize("status", [401, 404, 429, 500])
    def test_raises_on_http_errors(self, client, get, status):
        get.return_value = respond({"detail": "Broken."}, status)

        with pytest.raises(RobinhoodAPIError, match=rf"Broken.*Status: {status}") as e:
            client.get_quotes(StockQuotesRequest(symbols=["AAPL"]))

        assert e.value.response.status_code == status

    def test_raises_on_connection_errors(self, client, get):
        get.side_effect = requests.ConnectionError("down")
        with pytest.raises(RobinhoodAPIError, match="No response") as e:
            client.get_quotes(StockQuotesRequest(symbols=["AAPL"]))
        assert e.value.response is None

    def test_raises_rather_than_mislabel_results(self, client, get):
        get.return_value = respond({"results": [quote("MSFT")]})
        with pytest.raises(ValueError):
            client.get_quotes(StockQuotesRequest(symbols=["AAPL", "MSFT"]))


class TestGetFundamentals:
    def test_fills_in_symbols(self, client, get):
        get.return_value = respond(
            {
                "results": [
                    None,
                    {
                        "instrument": f"{BASE}/instruments/AAPL-id/",
                        "open": None,
                        "float": "14514267265.200001",
                        "pe_ratio": "38.037220",
                        "num_employees": 167000,
                    },
                ]
            }
        )

        result = client.get_fundamentals(
            StockFundamentalsRequest(symbols=["NOPE", "AAPL"])
        )

        assert [stock.symbol for stock in result] == ["AAPL"]
        assert result[0].float == Decimal("14514267265.200001")
        assert result[0].open is None
        assert result[0].dividend_per_share is None

    def test_splits_symbols_into_batches(self, client, get):
        symbols = [f"S{i}" for i in range(150)]
        fundamentals = {"instrument": f"{BASE}/instruments/id/"}
        get.side_effect = [
            respond({"results": [fundamentals] * 100}),
            respond({"results": [fundamentals] * 50}),
        ]

        result = client.get_fundamentals(StockFundamentalsRequest(symbols=symbols))

        assert [stock.symbol for stock in result] == symbols
        sent = [call.kwargs["params"]["symbols"] for call in get.call_args_list]
        assert sent == [",".join(symbols[:100]), ",".join(symbols[100:])]


class TestGetHistoricals:
    def test_sends_defaults(self, client, get):
        get.return_value = respond({"results": [historicals("AAPL")]})

        result = client.get_historicals(StockHistoricalsRequest(symbols=["AAPL"]))

        assert result[0].historicals[0].close_price == Decimal("328.730000")
        get.assert_called_once_with(
            f"{BASE}/quotes/historicals/",
            params={
                "symbols": "AAPL",
                "interval": "hour",
                "span": "week",
                "bounds": "regular",
            },
        )

    def test_keeps_known_symbols_without_trades(self, client, get):
        get.return_value = respond(
            {"results": [historicals("AAPL", bars=0), historicals("", bars=0)]}
        )
        request = StockHistoricalsRequest(symbols=["AAPL", "NOPE"])
        result = client.get_historicals(request)
        assert [(stock.symbol, stock.historicals) for stock in result] == [("AAPL", [])]

    def test_keeps_other_batches_if_one_is_all_unknown(self, client, get):
        symbols = [f"S{i}" for i in range(76)]
        get.side_effect = [
            missing(*symbols[:75]),
            respond({"results": [historicals("S75")]}),
        ]
        result = client.get_historicals(StockHistoricalsRequest(symbols=symbols))
        assert [stock.symbol for stock in result] == ["S75"]

    def test_rejects_invalid_interval(self):
        with pytest.raises(ValidationError):
            StockHistoricalsRequest(symbols=["AAPL"], interval="2minute")


class TestGetEarnings:
    def test_returns_quarters(self, client, get):
        upcoming = {
            "symbol": "AAPL",
            "instrument": f"{BASE}/instruments/AAPL-id/",
            "year": 2027,
            "quarter": 1,
            "eps": {"estimate": "2.920000", "actual": None},
            "report": {
                "date": "2027-01-28",
                "time": "2027-01-28T21:00:00Z",
                "timing": "pm",
                "verified": False,
            },
            "call": None,
        }
        get.return_value = respond({"results": [upcoming]})

        earnings = client.get_earnings(StockEarningsRequest(symbol="aapl"))

        assert earnings[0].eps.estimate == Decimal("2.920000")
        assert earnings[0].eps.actual is None
        assert earnings[0].report.date == date(2027, 1, 28)
        assert earnings[0].report.time == datetime(2027, 1, 28, 21, tzinfo=timezone.utc)
        assert earnings[0].call is None
        get.assert_called_once_with(
            f"{BASE}/marketdata/earnings/", params={"symbol": "AAPL"}
        )


class TestGetRatings:
    def test_looks_up_the_instrument_once(self, client, get):
        ratings = {
            "summary": None,
            "ratings": [],
            "instrument_id": "AAPL-id",
            "ratings_published_at": None,
        }
        get.side_effect = [
            respond({"results": [instrument("AAPL")]}),
            respond(ratings),
            respond(ratings),
        ]

        request = StockRatingsRequest(symbol="AAPL")
        assert client.get_ratings(request).summary is None
        client.get_ratings(request)

        assert [call.args[0] for call in get.call_args_list] == [
            f"{BASE}/instruments/",
            f"{BASE}/midlands/ratings/AAPL-id/",
            f"{BASE}/midlands/ratings/AAPL-id/",
        ]

    def test_raises_for_unknown_symbols(self, client, get):
        get.return_value = respond({"results": []})
        with pytest.raises(RobinhoodAPIError, match="Unknown symbol: NOPE"):
            client.get_ratings(StockRatingsRequest(symbol="NOPE"))


class TestInstruments:
    def test_get_follows_pages_and_keeps_requested_order(self, client, get):
        next_url = f"{BASE}/instruments/?cursor=abc"
        get.side_effect = [
            respond({"results": [instrument("MSFT")], "next": next_url}),
            respond({"results": [instrument("AAPL")]}),
        ]

        request = InstrumentsRequest(symbols=["AAPL", "NOPE", "MSFT"])
        result = client.get_instruments(request)

        assert [i.symbol for i in result] == ["AAPL", "MSFT"]
        assert get.call_args_list[1].args[0] == next_url

    def test_get_parses_halted_instruments(self, client, get):
        halted = instrument(
            "AAPL",
            list_date="1990-01-02",
            internal_halt_sessions=["all_day_hours", "extended_hours"],
            internal_halt_start_time="2026-12-24T01:00:00Z",
        )
        get.return_value = respond({"results": [halted]})

        result = client.get_instruments(InstrumentsRequest(symbols=["AAPL"]))[0]

        assert result.list_date == date(1990, 1, 2)
        assert result.maintenance_ratio == Decimal("0.25")
        assert result.internal_halt_sessions == ["all_day_hours", "extended_hours"]
        assert result.internal_halt_start_time == datetime(
            2026, 12, 24, 1, tzinfo=timezone.utc
        )

    def test_search_is_paginated(self, client, get):
        next_url = f"{BASE}/instruments/?cursor=abc&query=apple"
        get.side_effect = [
            respond({"results": [instrument("AAPL")], "next": next_url}),
            respond({"results": [instrument("APLE")]}),
        ]

        result = client.search_instruments(InstrumentSearchRequest(query="apple"))

        assert [i.symbol for i in result.results] == ["AAPL"]
        assert get.call_count == 1
        assert [i.symbol for i in result] == ["AAPL", "APLE"]
        get.assert_any_call(f"{BASE}/instruments/", params={"query": "apple"})
