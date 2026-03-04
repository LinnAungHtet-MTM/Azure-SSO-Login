from flask import Flask
from flask_cors import CORS
from flask_session import Session
import auth

app = Flask(__name__)
app.secret_key = "secret"
app.config["SESSION_TYPE"] = "filesystem"

Session(app)

CORS(app, supports_credentials=True)

app.add_url_rule("/login", "login", auth.login)
app.add_url_rule("/callback", "callback", auth.callback)
app.add_url_rule("/logout", "logout", auth.logout)
app.add_url_rule("/me", "me", auth.me)

if __name__ == "__main__":
    app.run(port=5000)