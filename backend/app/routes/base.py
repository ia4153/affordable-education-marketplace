from flask import Blueprint, jsonify

base_bp = Blueprint("base", __name__)


@base_bp.route("/health", methods=["GET"])
def healthcheck():
    return jsonify({"status": "ok"})



