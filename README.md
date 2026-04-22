# Binance Futures Trading Bot

A simple Python CLI tool for placing orders on Binance Futures Testnet. Supports MARKET and LIMIT orders with proper validation and logging.

## Setup

1. Install dependencies:
```bash
pip install -r requirements.txt
```

2. Create a `.env` file with your Binance Futures Testnet API credentials:
```
BINANCE_API_KEY=your_api_key_here
BINANCE_API_SECRET=your_secret_key_here
```

Get your testnet API keys from: https://testnet.binancefuture.com

## Usage

### Market Order
```bash
python -m bot.cli --symbol BTCUSDT --side BUY --type MARKET --quantity 0.001
```

### Limit Order
```bash
python -m bot.cli --symbol BTCUSDT --side SELL --type LIMIT --quantity 0.001 --price 50000
```

### Parameters
- `--symbol`: Trading pair (e.g., BTCUSDT, ETHUSDT)
- `--side`: BUY or SELL
- `--type`: MARKET or LIMIT
- `--quantity`: Order quantity
- `--price`: Price (required for LIMIT orders only)

## Notes

- Uses Binance Futures Testnet (no real money)
- Logs are saved in `logs/` directory
- All orders require valid API credentials in `.env` file

## Project Structure
```
trading_bot/
├── bot/
│   ├── client.py       # API client
│   ├── orders.py       # Order logic
│   ├── validators.py   # Input validation
│   ├── cli.py          # CLI interface
│   └── logging_config.py
├── logs/               # Log files
├── .env                # API credentials (create this)
├── .env.example        # Template
└── requirements.txt
```
