"""Contains all common constants used in Robinhood Client."""

from enum import Enum


class CurrencyCode(Enum):
    """Enumeration for notional currencies."""

    USD = "USD"
    # TODO: Add other currencies that Robinhood supports


class OrderType(Enum):
    """Enumeration for order types."""

    MARKET = "market"
    LIMIT = "limit"
    # TODO: Add others
    # STOP = "stop"
    # STOP_LIMIT = "stop_limit"


class OrderSide(Enum):
    """Enumeration for order sides."""

    BUY = "buy"
    SELL = "sell"


class OrderState(Enum):
    """Enumeration for order states."""

    CLOSED = "closed"
    CANCELLED = "cancelled"
    CONFIRMED = "confirmed"
    QUEUED = "queued"
    FILLED = "filled"
    REJECTED = "rejected"
    PARTIALLY_FILLED_REST_CANCELLED = "partially_filled_rest_cancelled"
    FAILED = "failed"
    # TODO: Add others


class TimeInForce(Enum):
    """Enumeration for time in force options."""

    GFD = "gfd"  # Good for day
    GTC = "gtc"  # Good till cancelled
    # TODO: Add others


class TriggerType(Enum):
    """Enumeration for trigger types."""

    IMMEDIATE = "immediate"
    STOP = "stop"
    # TODO: Add others


class PositionEffect(Enum):
    """Enumeration for position effect options."""

    OPEN = "open"
    CLOSE = "close"


class HistoricalInterval(Enum):
    """Enumeration for the length of time each historical price bar covers."""

    FIFTEEN_SECONDS = "15second"
    FIVE_MINUTES = "5minute"
    TEN_MINUTES = "10minute"
    HOUR = "hour"
    DAY = "day"
    WEEK = "week"
    MONTH = "month"


class HistoricalSpan(Enum):
    """Enumeration for how far back historical prices go."""

    HOUR = "hour"
    DAY = "day"
    WEEK = "week"
    MONTH = "month"
    THREE_MONTHS = "3month"
    YEAR = "year"
    FIVE_YEARS = "5year"


class HistoricalBounds(Enum):
    """Enumeration for the trading sessions that historical prices cover."""

    REGULAR = "regular"
    EXTENDED = "extended"
    TRADING = "trading"
    TWENTY_FOUR_FIVE = "24_5"  # 24 hours a day, 5 days a week
    TWENTY_FOUR_SEVEN = "24_7"  # 24 hours a day, 7 days a week
