import secrets
from flask import Flask, jsonify, request
from werkzeug.security import check_password_hash, generate_password_hash
from tickets import TicketSystem

MAX_FAILED_LOGINS = 5


def create_app(users):
    """users: {name: (password, role)}"""
    app = Flask(__name__)
    system = TicketSystem()
    accounts = {n: (generate_password_hash(p), r) for n, (p, r) in users.items()}
    tokens, failures, owners = {}, {}, {}

    def current_user():
        return tokens.get(request.headers.get("Authorization", "").removeprefix("Bearer "))

    def error(message, code):
        return jsonify(error=message), code

    @app.post("/login")
    def login():
        data = request.get_json(silent=True) or {}
        name, password = str(data.get("username", "")), str(data.get("password", ""))
        if failures.get(name, 0) >= MAX_FAILED_LOGINS:
            return error("account locked", 429)
        if name not in accounts or not check_password_hash(accounts[name][0], password):
            failures[name] = failures.get(name, 0) + 1
            return error("invalid credentials", 401)
        failures.pop(name, None)
        token = secrets.token_urlsafe(32)
        tokens[token] = name
        return jsonify(token=token)

    @app.post("/tickets")
    def create():
        user = current_user()
        if not user:
            return error("login required", 401)
        data = request.get_json(silent=True) or {}
        try:
            ticket_id = system.create(str(data.get("title", "")), data.get("priority", "medium"))
        except ValueError as e:
            return error(str(e), 400)
        owners[ticket_id] = user
        return jsonify(id=ticket_id), 201

    @app.get("/tickets/<int:ticket_id>")
    def read(ticket_id):
        user = current_user()
        if not user:
            return error("login required", 401)
        if ticket_id not in owners or (owners[ticket_id] != user and accounts[user][1] != "admin"):
            return error("not found", 404)
        return jsonify(system.tickets[ticket_id])

    @app.post("/tickets/<int:ticket_id>/advance")
    def advance(ticket_id):
        user = current_user()
        if not user:
            return error("login required", 401)
        if accounts[user][1] != "admin":
            return error("admin only", 403)
        if ticket_id not in owners:
            return error("not found", 404)
        try:
            return jsonify(status=system.advance(ticket_id))
        except ValueError as e:
            return error(str(e), 409)

    return app
