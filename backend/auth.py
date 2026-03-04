import requests
import urllib.parse
import jwt
import secrets
import time
from flask import redirect, request, jsonify, session
from jwt.algorithms import RSAAlgorithm
from config import *

OPENID_CONFIG = f"https://login.microsoftonline.com/{TENANT_ID}/v2.0/.well-known/openid-configuration"

_cached_keys = None
_cached_time = 0

def get_signing_keys():
    global _cached_keys, _cached_time

    if _cached_keys and time.time() - _cached_time < 3600:
        return _cached_keys

    config = requests.get(OPENID_CONFIG).json()
    jwks_uri = config["jwks_uri"]
    jwks = requests.get(jwks_uri).json()

    _cached_keys = jwks["keys"]
    _cached_time = time.time()

    return _cached_keys

def login():
    state = secrets.token_urlsafe(16)
    session["oauth_state"] = state

    params = {
        "client_id": CLIENT_ID,
        "response_type": "code",
        "redirect_uri": REDIRECT_URI,
        "response_mode": "query",
        "scope": SCOPE,
        "state": state,
    }

    url = AUTHORIZE_URL + "?" + urllib.parse.urlencode(params)
    return redirect(url)

def callback():
    code = request.args.get("code")
    state = request.args.get("state")

    if state != session.get("oauth_state"):
        return "Invalid state parameter", 400

    data = {
        "client_id": CLIENT_ID,
        "client_secret": CLIENT_SECRET,
        "grant_type": "authorization_code",
        "code": code,
        "redirect_uri": REDIRECT_URI,
        "scope": SCOPE,
    }

    token_response = requests.post(TOKEN_URL, data=data)
    tokens = token_response.json()

    if "id_token" not in tokens:
        return jsonify(tokens), 400

    id_token = tokens["id_token"]
    access_token = tokens["access_token"]
    refresh_token = tokens.get("refresh_token")

    payload = verify_id_token(id_token)

    # Store tokens in session
    session["user"] = payload.get("preferred_username")
    session["access_token"] = access_token
    session["refresh_token"] = refresh_token

    response = redirect(f"{FRONTEND_URL}/users")

    response.set_cookie(
        "logged_in",
        "true",
        httponly=True,
        secure=True,
        samesite="Lax"
    )

    return response

def verify_id_token(token):
    signing_keys = get_signing_keys()

    unverified_header = jwt.get_unverified_header(token)

    rsa_key = next(
        key for key in signing_keys
        if key["kid"] == unverified_header["kid"]
    )

    public_key = RSAAlgorithm.from_jwk(rsa_key)

    payload = jwt.decode(
        token,
        public_key,
        algorithms=["RS256"],
        audience=CLIENT_ID,
        issuer=f"https://login.microsoftonline.com/{TENANT_ID}/v2.0"
    )

    return payload

def logout():
    session.clear()
    response = redirect(FRONTEND_URL)
    response.delete_cookie("logged_in")
    return response

def me():
    if "user" not in session:
        return jsonify({"error": "Unauthorized"}), 401

    return jsonify({
        "user": session["user"]
    })