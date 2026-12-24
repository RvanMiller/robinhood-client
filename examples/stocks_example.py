"""
Example demonstrating how to use the StocksDataClient for retrieving stock data.

This example makes real API calls, but doesn't need Robinhood credentials.
"""

from robinhood_client import (
    InstrumentSearchRequest,
    StockEarningsRequest,
    StockFundamentalsRequest,
    StockHistoricalsRequest,
    StockQuotesRequest,
    StocksDataClient,
)

SYMBOLS = ["AAPL", "MSFT"]


def main() -> None:
    client = StocksDataClient()

    print("\nQuotes")
    for quote in client.get_quotes(StockQuotesRequest(symbols=SYMBOLS)):
        print(f"  {quote.symbol}: ${quote.last_trade_price:.2f}")

    print("\nFundamentals")
    for stock in client.get_fundamentals(StockFundamentalsRequest(symbols=SYMBOLS)):
        print(f"  {stock.symbol}: {stock.sector}, P/E ratio {stock.pe_ratio}")

    print("\nDaily closing prices for the past week")
    request = StockHistoricalsRequest(symbols=SYMBOLS, interval="day", span="week")
    for stock in client.get_historicals(request):
        prices = ", ".join(f"${bar.close_price:.2f}" for bar in stock.historicals)
        print(f"  {stock.symbol}: {prices}")

    print("\nEarnings per share")
    for earnings in client.get_earnings(StockEarningsRequest(symbol="AAPL")):
        if earnings.eps:
            print(
                f"  {earnings.year} Q{earnings.quarter}: "
                f"estimate {earnings.eps.estimate}, actual {earnings.eps.actual}"
            )

    print("\nFirst page of search results for 'apple'")
    results = client.search_instruments(InstrumentSearchRequest(query="apple"))
    for instrument in results.results:
        print(f"  {instrument.symbol}: {instrument.name}")


if __name__ == "__main__":
    main()
