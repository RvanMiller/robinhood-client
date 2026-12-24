from robinhood_client.common.exceptions import (
    AuthenticationError,
    RobinhoodAPIError,
)
from robinhood_client.common.session import (
    AuthSession,
    SessionStorage,
    FileSystemSessionStorage,
    AWSS3SessionStorage,
)
from robinhood_client.data.orders import OrdersDataClient
from robinhood_client.data.stocks import StocksDataClient
from robinhood_client.data.requests import (
    StockOrderRequest,
    StockOrdersRequest,
    OptionOrderRequest,
    OptionOrdersRequest,
    InstrumentSearchRequest,
    InstrumentsRequest,
    StockEarningsRequest,
    StockFundamentalsRequest,
    StockHistoricalsRequest,
    StockQuotesRequest,
    StockRatingsRequest,
)

# Import logging configuration first to ensure it's set up before other modules
from robinhood_client.common.logging import configure_logging

# Configure the default logger for the package
configure_logging()

__all__ = [
    "configure_logging",
    "AuthenticationError",
    "RobinhoodAPIError",
    "AuthSession",
    "SessionStorage",
    "FileSystemSessionStorage",
    "AWSS3SessionStorage",
    "OrdersDataClient",
    "StocksDataClient",
    "StockOrderRequest",
    "StockOrdersRequest",
    "OptionOrderRequest",
    "OptionOrdersRequest",
    "InstrumentSearchRequest",
    "InstrumentsRequest",
    "StockEarningsRequest",
    "StockFundamentalsRequest",
    "StockHistoricalsRequest",
    "StockQuotesRequest",
    "StockRatingsRequest",
]
