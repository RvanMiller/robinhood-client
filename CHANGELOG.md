# Changelog

This project follows [Semantic Versioning 2.0](https://semver.org). While it is in major version 0.x, minor versions can have breaking changes.

## 0.4.0 - Unreleased

### Breaking changes

- **Prices, quantities, and fees are now `Decimal`** instead of `str | float`, in stock orders and options orders. So are the ratios, percentages, and fractions of an `Instrument`, such as `maintenance_ratio`, which were `str`. They used to arrive as strings, so `order.price * 2` repeated the text instead of doubling the price.
  - Remove conversions such as `float(order.price)`, or keep them if you want a `float`. A `Decimal` can't be mixed with a `float` in arithmetic: use `order.price * Decimal("1.5")`, not `order.price * 1.5`.
  - Compare with numbers, not strings: `order.price == 300`, not `order.price == "300.00"`.
  - To convert a model to JSON, use `order.model_dump_json()` or `order.model_dump(mode="json")`, which write these values as strings. `json.dumps(order.model_dump())` doesn't support `Decimal` or dates.
- **Dates and times are now `date` and `datetime`** instead of strings, in stock orders, options orders, and instruments.
  - Remove conversions such as `datetime.fromisoformat(order.created_at)`, and compare with a `date` or `datetime`, not a string.
  - Times have a time zone (UTC), so compare them with a `datetime` that has one too, such as `datetime.now(timezone.utc)`.
  - Use `isoformat()` to get text. The result is formatted slightly differently from what Robinhood sends, for example `+00:00` instead of `Z`.
- **`Instrument.internal_halt_sessions` is now a list of strings** instead of a string.
- **Failed GET requests now raise `RobinhoodAPIError`.** `get_stock_order`, `get_stock_orders`, `get_options_order`, and `get_options_orders` used to raise a misleading `TypeError`. `request_get` used to log the error and return the failed response or `None`. The HTTP response, if there was one, is in the error's `response`.
- **`login()` now raises `RobinhoodAPIError` if it can't reach Robinhood to check a stored session.** It used to return `True`.

### Added

- `StocksDataClient`, which retrieves quotes, historical prices, fundamentals, earnings, analyst ratings, and instruments. It doesn't currently require logging in. See [Stock Data](docs/stock_data.md).
- `RobinhoodAPIError`.
- An example, `examples/stocks_example.py`, and Bruno requests for the new endpoints.

### Fixed

- Instruments with a trading halt can now be parsed. Before, looking one up failed, so its orders had no `symbol`.

### Security

- Updated `certifi`, `urllib3`, `idna`, and `pygments`.
