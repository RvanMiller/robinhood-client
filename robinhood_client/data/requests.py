from datetime import date
from typing import Annotated, Optional

from pydantic import AfterValidator, Field

from robinhood_client.common.enums import (
    HistoricalBounds,
    HistoricalInterval,
    HistoricalSpan,
    OrderState,
)
from robinhood_client.common.schema import RobinhoodBaseModel


class StockOrderRequest(RobinhoodBaseModel):
    account_number: Optional[str] = None
    order_id: str


class StockOrderResponse(RobinhoodBaseModel):
    # For single order response, it's just the StockOrder itself
    # This is a wrapper for consistency
    pass  # Will be replaced with StockOrder fields or just use StockOrder directly


class StockOrdersRequest(RobinhoodBaseModel):
    account_number: str
    page_size: Optional[int] = 10
    state: Optional[OrderState] = None
    start_date: Optional[date | str] = None
    end_date: Optional[date | str] = None


class OptionOrderRequest(RobinhoodBaseModel):
    account_number: Optional[str] = None
    order_id: str


class OptionOrdersRequest(RobinhoodBaseModel):
    account_number: str
    page_size: Optional[int] = 10
    state: Optional[OrderState] = None
    start_date: Optional[date | str] = None
    end_date: Optional[date | str] = None


def _normalize_symbol(symbol: str) -> str:
    symbol = symbol.strip().upper()
    if not symbol or "," in symbol:
        raise ValueError("must be a single, non-empty symbol")
    return symbol


def _remove_duplicates(symbols: list[str]) -> list[str]:
    return list(dict.fromkeys(symbols))


# Most market data endpoints only recognize upper case symbols
Symbol = Annotated[str, AfterValidator(_normalize_symbol)]
Symbols = Annotated[
    list[Symbol], Field(min_length=1), AfterValidator(_remove_duplicates)
]


class StockQuotesRequest(RobinhoodBaseModel):
    symbols: Symbols


class StockFundamentalsRequest(RobinhoodBaseModel):
    symbols: Symbols


class StockHistoricalsRequest(RobinhoodBaseModel):
    symbols: Symbols
    interval: HistoricalInterval = Field(HistoricalInterval.HOUR, validate_default=True)
    span: HistoricalSpan = Field(HistoricalSpan.WEEK, validate_default=True)
    bounds: HistoricalBounds = Field(HistoricalBounds.REGULAR, validate_default=True)


class StockEarningsRequest(RobinhoodBaseModel):
    symbol: Symbol


class StockRatingsRequest(RobinhoodBaseModel):
    symbol: Symbol


class InstrumentsRequest(RobinhoodBaseModel):
    symbols: Symbols


class InstrumentSearchRequest(RobinhoodBaseModel):
    query: str
