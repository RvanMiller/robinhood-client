from typing import List, Optional
from datetime import date, datetime
from decimal import Decimal

from pydantic import BaseModel, ConfigDict

from robinhood_client.common.enums import (
    CurrencyCode,
    OrderType,
    OrderSide,
    OrderState,
    PositionEffect,
    TimeInForce,
    TriggerType,
)


class RobinhoodBaseModel(BaseModel):
    """Base model for all Robinhood API responses with enum serialization configuration."""

    model_config = ConfigDict(use_enum_values=True)


class Instrument(RobinhoodBaseModel):
    """Represents a financial instrument (stock) from the Robinhood API."""

    id: str
    """The unique identifier for the instrument."""

    url: str
    """The URL for the instrument details."""

    quote: str
    """The URL for the instrument's quote data."""

    fundamentals: str
    """The URL for the instrument's fundamentals data."""

    splits: str
    """The URL for the instrument's splits data."""

    state: str
    """The state of the instrument (e.g., 'active')."""

    market: str
    """The URL for the market where the instrument is traded."""

    simple_name: Optional[str] = None
    """The simple name of the company."""

    name: str
    """The full legal name of the company."""

    tradeable: bool
    """Whether the instrument is tradeable."""

    tradability: str
    """The tradability status of the instrument."""

    symbol: str
    """The trading symbol for the instrument."""

    bloomberg_unique: Optional[str] = None
    """The Bloomberg unique identifier."""

    margin_initial_ratio: Decimal
    """The initial margin ratio for the instrument."""

    maintenance_ratio: Decimal
    """The maintenance margin ratio for the instrument."""

    country: str
    """The country where the instrument is domiciled."""

    day_trade_ratio: Decimal
    """The day trading buying power ratio."""

    list_date: Optional[date] = None
    """The date when the instrument was listed."""

    min_tick_size: Optional[Decimal] = None
    """The minimum tick size for the instrument."""

    type: str
    """The type of the instrument (e.g., 'stock')."""

    tradable_chain_id: Optional[str] = None
    """The unique identifier for the tradable options chain."""

    rhs_tradability: str
    """The Robinhood Gold tradability status."""

    affiliate_tradability: str
    """The affiliate tradability status."""

    fractional_tradability: str
    """The fractional share tradability status."""

    short_selling_tradability: str
    """The short selling tradability status."""

    default_collar_fraction: Decimal
    """The default collar fraction for orders."""

    # IPO-related fields
    ipo_access_status: Optional[str] = None
    """The IPO access status."""

    ipo_access_cob_deadline: Optional[datetime] = None
    """The IPO access close of business deadline."""

    ipo_s1_url: Optional[str] = None
    """The URL for the IPO S-1 filing."""

    ipo_roadshow_url: Optional[str] = None
    """The URL for the IPO roadshow."""

    is_spac: bool
    """Whether the instrument is a SPAC."""

    is_test: bool
    """Whether this is a test instrument."""

    ipo_access_supports_dsp: bool
    """Whether IPO access supports direct stock purchase."""

    # Extended hours and halt information
    extended_hours_fractional_tradability: bool
    """Whether fractional shares are tradeable in extended hours."""

    internal_halt_reason: str
    """The reason for any internal trading halt."""

    internal_halt_details: str
    """Additional details about any internal trading halt."""

    internal_halt_sessions: Optional[List[str]] = None
    """The sessions affected by any internal trading halt."""

    internal_halt_start_time: Optional[datetime] = None
    """The start time of any internal trading halt."""

    internal_halt_end_time: Optional[datetime] = None
    """The end time of any internal trading halt."""

    internal_halt_source: str
    """The source of any internal trading halt."""

    # Additional trading parameters
    all_day_tradability: str
    """The all-day tradability status."""

    notional_estimated_quantity_decimals: int
    """The number of decimal places for notional estimated quantities."""

    tax_security_type: str
    """The tax security type classification."""

    reserved_buying_power_percent_queued: Decimal
    """The reserved buying power percentage for queued orders."""

    reserved_buying_power_percent_immediate: Decimal
    """The reserved buying power percentage for immediate orders."""

    otc_market_tier: str
    """The OTC market tier classification."""

    car_required: bool
    """Whether CAR (Customer Account Representative) is required."""

    high_risk_maintenance_ratio: Optional[Decimal] = None
    """The maintenance ratio for high-risk positions."""

    low_risk_maintenance_ratio: Optional[Decimal] = None
    """The maintenance ratio for low-risk positions."""

    default_preset_percent_limit: Decimal
    """The default preset percent limit for orders."""


class Currency(RobinhoodBaseModel):
    """Represents a currency amount with its code and identifier."""

    amount: Decimal
    """The monetary amount."""

    currency_code: CurrencyCode | str
    """The currency code (e.g., 'USD', 'EUR')."""

    currency_id: str
    """The unique identifier for the currency."""


class StockOrderExecution(RobinhoodBaseModel):
    """Represents an execution of a stock order."""

    price: Decimal
    """The execution price per share."""

    quantity: Decimal
    """The number of shares executed."""

    rounded_notional: Optional[Decimal] = None
    """The rounded notional value of the execution. Added in April 2022."""

    settlement_date: date
    """The settlement date for the execution."""

    timestamp: datetime
    """The timestamp when the execution occurred."""

    id: str
    """The unique identifier for the execution."""

    ipo_access_execution_rank: Optional[int] = None
    """The IPO access execution rank."""

    trade_execution_date: Optional[date] = None
    """The date when the trade was executed. Added in October 2022."""

    fees: Decimal
    """The total fees for the execution."""

    sec_fee: Optional[Decimal] = None
    """The SEC fee for the execution."""

    taf_fee: Optional[Decimal] = None
    """The TAF (Trading Activity Fee) for the execution."""

    cat_fee: Optional[Decimal] = None
    """The CAT (Consolidated Audit Trail) fee for the execution."""

    sales_taxes: List[Decimal]  # TODO: Confirm type
    """The sales taxes applied to the execution."""


class StockOrder(RobinhoodBaseModel):
    """Represents a stock order."""

    id: str
    """The unique identifier for the order."""

    ref_id: Optional[str] = None
    """The reference identifier for the stock order. Added March 2018."""

    url: str
    """The URL for the order details."""

    account: str
    """The account associated with the order."""

    user_uuid: str
    """The unique identifier for the user."""

    position: str
    """The position associated with the order."""

    cancel: Optional[str] = None  # TODO: Confirm type
    """The cancellation URL or identifier."""

    instrument: str
    """The instrument URL for the stock."""

    instrument_id: str
    """The unique identifier for the instrument."""

    symbol: Optional[str] = None
    """The trading symbol for the stock (populated when symbol resolution is enabled)."""

    cumulative_quantity: Decimal
    """The cumulative quantity filled."""

    average_price: Optional[Decimal]
    """The average price of filled shares."""

    fees: Decimal
    """The total fees for the order."""

    sec_fees: Decimal
    """The SEC fees for the order."""

    taf_fees: Decimal
    """The TAF (Trading Activity Fee) for the order."""

    cat_fees: Decimal
    """The CAT (Consolidated Audit Trail) fees for the order."""

    sales_taxes: List[Decimal]  # TODO: Confirm type
    """The sales taxes applied to the order."""

    state: OrderState
    """The current state of the order."""

    derived_state: OrderState
    """The derived state of the order."""

    pending_cancel_open_agent: Optional[str] = None  # TODO: Confirm type
    """The pending cancel open agent."""

    type: OrderType
    """The type of the order."""

    side: OrderSide
    """The side of the order (buy/sell)."""

    time_in_force: TimeInForce
    """The time in force for the order."""

    trigger: TriggerType
    """The trigger type for the order."""

    price: Optional[Decimal] = None
    """The price per share for the order."""

    stop_price: Optional[Decimal] = None
    """The stop price for the order."""

    quantity: Optional[Decimal] = None
    """The quantity of shares for the order."""

    reject_reason: Optional[str] = None  # TODO: Confirm type
    """The reason the order was rejected."""

    created_at: datetime
    """The timestamp when the order was created."""

    updated_at: datetime
    """The timestamp when the order was last updated."""

    last_transaction_at: datetime
    """The timestamp of the last transaction."""

    executions: List[StockOrderExecution]
    """The list of executions for the order."""

    extended_hours: bool
    """Whether the order is for extended hours trading."""

    market_hours: Optional[str] = None  # TODO: Convert to Enum
    """The market hours for the order (e.g., 'regular_hours', 'extended_hours', 'all_day_hours')."""

    override_dtbp_checks: bool
    """Whether to override day trading buying power checks."""

    override_day_trade_checks: bool
    """Whether to override day trade checks."""

    response_category: Optional[str] = None  # TODO: Confirm type
    """The response category for the order."""

    stop_triggered_at: Optional[datetime] = None
    """The timestamp when the stop was triggered."""

    last_trail_price: Optional[Currency] = None
    """The last trail price for trailing stop orders."""

    last_trail_price_updated_at: Optional[datetime] = None
    """The timestamp when the trail price was last updated."""

    last_trail_price_source: Optional[str] = None  # TODO: Confirm type
    """The source of the last trail price."""

    dollar_based_amount: Optional[Currency] = None
    """The dollar-based amount for the order when bought based on dollars."""

    total_notional: Optional[Currency] = None
    """The total notional value of the order."""

    executed_notional: Optional[Currency] = None
    """The executed notional value of the order."""

    investment_schedule_id: Optional[str] = None
    """The investment schedule identifier."""

    is_ipo_access_order: bool
    """Whether this is an IPO access order."""

    ipo_access_cancellation_reason: Optional[str] = None  # TODO: Confirm type
    """The reason for IPO access order cancellation."""

    ipo_access_lower_collared_price: Optional[Decimal] = None
    """The lower collared price for IPO access."""

    ipo_access_upper_collared_price: Optional[Decimal] = None
    """The upper collared price for IPO access."""

    ipo_access_upper_price: Optional[Decimal] = None
    """The upper price for IPO access."""

    ipo_access_lower_price: Optional[Decimal] = None
    """The lower price for IPO access."""

    is_ipo_access_price_finalized: bool
    """Whether the IPO access price is finalized."""

    is_visible_to_user: bool
    """Whether the order is visible to the user."""

    has_ipo_access_custom_price_limit: bool
    """Whether the IPO access has a custom price limit."""

    is_primary_account: bool
    """Whether this is the primary account."""

    order_form_version: int
    """The version of the order form (e.g., 6)."""

    preset_percent_limit: Optional[Decimal] = None
    """The preset percent limit for the order."""

    order_form_type: Optional[str] = None
    """The type of order form (e.g., 'share_based_market_buys', 'all_day_trading_v1_2', 'streamlined_limit_order_flow', 'collaring_removal')."""

    last_update_version: Optional[int] = None
    """The last update version (e.g., 2). Added in April 2019."""

    placed_agent: Optional[str] = None  # TODO: May have other values, like 'broker'
    """The agent that placed the order (e.g., 'user')."""

    is_editable: bool
    """Whether the order is editable."""

    replaces: Optional[str] = None
    """The order that this order replaces."""

    user_cancel_request_state: str  # TODO: Convert to Enum
    """The user cancel request state (e.g., 'order_finalized')."""

    tax_lot_selection_type: Optional[str] = None  # TODO: Confirm type
    """The tax lot selection type."""

    position_effect: Optional[PositionEffect] = None
    """The position effect for the order."""


class StockOrdersPageResponse(RobinhoodBaseModel):
    """Response model for paginated stock orders."""

    results: List[StockOrder]
    """List of stock orders."""

    next: Optional[str] = None
    """URL for the next page of results, if any."""

    previous: Optional[str] = None
    """URL for the previous page of results, if any."""

    count: Optional[int] = None
    """Total count of orders across all pages."""


class OptionsOrderExecution(RobinhoodBaseModel):
    """Represents an execution within an options order leg."""

    id: str
    """The unique identifier for the execution."""

    price: Decimal
    """The execution price per contract."""

    quantity: Decimal
    """The number of contracts executed."""

    settlement_date: date
    """The settlement date for the execution."""

    timestamp: datetime
    """The timestamp when the execution occurred."""


class OptionsOrderLeg(RobinhoodBaseModel):
    """Represents a leg of an options order."""

    id: str
    """The unique identifier for the order leg."""

    option: str
    """URL to the option instrument."""

    position_effect: str  # TODO: Convert to Enum
    """The position effect ('open' or 'close')."""

    ratio_quantity: int
    """The ratio quantity for the leg."""

    side: str  # TODO: Convert to Enum
    """The side of the leg ('buy' or 'sell')."""

    expiration_date: date
    """The expiration date of the option."""

    strike_price: Decimal
    """The strike price of the option."""

    option_type: str  # TODO: Convert to Enum
    """The type of option ('call' or 'put')."""

    long_strategy_code: str
    """The long strategy code for the leg."""

    short_strategy_code: str
    """The short strategy code for the leg."""

    executions: List[OptionsOrderExecution]
    """The list of executions for this leg."""


class OptionsOrder(RobinhoodBaseModel):
    """Represents an options order."""

    id: str
    """The unique identifier for the options order."""

    ref_id: Optional[str] = None
    """The reference identifier for the options order. Added March 2018."""

    account_number: str
    """The Robinhood account number associated with the order."""

    cancel_url: Optional[str] = None
    """The URL to cancel the options order."""

    canceled_quantity: Decimal
    """The quantity of the options order that has been canceled."""

    created_at: datetime
    """The timestamp when the options order was created."""

    direction: str  # TODO: Convert to Enum
    """The direction of the options order, either 'credit' or 'debit'."""

    legs: List[OptionsOrderLeg]
    """The legs of the options order."""

    pending_quantity: Decimal
    """The quantity of the options order that is still pending."""

    premium: Optional[Decimal] = None
    """The premium amount for the options order. None for market orders."""

    processed_premium: Decimal
    """The processed premium amount for the options order."""

    processed_premium_direction: str  # TODO: Convert to Enum
    """The direction of the processed premium, either 'credit' or 'debit'."""

    net_amount: Decimal
    """The net amount for the options order."""

    net_amount_direction: str  # TODO: Convert to Enum
    """The direction of the net amount, either 'credit' or 'debit'."""

    price: Optional[Decimal] = None
    """The price per unit for the options order. None for market orders."""

    processed_quantity: Decimal
    """The quantity of the options order that has been processed."""

    quantity: Decimal
    """The total quantity for the options order."""

    regulatory_fees: Decimal
    """The regulatory fees associated with the options order."""

    contract_fees: Decimal
    """The contract fees associated with the options order."""

    gold_savings: Decimal
    """The gold savings amount associated with the options order."""

    state: OrderState
    """The current state of the options order."""

    time_in_force: TimeInForce
    """The time in force for the options order."""

    trigger: TriggerType
    """The trigger type for the options order."""

    type: OrderType
    """The type of the options order."""

    updated_at: datetime
    """The timestamp when the options order was last updated."""

    chain_id: str
    """The unique identifier for the options chain."""

    chain_symbol: str
    """The underlying stock symbol for the options chain."""

    response_category: Optional[str] = None
    """The response category for the options order."""

    opening_strategy: Optional[str] = None
    """The opening strategy for the options order."""

    closing_strategy: Optional[str] = None
    """The closing strategy for the options order."""

    stop_price: Optional[Decimal] = None
    """The stop price for the options order."""

    form_source: Optional[str] = None
    """The source of the order form."""

    client_bid_at_submission: Optional[Decimal] = None
    """The client bid price at the time of order submission."""

    client_ask_at_submission: Optional[Decimal] = None
    """The client ask price at the time of order submission."""

    client_time_at_submission: Optional[datetime] = None
    """The client time at the time of order submission."""

    average_net_premium_paid: Optional[Decimal] = None
    """The average net premium paid for the options order."""

    estimated_total_net_amount: Optional[Decimal] = None
    """The estimated total net amount for the options order."""

    estimated_total_net_amount_direction: Optional[str] = None
    """The direction of the estimated total net amount, either 'credit' or 'debit'."""

    is_replaceable: bool
    """Indicates if the options order is replaceable."""

    strategy: Optional[str] = None  # TODO: Convert to Enum
    """ The strategy of the options order."""

    derived_state: OrderState
    """The derived state of the options order."""

    sales_taxes: List[Decimal]
    """The sales taxes associated with the options order."""


class OptionsOrdersPageResponse(RobinhoodBaseModel):
    """Response model for paginated options orders."""

    results: List[OptionsOrder]
    """List of options orders."""

    next: Optional[str] = None
    """URL for the next page of results, if any."""

    previous: Optional[str] = None
    """URL for the previous page of results, if any."""


class StockQuote(RobinhoodBaseModel):
    """Represents the latest quote for a stock."""

    symbol: str
    """The trading symbol for the stock."""

    instrument: str
    """The instrument URL for the stock."""

    instrument_id: str
    """The unique identifier for the instrument."""

    state: str
    """The state of the instrument (e.g., 'active')."""

    ask_price: Optional[Decimal] = None
    """The lowest price a seller is asking."""

    ask_size: int
    """The number of shares available at the ask price."""

    venue_ask_time: Optional[datetime] = None
    """The timestamp of the ask."""

    bid_price: Optional[Decimal] = None
    """The highest price a buyer is bidding."""

    bid_size: int
    """The number of shares wanted at the bid price."""

    venue_bid_time: Optional[datetime] = None
    """The timestamp of the bid."""

    last_trade_price: Optional[Decimal] = None
    """The price of the last trade during regular hours."""

    venue_last_trade_time: Optional[datetime] = None
    """The timestamp of the last trade during regular hours."""

    last_trade_price_source: Optional[str] = None
    """The source of the last trade price (e.g., 'nls')."""

    last_extended_hours_trade_price: Optional[Decimal] = None
    """The price of the last extended hours trade, if any."""

    last_non_reg_trade_price: Optional[Decimal] = None
    """The price of the last trade outside regular hours, if any."""

    venue_last_non_reg_trade_time: Optional[datetime] = None
    """The timestamp of the last trade outside regular hours."""

    last_non_reg_trade_price_source: Optional[str] = None
    """The source of the last price outside regular hours."""

    previous_close: Optional[Decimal] = None
    """The closing price of the previous session."""

    adjusted_previous_close: Optional[Decimal] = None
    """The previous close, adjusted for corporate actions."""

    previous_close_date: Optional[date] = None
    """The date of the previous close."""

    trading_halted: bool
    """Whether trading is halted."""

    has_traded: bool
    """Whether the stock has traded."""

    updated_at: datetime
    """The timestamp when the quote was last updated."""


class StockHistoricalBar(RobinhoodBaseModel):
    """Represents the prices of a stock over one interval."""

    begins_at: datetime
    """The timestamp when the interval begins."""

    open_price: Decimal
    """The first price in the interval."""

    close_price: Decimal
    """The last price in the interval."""

    high_price: Decimal
    """The highest price in the interval."""

    low_price: Decimal
    """The lowest price in the interval."""

    volume: int
    """The number of shares traded in the interval."""

    session: str
    """The trading session the interval is in (e.g., 'reg')."""

    interpolated: bool
    """Whether the prices were filled in because there were no trades."""


class StockHistoricals(RobinhoodBaseModel):
    """Represents the historical prices of a stock."""

    symbol: str
    """The trading symbol for the stock."""

    instrument: str
    """The instrument URL for the stock."""

    interval: str
    """The length of time each bar covers (e.g., 'day')."""

    span: str
    """How far back the prices go (e.g., 'year')."""

    bounds: str
    """The trading sessions covered (e.g., 'regular')."""

    historicals: List[StockHistoricalBar]
    """The price bars, oldest first."""


class StockFundamentals(RobinhoodBaseModel):
    """Represents the fundamentals and company profile of a stock."""

    symbol: str
    """The trading symbol for the stock (filled in by the client)."""

    instrument: str
    """The instrument URL for the stock."""

    market_date: Optional[date] = None
    """The date of the prices and volume."""

    bounds: Optional[str] = None
    """The trading sessions the prices and volume cover (e.g., 'regular')."""

    open: Optional[Decimal] = None
    """The opening price."""

    high: Optional[Decimal] = None
    """The highest price of the day."""

    low: Optional[Decimal] = None
    """The lowest price of the day."""

    volume: Optional[Decimal] = None
    """The number of shares traded."""

    overnight_volume: Optional[Decimal] = None
    """The number of shares traded overnight."""

    average_volume: Optional[Decimal] = None
    """The average daily volume."""

    average_volume_2_weeks: Optional[Decimal] = None
    """The average daily volume over 2 weeks."""

    average_volume_30_days: Optional[Decimal] = None
    """The average daily volume over 30 days."""

    high_52_weeks: Optional[Decimal] = None
    """The highest price in 52 weeks."""

    high_52_weeks_date: Optional[date] = None
    """The date of the 52-week high."""

    low_52_weeks: Optional[Decimal] = None
    """The lowest price in 52 weeks."""

    low_52_weeks_date: Optional[date] = None
    """The date of the 52-week low."""

    market_cap: Optional[Decimal] = None
    """The market capitalization."""

    shares_outstanding: Optional[Decimal] = None
    """The number of shares outstanding."""

    float: Optional[Decimal] = None
    """The number of shares available for public trading."""

    pb_ratio: Optional[Decimal] = None
    """The price-to-book ratio."""

    pe_ratio: Optional[Decimal] = None
    """The price-to-earnings ratio."""

    dividend_yield: Optional[Decimal] = None
    """The dividend yield, as a percentage."""

    dividend_per_share: Optional[Decimal] = None
    """The dividend per share."""

    distribution_frequency: Optional[str] = None
    """How often dividends are paid (e.g., 'Quarterly')."""

    ex_dividend_date: Optional[date] = None
    """The ex-dividend date."""

    record_date: Optional[date] = None
    """The dividend record date."""

    payable_date: Optional[date] = None
    """The dividend payment date."""

    distribution_yield: Optional[Decimal] = None
    """The distribution yield. Only present for some funds."""

    thirty_day_sec_yield: Optional[Decimal] = None
    """The 30-day SEC yield. Only present for some funds."""

    description: Optional[str] = None
    """A description of the company."""

    ceo: Optional[str] = None
    """The chief executive officer."""

    headquarters_city: Optional[str] = None
    """The city of the headquarters."""

    headquarters_state: Optional[str] = None
    """The state of the headquarters."""

    sector: Optional[str] = None
    """The sector the company is in."""

    industry: Optional[str] = None
    """The industry the company is in."""

    num_employees: Optional[int] = None
    """The number of employees."""

    year_founded: Optional[int] = None
    """The year the company was founded."""

    financial_status_indicator: Optional[str] = None
    """The financial status code."""

    financial_status_description: Optional[str] = None
    """A description of the financial status."""


class StockEarningsEps(RobinhoodBaseModel):
    """Represents the earnings per share for a quarter."""

    estimate: Optional[Decimal] = None
    """The estimated earnings per share."""

    actual: Optional[Decimal] = None
    """The reported earnings per share. None until reported."""


class StockEarningsReport(RobinhoodBaseModel):
    """Represents when a quarter's earnings are reported."""

    date: date
    """The date of the report."""

    time: Optional[datetime] = None
    """The timestamp of the report."""

    timing: Optional[str] = None
    """Whether the report is before ('am') or after ('pm') the market session."""

    verified: bool
    """Whether the date is confirmed."""


class StockEarningsCall(RobinhoodBaseModel):
    """Represents the earnings call for a quarter."""

    datetime: datetime
    """The timestamp of the call."""

    broadcast_url: Optional[str] = None
    """The URL for the live broadcast."""

    replay_url: Optional[str] = None
    """The URL for the replay."""


class StockEarnings(RobinhoodBaseModel):
    """Represents the earnings of a stock for one quarter."""

    symbol: str
    """The trading symbol for the stock."""

    instrument: str
    """The instrument URL for the stock."""

    year: int
    """The fiscal year."""

    quarter: int
    """The fiscal quarter."""

    eps: Optional[StockEarningsEps] = None
    """The earnings per share."""

    report: Optional[StockEarningsReport] = None
    """When the earnings are reported."""

    call: Optional[StockEarningsCall] = None
    """The earnings call."""


class StockRatingsSummary(RobinhoodBaseModel):
    """Represents a summary of the analyst ratings for a stock."""

    num_buy_ratings: int
    """The number of buy ratings."""

    num_hold_ratings: int
    """The number of hold ratings."""

    num_sell_ratings: int
    """The number of sell ratings."""

    high_price_target: Optional[Decimal] = None
    """The highest price target."""

    low_price_target: Optional[Decimal] = None
    """The lowest price target."""

    mean_price_target: Optional[Decimal] = None
    """The mean price target."""


class StockRating(RobinhoodBaseModel):
    """Represents one reason to buy or sell a stock."""

    published_at: datetime
    """The timestamp when the rating was published."""

    type: str
    """The type of the rating (e.g., 'buy' or 'sell')."""

    text: str
    """The text of the rating."""


class StockRatings(RobinhoodBaseModel):
    """Represents the analyst ratings for a stock."""

    instrument_id: str
    """The unique identifier for the instrument."""

    summary: Optional[StockRatingsSummary] = None
    """The summary. None if no analysts cover the stock."""

    ratings: List[StockRating]
    """The reasons given to buy or sell."""

    ratings_published_at: Optional[datetime] = None
    """The timestamp when the ratings were published."""
