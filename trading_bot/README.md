# Binance Futures Testnet Trading Bot (USDT-M)

A professional, production-ready Command Line Interface (CLI) utility built in Python to place `MARKET` and `LIMIT` orders on the Binance Futures Testnet (USDT-M). 

This project is built using the official `python-binance` wrapper and conforms to senior backend engineering standards: clean separation of concerns, robust logging, thorough parameter validation, type hints, proper exception boundaries, and detailed documentation.

---

## Directory Structure

```text
trading_bot/
├── bot/
│   ├── __init__.py
│   ├── client.py          # API client initialization and credential validation
│   ├── orders.py          # Order placement operations and API payload construction
│   ├── validators.py      # Strict, stateless input parameters validation
│   └── logging_config.py  # Centralized logger setup (stdout & rotating file)
├── logs/                  # Runtime log directory (generated on execution)
├── sample_logs/           # Historical execution log samples for review
│   └── trading.log
├── cli.py                 # Bot entry point and CLI command parsing layer
├── README.md              # Project setup and user manual
├── requirements.txt       # Pin-pointed Python library dependencies
└── .env.example           # Reference template for environment variables
```

---

## Architectural Highlights

1. **Separation of Concerns (SoC)**:
   - **CLI Layer (`cli.py`)**: Responsible for command argument parsing, terminal output rendering, catching exceptions, and defining exit statuses.
   - **API/Client Layer (`bot/client.py`)**: Encapsulates connectivity logic, authentication checks, and wraps raw library client methods.
   - **Business/Order Layer (`bot/orders.py`)**: Combines validation rules with API transactions to place positions.
   - **Validation Layer (`bot/validators.py`)**: Runs strict, fast, stateless validation rules (type assertions, range checks, pattern matching) before transmitting payloads to external networks.
2. **Robust Error Handling**:
   - Distinct, domain-specific exception hierarchies (`ValidationError`, `AuthenticationError`, `NetworkError`, `TradingBotError`) isolate upstream failures from the execution stack trace.
3. **Structured Logging**:
   - Dual-channel logging configures:
     - **Stdout Stream**: Minimalist, clean, user-friendly indicators (`[INFO]`, `[ERROR]`) without cluttering standard output.
     - **Rotating File (`logs/trading.log`)**: Capture timestamped thread details, filename, exact line numbers, raw request payloads, and full Binance response payloads for deep debugging.

---

## Installation & Setup

### Prerequisites
* Python 3.8 or higher
* Binance Futures Testnet Account (Get API Key and Secret from [Binance Futures Testnet](https://testnet.binancefuture.com/))

### 1. Clone & Navigate
```bash
git clone <repository_url>
cd trading_bot
```

### 2. Set Up Virtual Environment
Create and activate a Python virtual environment to manage dependencies locally:
```bash
# Windows
python -m venv venv
venv\Scripts\activate

# macOS / Linux
python3 -m venv venv
source venv/bin/activate
```

### 3. Install Dependencies
Install required libraries using `pip`:
```bash
pip install -r requirements.txt
```

### 4. Configure Environment Variables
Copy the `.env.example` file and create a `.env` file containing your Binance Testnet keys:
```bash
cp .env.example .env
```
Open `.env` and fill in your credentials:
```env
BINANCE_API_KEY=your_testnet_api_key_here
BINANCE_API_SECRET=your_testnet_api_secret_here
```

---

## Usage Guide

Run the bot through the CLI entry point (`cli.py`). Use `--help` to inspect available flags:

```bash
python cli.py --help
```

### Arguments

| Parameter | Shorthand | Type | Allowed Values | Description |
| :--- | :--- | :--- | :--- | :--- |
| `--symbol` | `-s` | String | e.g. `BTCUSDT`, `ETHUSDT` | Target trading symbol. Must end with `USDT`. |
| `--side` | `-d` | String | `BUY`, `SELL` (case-insensitive) | Order direction. |
| `--type` | `-t` | String | `LIMIT`, `MARKET` (case-insensitive) | Order Execution Type. |
| `--quantity`| `-q` | Float | Positive numeric | Number of contracts to open. |
| `--price` | `-p` | Float | Positive numeric | Limit execution price (required for `LIMIT` order, omitted for `MARKET`). |
| `--debug` | | Flag | | Enables verbose debug logs on the terminal. |

---

### Command Examples

#### 1. Place a MARKET BUY Order
Places a market order to buy 0.05 BTC contracts.
```bash
python cli.py -s BTCUSDT -d BUY -t MARKET -q 0.05
```

**Terminal Output:**
```text
==================================================
               ORDER PLACEMENT SUCCESS
==================================================
Symbol:          BTCUSDT
Order ID:        22542220324
Client OrderID:  android_5eb2f567b57b4f539e0
Side:            BUY
Type:            MARKET
Status:          NEW
Quantity (Orig): 0.050
Time In Force:   GTC
==================================================
Please check logs/trading.log for the full API response.
```

#### 2. Place a LIMIT SELL Order
Places a limit order to sell 1.5 ETH contracts at $1850.5.
```bash
python cli.py -s ETHUSDT -d SELL -t LIMIT -q 1.5 -p 1850.5
```

**Terminal Output:**
```text
==================================================
               ORDER PLACEMENT SUCCESS
==================================================
Symbol:          ETHUSDT
Order ID:        22542299810
Client OrderID:  android_5eb2f567b57b4f539f1
Side:            SELL
Type:            LIMIT
Status:          NEW
Quantity (Orig): 1.500
Limit Price:     1850.50
Time In Force:   GTC
==================================================
Please check logs/trading.log for the full API response.
```

#### 3. Parameter Validation Failure
Attempting to place a LIMIT order without specifying a price:
```bash
python cli.py -s BTCUSDT -d BUY -t LIMIT -q 0.05
```

**Terminal Output:**
```text
[Validation Error] Price is required for LIMIT orders.
```

#### 4. Invalid API Credentials
Running the bot with incorrect or expired credentials:
```bash
python cli.py -s BTCUSDT -d BUY -t MARKET -q 0.05
```

**Terminal Output:**
```text
[Authentication Error] Authentication failed. Please verify API keys. (Binance Error: API-key format invalid.)
```

---

## Log Output Example (`logs/trading.log`)

The file `logs/trading.log` provides traceability for API requests/responses. Example:

```text
2026-06-08 17:35:10,742 [INFO] [bot.orders] (orders.py:43) - API REQUEST -> Place Futures Order: Symbol: ETHUSDT | Side: SELL | Type: LIMIT | Quantity: 1.5 | Price: 1850.5
2026-06-08 17:35:10,742 [DEBUG] [bot.orders] (orders.py:56) - API Payload: {'symbol': 'ETHUSDT', 'side': 'SELL', 'type': 'LIMIT', 'quantity': 1.5, 'price': '1850.5', 'timeInForce': 'GTC'}
2026-06-08 17:35:11,180 [INFO] [bot.orders] (orders.py:63) - API RESPONSE -> Order Placed Successfully. OrderID: 22542299810 | Status: NEW | ClientOrderID: android_5eb2f567b57b4f539f1
```
