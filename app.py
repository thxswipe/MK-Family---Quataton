from flask import Flask, render_template, request, jsonify
from assistant import assistant

app = Flask(__name__)


# Главная страница чата
@app.route("/")
def index():
    return render_template("index.html")


# Получение сообщений от пользователя
@app.route("/api/chat", methods=["POST"])
def chat():
    data = request.get_json()

    if not data:
        return jsonify({"error": "Некорректный запрос"}), 400

    message = data.get("message", "").strip()
    user_id = data.get("user_id", "web_user")

    if not message:
        return jsonify({"error": "Сообщение пустое"}), 400

    try:
        response = assistant.process_message(message, user_id)

        return jsonify({
            "response": response
        })

    except Exception as e:
        print("Ошибка обработки сообщения:", e)

        return jsonify({
            "response": "Извините, произошла техническая ошибка. Попробуйте ещё раз."
        }), 500


if __name__ == "__main__":
    app.run(debug=True, host="127.0.0.1", port=5000)