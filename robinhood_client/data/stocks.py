"""Client for retrieving stock market data."""

import logging
from typing import Any, Iterator, Optional

from robinhood_client.common.clients import BaseOAuthClient
from robinhood_client.common.constants import BASE_API_URL
from robinhood_client.common.cursor import Cursor, CursorResponse, PaginatedResult
from robinhood_client.common.exceptions import RobinhoodAPIError
from robinhood_client.common.schema import (
    Instrument,
    StockEarnings,
    StockFundamentals,
    StockHistoricals,
    StockQuote,
    StockRatings,
)
from robinhood_client.common.session import FileSystemSessionStorage, SessionStorage

from .requests import (
    InstrumentSearchRequest,
    InstrumentsRequest,
    StockEarningsRequest,
    StockFundamentalsRequest,
    StockHistoricalsRequest,
    StockQuotesRequest,
    StockRatingsRequest,
)

logger = logging.getLogger(__name__)

# The most symbols to send in one request. Robinhood rejects more than 100 for
# fundamentals and more than 75 for historicals. The others have no known limit, but
# are kept to a size that is known to work and that keeps the URL reasonably short.
MAX_QUOTE_SYMBOLS = 500
MAX_FUNDAMENTALS_SYMBOLS = 100
MAX_HISTORICALS_SYMBOLS = 75
MAX_INSTRUMENT_SYMBOLS = 100


class StocksDataClient(BaseOAuthClient):
    """Client for retrieving stock market data.

    Robinhood currently serves everything this client uses without authentication, so
    calling :meth:`login` first is optional.

    Methods that take several symbols split large requests into batches, return results
    in the order requested, and log a warning for (and leave out) unknown symbols.
    Methods that take one symbol raise :class:`RobinhoodAPIError` if it is unknown. All
    methods raise :class:`RobinhoodAPIError` if a request fails.
    """

    def __init__(self, session_storage: Optional[SessionStorage] = None):
        if session_storage is None:
            session_storage = FileSystemSessionStorage()
        super().__init__(url=BASE_API_URL, session_storage=session_storage)
        self._instrument_ids: dict[str, str] = {}  # symbol -> instrument_id

    # --- Prices ---

    def get_quotes(self, request: StockQuotesRequest) -> list[StockQuote]:
        """Gets the latest quote for each symbol."""
        return [
            StockQuote(**item)
            for _, item in self._get_by_symbols(
                "/quotes/", request.symbols, MAX_QUOTE_SYMBOLS
            )
        ]

    def get_historicals(
        self, request: StockHistoricalsRequest
    ) -> list[StockHistoricals]:
        """Gets historical price bars for each symbol.

        Robinhood only supports some combinations of interval, span and bounds (e.g.
        5-minute bars go back a week at most) and rejects the others with an HTTP 400.
        A known symbol with no trades in the period has an empty ``historicals`` list.
        """
        params = {
            "interval": request.interval,
            "span": request.span,
            "bounds": request.bounds,
        }
        return [
            StockHistoricals(**item)
            for _, item in self._get_by_symbols(
                "/quotes/historicals/",
                request.symbols,
                MAX_HISTORICALS_SYMBOLS,
                params,
            )
        ]

    # --- Company information ---

    def get_fundamentals(
        self, request: StockFundamentalsRequest
    ) -> list[StockFundamentals]:
        """Gets fundamentals and the company profile for each symbol."""
        # The API leaves the symbol out of the response, so it is filled in here
        return [
            StockFundamentals(**{**item, "symbol": symbol})
            for symbol, item in self._get_by_symbols(
                "/fundamentals/", request.symbols, MAX_FUNDAMENTALS_SYMBOLS
            )
        ]

    def get_earnings(self, request: StockEarningsRequest) -> list[StockEarnings]:
        """Gets recent and upcoming quarterly earnings for a symbol.

        The list is empty for symbols that don't report earnings, such as ETFs.
        """
        data = self.request_get("/marketdata/earnings/", {"symbol": request.symbol})
        return [StockEarnings(**item) for item in data["results"]]

    def get_ratings(self, request: StockRatingsRequest) -> StockRatings:
        """Gets analyst ratings for a symbol."""
        instrument_id = self._get_instrument_id(request.symbol)
        return StockRatings(**self.request_get(f"/midlands/ratings/{instrument_id}/"))

    # --- Instruments ---

    def get_instruments(self, request: InstrumentsRequest) -> list[Instrument]:
        """Gets the instrument for each symbol. Delisted symbols count as unknown."""
        found: dict[str, Instrument] = {}
        for batch in _batches(request.symbols, MAX_INSTRUMENT_SYMBOLS):
            cursor = self._instrument_cursor({"symbols": ",".join(batch)})
            found.update({instrument.symbol: instrument for instrument in cursor})

        self._instrument_ids.update({s: i.id for s, i in found.items()})
        _warn_unknown([s for s in request.symbols if s not in found])
        return [found[s] for s in request.symbols if s in found]

    def search_instruments(
        self, request: InstrumentSearchRequest
    ) -> PaginatedResult[Instrument]:
        """Searches for instruments by symbol or company name."""
        return PaginatedResult(self._instrument_cursor({"query": request.query}))

    # --- Helpers ---

    def _get_by_symbols(
        self,
        endpoint: str,
        symbols: list[str],
        batch_size: int,
        params: Optional[dict[str, Any]] = None,
    ) -> Iterator[tuple[str, dict]]:
        """Yield each known symbol with its result, requesting them in batches."""
        unknown = []
        for batch in _batches(symbols, batch_size):
            try:
                data = self.request_get(
                    endpoint, {**(params or {}), "symbols": ",".join(batch)}
                )
            except RobinhoodAPIError as error:
                # Sent instead of results when every symbol in the request is unknown
                if not _is_missing_instruments(error):
                    raise
                unknown.extend(batch)
                continue

            # Results are in the order requested. Unknown symbols have a null result, or
            # for historicals, a result with a blank symbol.
            for symbol, item in zip(batch, data["results"], strict=True):
                if item is None or item.get("symbol") == "":
                    unknown.append(symbol)
                else:
                    yield symbol, item
        _warn_unknown(unknown)

    def _instrument_cursor(self, params: dict[str, Any]) -> Cursor[Instrument]:
        def fetch(cursor_url: Optional[str]) -> CursorResponse[Instrument]:
            if cursor_url:
                return CursorResponse[Instrument](**self.request_get(cursor_url))
            return CursorResponse[Instrument](
                **self.request_get("/instruments/", params)
            )

        return Cursor(fetch)

    def _get_instrument_id(self, symbol: str) -> str:
        if symbol not in self._instrument_ids:
            self.get_instruments(InstrumentsRequest(symbols=[symbol]))
        if symbol not in self._instrument_ids:
            raise RobinhoodAPIError(f"Unknown symbol: {symbol}")
        return self._instrument_ids[symbol]


def _batches(symbols: list[str], size: int) -> Iterator[list[str]]:
    for start in range(0, len(symbols), size):
        yield symbols[start : start + size]


def _warn_unknown(symbols: list[str]) -> None:
    if symbols:
        logger.warning("Unknown symbols left out: %s", ", ".join(symbols))


def _is_missing_instruments(error: RobinhoodAPIError) -> bool:
    if error.response is None or error.response.status_code != 404:
        return False
    try:
        return "missing_instruments" in error.response.json()
    except ValueError:
        return False
