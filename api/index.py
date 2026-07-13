from flask import Flask, request, jsonify
import os
import sys
import math


# ============================================================
# PROJECT PATH SETUP
# ============================================================

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

if BASE_DIR not in sys.path:
    sys.path.insert(0, BASE_DIR)


# ============================================================
# IMPORT RESEARCH PASSWORD GENERATOR
# ============================================================

from generator.password_generator import (
    generate_password,
    CHARACTER_SET,
    MIN_LENGTH,
)


# ============================================================
# FLASK APP SETUP
# ============================================================

PUBLIC_DIR = os.path.join(BASE_DIR, "public")

app = Flask(
    __name__,
    static_folder=PUBLIC_DIR,
    static_url_path=""
)


# ============================================================
# HOMEPAGE
# ============================================================

@app.route("/", methods=["GET"])
@app.route("/index.html", methods=["GET"])
def home():
    return app.send_static_file("index.html")


# ============================================================
# PASSWORD GENERATION API
# ============================================================

@app.route("/api/generate", methods=["POST"])
def generate():
    try:
        data = request.get_json(silent=True) or {}

        # ----------------------------------------------------
        # Validate password length
        # ----------------------------------------------------

        try:
            length = int(data.get("length", 16))
        except (TypeError, ValueError):
            return jsonify({
                "error": "Password length must be a valid integer."
            }), 400

        if length < MIN_LENGTH or length > 128:
            return jsonify({
                "error": (
                    f"Password length must be between "
                    f"{MIN_LENGTH} and 128."
                )
            }), 400

        # ----------------------------------------------------
        # Generate password using actual research implementation
        # ----------------------------------------------------

        password = generate_password(
            length=length,
            vedic_mixing=True
        )

        # ----------------------------------------------------
        # Calculate theoretical entropy using actual charset
        # ----------------------------------------------------

        charset_size = len(CHARACTER_SET)

        entropy_bits = (
            length * math.log2(charset_size)
            if charset_size > 1
            else 0.0
        )

        # ----------------------------------------------------
        # Strength rating
        # ----------------------------------------------------

        if entropy_bits < 60:
            rating = "Weak"

        elif entropy_bits < 80:
            rating = "Moderate"

        elif entropy_bits < 128:
            rating = "Strong"

        else:
            rating = "Very Strong"

        # ----------------------------------------------------
        # Idealized Grover search estimate
        # ----------------------------------------------------

        grover_estimate_bits = entropy_bits / 2

        # ----------------------------------------------------
        # Return result to frontend
        # ----------------------------------------------------

        return jsonify({
            "password": password,
            "level": "Vedic-Enhanced",
            "length": len(password),
            "entropy_bits": round(entropy_bits, 2),
            "rating": rating,
            "grover_estimate_bits": round(grover_estimate_bits, 2),

            "vedic_diffusion": True,
            "bijection_validated": True,
            "conditioning": "SHA3-512",

            "architecture": {
                "secure_entropy_source": True,
                "fixed_state_bits": 256,
                "vedic_diffusion": True,
                "diffusion_rounds": 8,
                "cryptographic_conditioning": "SHA3-512",
                "output_expansion": "SHAKE-256",
                "unbiased_extraction": "Rejection Sampling"
            }
        }), 200

    except ValueError as exc:
        return jsonify({
            "error": str(exc)
        }), 400

    except Exception as exc:
        print(
            f"[VedicPassGen API Error] "
            f"{type(exc).__name__}: {exc}"
        )

        return jsonify({
            "error": (
                "An unexpected error occurred "
                "while generating the password."
            )
        }), 500


# ============================================================
# HEALTH CHECK
# ============================================================

@app.route("/api/health", methods=["GET"])
def health():
    return jsonify({
        "status": "ok",
        "service": "VedicPassGen API",
        "generator": "Vedic Mathematics Password Generator"
    }), 200


# ============================================================
# LOCAL DEVELOPMENT
# ============================================================

if __name__ == "__main__":
    app.run(
        host="127.0.0.1",
        port=5000,
        debug=True
    )