# ============================================================
#  app.py  —  Live Doubt Board (SSE + Redis)
# ============================================================
#  Flow:
#   1. Every open tab runs  new EventSource("/stream")  -> kept open
#   2. A student types a doubt -> fetch POST /ask_doubt
#   3. This file calls sse.publish(...)  -> doubt goes to Redis
#   4. The /stream blueprint pushes it to EVERY open tab
#      (teacher + all classmates) instantly.
# ============================================================

from flask import Flask, render_template, request, jsonify
from flask_sse import sse      # ready-made SSE Blueprint
import redis

app = Flask(__name__)
app.config["REDIS_URL"] = "redis://localhost:6379"   # Redis is REQUIRED for flask-sse

# final URL = "/stream" + "" = "/stream"
app.register_blueprint(sse, url_prefix="/stream")


@app.route('/')
def home():
    return render_template('index.html')


# Students send their doubt with a normal POST (SSE is one-way only)
@app.route('/ask_doubt', methods=['POST'])
def ask_doubt():
    data = request.json                  # JSON body -> Python dict
    doubt = data.get("doubt", "")

    if not doubt:
        return jsonify(status="error", message="Doubt cannot be empty"), 400

    with app.app_context():
        # Push the doubt to ALL open tabs.
        # Event name is 'doubt' -> client listens with addEventListener('doubt', ...)
        sse.publish({"doubt": doubt}, type='doubt')

    return jsonify(status="success", message="Doubt posted")


if __name__ == "__main__":
    app.run(debug=True)
