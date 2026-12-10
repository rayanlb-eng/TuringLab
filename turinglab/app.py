"""Flask routes for the TuringLab simulator."""

from flask import Flask, jsonify, render_template, request
from werkzeug.exceptions import RequestEntityTooLarge

from .engine import MACHINES, MachineRunner


def _machine_payload(machine):
    return {
        "name": machine.name,
        "description": machine.description,
        "states": sorted(machine.states),
        "initial_state": machine.initial_state,
        "accept_states": sorted(machine.accept_states),
        "reject_states": sorted(machine.reject_states),
        "alphabet": sorted(machine.alphabet),
        "transitions": [
            {"state": state, "read": symbol, "write": transition.write,
             "move": transition.move, "next_state": transition.next_state}
            for (state, symbol), transition in machine.transitions.items()
        ],
    }


def create_app():
    app = Flask(__name__, template_folder="../templates", static_folder="../static")
    app.config["MAX_CONTENT_LENGTH"] = 16 * 1024

    @app.errorhandler(RequestEntityTooLarge)
    def request_too_large(_error):
        return jsonify({"error": "La requête dépasse la taille maximale autorisée."}), 413

    @app.get("/")
    def index():
        return render_template("index.html")

    @app.get("/api/machines")
    def machines():
        return jsonify({key: _machine_payload(machine) for key, machine in MACHINES.items()})

    @app.post("/api/simulate")
    def simulate():
        payload = request.get_json(silent=True)
        if not isinstance(payload, dict):
            return jsonify({"error": "Le corps doit être un objet JSON."}), 400
        key, tape = payload.get("machine"), payload.get("input")
        if not isinstance(key, str) or key not in MACHINES:
            return jsonify({"error": "Machine inconnue."}), 400
        try:
            runner = MachineRunner(MACHINES[key], tape, payload.get("max_steps", 1000))
        except ValueError as exc:
            return jsonify({"error": str(exc)}), 400
        return jsonify(runner.run())

    return app
