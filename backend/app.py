from flask import Flask, jsonify
from flask_cors import CORS
from login import login_bp
from cadastro import cadastro_bp
from agenda import agenda_bp

app = Flask(__name__)

CORS(app, resources={r"/*": {"origins": "*"}})

app.register_blueprint(login_bp)
app.register_blueprint(cadastro_bp)
app.register_blueprint(agenda_bp)

@app.route("/", methods=["GET"])
def inicio():
    return jsonify({
        "mensagem": "Backend do Gym-System em funcionamento"
    })

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)
