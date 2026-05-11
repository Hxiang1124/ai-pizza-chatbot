from flask import Flask, request, send_from_directory
from flask_cors import CORS
from logic import handle_message

app = Flask(__name__)
app.secret_key = "supersecretkey"
CORS(app, supports_credentials=True, origins=["http://127.0.0.1:5000"])

@app.route("/")
def home():
    return send_from_directory(".", "pizza_chatbot_ui.html")

@app.route("/chat", methods=["POST"])
def chat():
    user_input = request.json["message"]
    reply = handle_message(user_input)
    return {"reply": reply}

if __name__ == "__main__":
    app.run()