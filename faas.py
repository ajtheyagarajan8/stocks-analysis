import azure.functions as func
import yfinance as yf
import json

app = func.FunctionApp(
    http_auth_level=func.AuthLevel.FUNCTION
)

@app.route(route="stock", methods=["GET"])
def stock_search(req: func.HttpRequest):
    ticker = req.params.get("ticker", "").upper().strip()

    if not ticker:
        return func.HttpResponse(
            json.dumps({"error": "ticker required"}),
            status_code=400,
            mimetype="application/json"
        )

    try:
        stock = yf.Ticker(ticker)
        history = stock.history(period="1mo")

        if history.empty:
            return func.HttpResponse(
                json.dumps({"error": "No stock data found"}),
                status_code=404,
                mimetype="application/json"
            )

        latest = history.iloc[-1]

        result = {
            "ticker": ticker,
            "company": stock.info.get("shortName"),
            "currency": stock.info.get("currency"),
            "latest_price": float(latest["Close"]),
            "previous_close": (
                float(history.iloc[-2]["Close"])
                if len(history) > 1 else None
            )
        }

        return func.HttpResponse(
            json.dumps(result),
            mimetype="application/json"
        )

    except Exception:
        return func.HttpResponse(
            json.dumps({"error": "Stock lookup failed"}),
            status_code=502,
            mimetype="application/json"
        )