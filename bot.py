# trading bot core: BasicBot
import time
import hmac
import hashlib
import requests
from urllib.parse import urlencode
import logging

class BasicBot:
    """Simplified Binance Futures (USDT-M) REST client for signed endpoints.

    Notes:
    - Uses HMAC-SHA256 signatures per Binance API.
    - Sends signature via query string; request body is empty for POST (this is compatible with Binance).
    - This is simplified for educational/testing on Testnet.
    """

    def __init__(self, api_key: str, api_secret: str, base_url: str = None, timeout: int = 10):
        self.api_key = api_key
        self.api_secret = api_secret
        self.timeout = timeout
        self.base_url = base_url.rstrip('/') if base_url else "https://testnet.binancefuture.com"
        self.session = requests.Session()
        self.session.headers.update({"X-MBX-APIKEY": self.api_key})
        self.logger = logging.getLogger("trading_bot.BasicBot")
        self.logger.debug("BasicBot initialized with base_url=%s", self.base_url)

    def _now_ms(self) -> int:
        return int(time.time() * 1000)

    def _sign(self, params: dict) -> str:
        # Build query string in a deterministic order
        qs = urlencode(params, doseq=True)
        return hmac.new(self.api_secret.encode('utf-8'), qs.encode('utf-8'), hashlib.sha256).hexdigest()

    def _request(self, method: str, path: str, params: dict = None):
        if params is None:
            params = {}
        params = {k: v for k, v in params.items() if v is not None}
        params['timestamp'] = self._now_ms()
        qs = urlencode(params, doseq=True)
        signature = hmac.new(self.api_secret.encode('utf-8'), qs.encode('utf-8'), hashlib.sha256).hexdigest()
        url = f"{self.base_url}{path}?{qs}&signature={signature}"
        self.logger.info("API Request: %s %s", method, url)
        try:
            resp = self.session.request(method, url, timeout=self.timeout)
            self.logger.info("API Response [%s]: %s", resp.status_code, resp.text)
            resp.raise_for_status()
            return resp.json()
        except requests.RequestException as exc:
            self.logger.exception("HTTP error during API request: %s", exc)
            raise

    def place_market_order(self, symbol: str, side: str, quantity: float, newClientOrderId: str = None, reduceOnly: bool = False):
        """Place a MARKET order."""
        params = {
            'symbol': symbol.upper(),
            'side': side.upper(),
            'type': 'MARKET',
            'quantity': quantity,
            'newClientOrderId': newClientOrderId
        }
        if reduceOnly:
            params['reduceOnly'] = 'true'
        return self._request('POST', '/fapi/v1/order', params)

    def place_limit_order(self, symbol: str, side: str, quantity: float, price: float, timeInForce: str = 'GTC', newClientOrderId: str = None):
        """Place a LIMIT order."""
        params = {
            'symbol': symbol.upper(),
            'side': side.upper(),
            'type': 'LIMIT',
            'timeInForce': timeInForce,
            'quantity': quantity,
            'price': price,
            'newClientOrderId': newClientOrderId
        }
        return self._request('POST', '/fapi/v1/order', params)

    def get_order(self, symbol: str, orderId: int = None, origClientOrderId: str = None):
        params = {
            'symbol': symbol.upper(),
            'orderId': orderId,
            'origClientOrderId': origClientOrderId
        }
        return self._request('GET', '/fapi/v1/order', params)

    def cancel_order(self, symbol: str, orderId: int = None, origClientOrderId: str = None):
        params = {
            'symbol': symbol.upper(),
            'orderId': orderId,
            'origClientOrderId': origClientOrderId
        }
        return self._request('DELETE', '/fapi/v1/order', params)

    def twap(self, symbol: str, side: str, total_quantity: float, slices: int = 5, interval_seconds: int = 10, simulate: bool = False):
        """Simple TWAP: slices the total_quantity into N market orders spaced by interval_seconds.

        If simulate=True, the function only logs intended slices and returns simulated results.
        """
        per_slice = float(total_quantity) / max(int(slices), 1)
        results = []
        for i in range(int(slices)):
            if simulate:
                self.logger.info("TWAP simulate: slice %d/%d %s %s %s", i+1, slices, side, per_slice, symbol)
                results.append({'slice': i+1, 'status': 'simulated', 'qty': per_slice})
            else:
                res = self.place_market_order(symbol=symbol, side=side, quantity=per_slice)
                results.append({'slice': i+1, 'status': 'executed', 'response': res})
                time.sleep(interval_seconds)
        return results
