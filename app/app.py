import json
import logging
import os
import time
import uuid
from pathlib import Path

from flask import Flask, Response, abort, g, jsonify, render_template, request
from prometheus_client import (
    CONTENT_TYPE_LATEST,
    Counter,
    Gauge,
    Histogram,
    generate_latest,
)

# Application configuration
BASE_DIR = Path(__file__).resolve().parent
DATA_FILE = BASE_DIR / "data" / "facilities.json"

APP_VERSION = os.getenv("APP_VERSION", "1.0.0")

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(message)s",
)

logger = logging.getLogger("greengrid")

app = Flask(__name__)

# Prometheus metrics
REQUEST_COUNT = Counter(
    "greengrid_http_requests_total",
    "Total HTTP requests",
    ["method", "endpoint", "status"],
)

REQUEST_DURATION = Histogram(
    "greengrid_request_duration_seconds",
    "HTTP request duration",
    ["endpoint"],
)

APPLICATION_HEALTH = Gauge(
    "greengrid_application_healthy",
    "Application health: 1 healthy, 0 unhealthy",
)


def is_forced_failure():
    return os.getenv("APP_FORCE_FAILURE", "false").lower() == "true"


def get_facilities():
    with open(DATA_FILE, encoding="utf-8") as file:
        return json.load(file)


def calculate_summary(facilities):
    return {
        "total_facilities": len(facilities),
        "total_generation": sum(
            facility["generation"] for facility in facilities
        ),
        "offline_facilities": sum(
            1 for facility in facilities
            if facility["status"].lower() == "offline"
        ),
    }


@app.before_request
def before_request():
    g.start_time = time.perf_counter()
    g.request_id = request.headers.get("X-Request-ID", str(uuid.uuid4()))

    # Keep metrics accessible during a controlled failure.
    if is_forced_failure() and request.endpoint != "metrics":
        APPLICATION_HEALTH.set(0)
        return jsonify({
            "status": "unhealthy",
            "version": APP_VERSION,
            "request_id": g.request_id,
            "message": "Controlled application failure",
        }), 503


@app.after_request
def after_request(response):
    duration = time.perf_counter() - g.get("start_time", time.perf_counter())

    endpoint = request.endpoint or "unknown"

    REQUEST_COUNT.labels(
        request.method,
        endpoint,
        str(response.status_code),
    ).inc()

    REQUEST_DURATION.labels(endpoint).observe(duration)

    APPLICATION_HEALTH.set(0 if is_forced_failure() else 1)

    response.headers["X-Request-ID"] = g.get("request_id", "")

    logger.info(
        "request_id=%s method=%s endpoint=%s status=%s duration=%.4f",
        g.get("request_id"),
        request.method,
        endpoint,
        response.status_code,
        duration,
    )

    return response


@app.route("/")
def dashboard():
    facilities = get_facilities()

    summary = calculate_summary(facilities)

    display_facilities = []

    for facility in facilities:
        item = dict(facility)

        item["generation_pct"] = round(
            item["generation"] / item["target"] * 100
        ) if item["target"] else 0

        display_facilities.append(item)

    return render_template(
        "index.html",
        facilities=display_facilities,
        summary=summary,
        app_version=APP_VERSION,
    )


@app.route("/health")
def health():
    return jsonify({
        "status": "healthy",
        "version": APP_VERSION,
    }), 200


@app.route("/api/facilities")
def facility_api():
    facilities = get_facilities()

    return jsonify({
        "facilities": facilities,
        "summary": calculate_summary(facilities),
    })


@app.route("/metrics")
def metrics():
    return Response(
        generate_latest(),
        content_type=CONTENT_TYPE_LATEST,
    )


@app.errorhandler(500)
def internal_error(error):
    logger.exception("Application internal error: %s", error)

    return jsonify({
        "status": "error",
        "message": "Internal application error",
    }), 500


if __name__ == "__main__":
    logger.info("Starting GreenGrid application version %s", APP_VERSION)

    app.run(
        host="0.0.0.0",
        port=5000,
        debug=False,
    )
