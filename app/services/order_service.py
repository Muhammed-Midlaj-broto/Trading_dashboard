from app.client import BinanceClient
from app.validators import validate_order

client = BinanceClient()


async def create_order(symbol, side, order_type, quantity, price=None):

    validate_order(symbol, side, order_type, quantity, price)

    data = {
        "symbol": symbol,
        "side": side,
        "type": order_type,
        "quantity": quantity
    }

    if order_type == "LIMIT":
        data["price"] = price
        data["timeInForce"] = "GTC"

    return await client.place_order(data)