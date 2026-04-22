import os
import time
import hmac
import hashlib
import logging
import requests
from typing import Dict, Any
from urllib.parse import urlencode

logger = logging.getLogger(__name__)


class BinanceClientError(Exception):
    """Custom exception for Binance API errors."""
    pass


class BinanceClient:
    """Client for Binance Futures Testnet API."""
    
    def __init__(self, api_key: str = None, api_secret: str = None):
        """Initialize client with API credentials from env vars."""
        self.base_url = "https://testnet.binancefuture.com"
        self.api_key = api_key or os.getenv('BINANCE_API_KEY')
        self.api_secret = api_secret or os.getenv('BINANCE_API_SECRET')
        
        if not self.api_key or not self.api_secret:
            raise BinanceClientError(
                "API credentials not found. Set BINANCE_API_KEY and BINANCE_API_SECRET "
                "environment variables."
            )
        
        logger.info("Binance client initialized")
    
    def _generate_signature(self, params: Dict[str, Any]) -> str:
        """Generate HMAC SHA256 signature for request."""
        query_string = urlencode(params)
        signature = hmac.new(
            self.api_secret.encode('utf-8'),
            query_string.encode('utf-8'),
            hashlib.sha256
        ).hexdigest()
        
        logger.debug(f"Generated signature for params")
        return signature
    
    def _send_request(self, method: str, endpoint: str, params: Dict[str, Any] = None) -> Dict[str, Any]:
        """Send HTTP request to Binance API."""
        url = f"{self.base_url}{endpoint}"
        headers = {'X-MBX-APIKEY': self.api_key}
        
        if params is None:
            params = {}
        
        params['timestamp'] = int(time.time() * 1000)
        params['signature'] = self._generate_signature(params)
        
        logger.info(f"Sending {method} request to {endpoint}")
        logger.debug(f"Request params: {params}")
        
        try:
            if method == 'POST':
                response = requests.post(url, headers=headers, params=params, timeout=10)
            elif method == 'GET':
                response = requests.get(url, headers=headers, params=params, timeout=10)
            else:
                raise BinanceClientError(f"Unsupported HTTP method: {method}")
            
            logger.info(f"Response status: {response.status_code}")
            logger.debug(f"Response body: {response.text}")
            
            if response.status_code != 200:
                error_msg = f"API request failed with status {response.status_code}"
                try:
                    error_data = response.json()
                    if 'msg' in error_data:
                        error_msg = f"{error_msg}: {error_data['msg']}"
                except:
                    error_msg = f"{error_msg}: {response.text}"
                
                logger.error(error_msg)
                raise BinanceClientError(error_msg)
            
            return response.json()
            
        except requests.exceptions.Timeout:
            error_msg = "Request timed out"
            logger.error(error_msg)
            raise BinanceClientError(error_msg)
        
        except requests.exceptions.ConnectionError:
            error_msg = "Connection failed"
            logger.error(error_msg)
            raise BinanceClientError(error_msg)
        
        except requests.exceptions.RequestException as e:
            error_msg = f"Network error: {str(e)}"
            logger.error(error_msg)
            raise BinanceClientError(error_msg)
    
    def place_order(self, symbol: str, side: str, order_type: str, 
                   quantity: float, price: float = None) -> Dict[str, Any]:
        """Place an order on Binance Futures."""
        params = {
            'symbol': symbol,
            'side': side,
            'type': order_type,
            'quantity': quantity
        }
        
        if order_type == 'LIMIT':
            if price is None:
                raise BinanceClientError("Price is required for LIMIT orders")
            params['price'] = price
            params['timeInForce'] = 'GTC'
        
        logger.info(f"Placing {order_type} {side} order for {quantity} {symbol}")
        
        try:
            response = self._send_request('POST', '/fapi/v1/order', params)
            logger.info(f"Order placed successfully: {response.get('orderId')}")
            return response
        
        except BinanceClientError as e:
            if "Invalid symbol" in str(e):
                raise BinanceClientError(f"Invalid trading symbol: {symbol}")
            elif "Insufficient balance" in str(e):
                raise BinanceClientError("Insufficient balance")
            elif "Too many requests" in str(e) or "429" in str(e):
                raise BinanceClientError("Rate limit exceeded")
            else:
                raise
