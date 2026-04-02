import os

from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS
from chat import ask_question, chat_history

app = Flask(__name__, static_folder="frontend/dist", static_url_path="")
CORS(
    app,
    resources={r"/api/*": {"origins": ["http://localhost:5173", "http://localhost:5000"]}},
    methods=["GET", "POST"],
    allow_headers=["Content-Type"],
)


@app.route("/api/chat", methods=["POST"])
def chat():
    """Chat endpoint that handles user questions"""
    data = request.json
    question = data.get("question")
    
    if not question:
        return jsonify({"error": "No question provided"}), 400
    
    try:
        response = ask_question(question)
        
        return jsonify({
            "status_code": 200,
            "response": response
        }), 200
    
    except Exception as e:
        return jsonify({
            "status_code": 500,
            "error": str(e)
        }), 500


@app.route("/api/reset", methods=["POST"])
def reset_chat():
    """Reset chat history"""
    chat_history.clear()
    return jsonify({"message": "Chat history cleared"}), 200


@app.route("/api/history", methods=["GET"])
def get_history():
    """Get current chat history"""
    history_list = [
        {"role": msg.__class__.__name__, "content": msg.content}
        for msg in chat_history
    ]
    return jsonify({"history": history_list}), 200


@app.route("/", defaults={"path": ""})
@app.route("/<path:path>")
def serve_frontend(path: str):
    """Serve the built frontend (single-port deployment)."""
    if path and os.path.exists(os.path.join(app.static_folder, path)):
        return send_from_directory(app.static_folder, path)
    return send_from_directory(app.static_folder, "index.html")


if __name__ == "__main__":
    app.run(debug=True, port=5000)