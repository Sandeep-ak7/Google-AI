import json
from risk_tool import calculate_risk
from gemini_cli import generate_investment_advice

async def app(scope, receive, send):
    if scope["type"] != "http":
        raise RuntimeError("Unsupported scope type")

    method = scope["method"]
    path = scope.get("path", "/")

    if path == "/":
        body = b"Investment Risk Advisor service is running."
        headers = [(b"content-type", b"text/plain; charset=utf-8")]
        await send({"type": "http.response.start", "status": 200, "headers": headers})
        await send({"type": "http.response.body", "body": body})
        return

    if path == "/risk" and method == "POST":
        body_bytes = b""
        more_body = True
        while more_body:
            message = await receive()
            if message["type"] == "http.request":
                body_bytes += message.get("body", b"")
                more_body = message.get("more_body", False)

        try:
            payload = json.loads(body_bytes.decode("utf-8"))
            age = int(payload["age"])
            salary = int(payload["salary"])
            expenses = int(payload["expenses"])
            savings = int(payload["savings"])
        except (ValueError, KeyError, json.JSONDecodeError):
            error_body = json.dumps({"error": "Invalid payload. Provide age, salary, expenses, and savings."}).encode("utf-8")
            headers = [(b"content-type", b"application/json; charset=utf-8")]
            await send({"type": "http.response.start", "status": 400, "headers": headers})
            await send({"type": "http.response.body", "body": error_body})
            return

        risk = calculate_risk(age, salary, expenses, savings)
        response = json.dumps({"risk": risk}).encode("utf-8")
        headers = [(b"content-type", b"application/json; charset=utf-8")]
        await send({"type": "http.response.start", "status": 200, "headers": headers})
        await send({"type": "http.response.body", "body": response})
        return

    if path == "/advice" and method == "POST":
        body_bytes = b""
        more_body = True
        while more_body:
            message = await receive()
            if message["type"] == "http.request":
                body_bytes += message.get("body", b"")
                more_body = message.get("more_body", False)

        try:
            payload = json.loads(body_bytes.decode("utf-8"))
            age = int(payload["age"])
            salary = int(payload["salary"])
            expenses = int(payload["expenses"])
            savings = int(payload["savings"])
        except (ValueError, KeyError, json.JSONDecodeError):
            error_body = json.dumps({"error": "Invalid payload. Provide age, salary, expenses, and savings."}).encode("utf-8")
            headers = [(b"content-type", b"application/json; charset=utf-8")]
            await send({"type": "http.response.start", "status": 400, "headers": headers})
            await send({"type": "http.response.body", "body": error_body})
            return

        risk = calculate_risk(age, salary, expenses, savings)
        advice = generate_investment_advice(age, salary, expenses, savings, risk)
        response = json.dumps({"risk": risk, "advice": advice}).encode("utf-8")
        headers = [(b"content-type", b"application/json; charset=utf-8")]
        await send({"type": "http.response.start", "status": 200, "headers": headers})
        await send({"type": "http.response.body", "body": response})
        return

    headers = [(b"content-type", b"application/json; charset=utf-8")]
    body = json.dumps({"error": "Not found"}).encode("utf-8")
    await send({"type": "http.response.start", "status": 404, "headers": headers})
    await send({"type": "http.response.body", "body": body})
