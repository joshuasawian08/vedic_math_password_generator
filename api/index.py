"""
Flask API and web entry point for the
Vedic Mathematics Password Generator.

This module:

    1. Serves the frontend from the public/ directory.
    2. Provides the /api/generate endpoint.
    3. Provides the /api/health endpoint.
    4. Uses the actual research generator implementation from:
       generator/password_generator.py

The same core generator is shared by:

    - main.py
    - gui.py
    - api/index.py
"""

from __future__ import annotations

import math
import os
import sys

from flask import Flask, jsonify, request


# ============================================================
# PROJECT PATH SETUP
# ============================================================

# Absolute path to the project root directory.
#
# Project structure:
#
# VedicPassGen/
# ├── api/
# │   └── index.py
# ├── generator/
# ├── public/
# ├── vedic/
# └── ...
#
# Since this file is located inside api/, moving up one
# directory gives us the project root.

BASE_DIR = os.path.dirname(
    os.path.dirname(
        os.path.abspath(__file__)
    )
)


# Add the project root to Python's import path if necessary.
#
# This allows imports such as:
#
#     from generator.password_generator import ...
#
# to work when the application runs locally or on Vercel.

if BASE_DIR not in sys.path:
    sys.path.insert(0, BASE_DIR)


# ============================================================
# IMPORT RESEARCH PASSWORD GENERATOR
# ============================================================

from generator.password_generator import (
    CHARACTER_SET,
    MAX_LENGTH,
    MIN_LENGTH,
    generate_password,
)


# ============================================================
# FLASK APP SETUP
# ============================================================

# Frontend files are stored in:
#
#     public/index.html
#     public/style.css
#     public/script.js

PUBLIC_DIR = os.path.join(
    BASE_DIR,
    "public"
)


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
    """
    Serve the main VedicPassGen web interface.
    """

    return app.send_static_file("index.html")


# ============================================================
# PASSWORD GENERATION API
# ============================================================

@app.route("/api/generate", methods=["POST"])
def generate():
    """
    Generate a password using the actual research implementation.

    Expected JSON request:

        {
            "length": 16
        }

    Example successful response:

        {
            "password": "...",
            "level": "Vedic-Enhanced",
            "length": 16,
            "entropy_bits": 102.28,
            "rating": "Strong",
            "grover_estimate_bits": 51.14
        }
    """

    try:

        # ----------------------------------------------------
        # READ JSON REQUEST
        # ----------------------------------------------------

        data = request.get_json(
            silent=True
        ) or {}


        # ----------------------------------------------------
        # VALIDATE PASSWORD LENGTH
        # ----------------------------------------------------

        try:
            length = int(
                data.get("length", 16)
            )

        except (TypeError, ValueError):

            return jsonify({
                "error": (
                    "Password length must be "
                    "a valid integer."
                )
            }), 400


        if (
            length < MIN_LENGTH
            or length > MAX_LENGTH
        ):

            return jsonify({
                "error": (
                    f"Password length must be between "
                    f"{MIN_LENGTH} and {MAX_LENGTH}."
                )
            }), 400


        # ----------------------------------------------------
        # GENERATE PASSWORD
        # ----------------------------------------------------

        # The actual generation algorithm remains entirely in:
        #
        #     generator/password_generator.py
        #
        # Vedic mixing is explicitly enabled here.

        password = generate_password(
            length=length,
            vedic_mixing=True,
        )


        # ----------------------------------------------------
        # THEORETICAL ENTROPY
        # ----------------------------------------------------

        # Calculate entropy from the actual character set used
        # by the generator rather than hardcoding its size.

        charset_size = len(
            CHARACTER_SET
        )


        entropy_bits = (
            length * math.log2(charset_size)
            if charset_size > 1
            else 0.0
        )


        # ----------------------------------------------------
        # STRENGTH RATING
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
        # IDEALIZED GROVER SEARCH ESTIMATE
        # ----------------------------------------------------

        # Under the idealized generic Grover-search model,
        # exhaustive-search complexity is commonly represented
        # as approximately half the classical entropy bits.
        #
        # This is an estimate of generic search complexity.
        # It is NOT proof of universal quantum security.

        grover_estimate_bits = (
            entropy_bits / 2
        )


        # ----------------------------------------------------
        # RETURN RESULT
        # ----------------------------------------------------

        return jsonify({

            # Generated output
            "password": password,

            # Generator mode
            "level": "Vedic-Enhanced",

            # Password properties
            "length": len(password),

            "entropy_bits": round(
                entropy_bits,
                2
            ),

            "rating": rating,

            # Idealized generic quantum-search estimate
            "grover_estimate_bits": round(
                grover_estimate_bits,
                2
            ),


            # ------------------------------------------------
            # RESEARCH FEATURES
            # ------------------------------------------------

            "vedic_diffusion": True,

            "bijection_validated": True,

            "conditioning": "SHA3-512",


            # ------------------------------------------------
            # ARCHITECTURE DESCRIPTION
            # ------------------------------------------------

            "architecture": {

                "secure_entropy_source": True,

                "fixed_state_bits": 256,

                "vedic_diffusion": True,

                "diffusion_rounds": 8,

                "cryptographic_conditioning":
                    "SHA3-512",

                "output_expansion":
                    "SHAKE-256",

                "vedic_byte_mixing":
                    "Bijective Urdhva-Tiryagbhyam",

                "unbiased_extraction":
                    "Rejection Sampling",
            }

        }), 200


    # --------------------------------------------------------
    # VALIDATION ERRORS FROM GENERATOR
    # --------------------------------------------------------

    except ValueError as exc:

        return jsonify({
            "error": str(exc)
        }), 400


    # --------------------------------------------------------
    # UNEXPECTED SERVER ERRORS
    # --------------------------------------------------------

    except Exception as exc:

        # Log the actual exception for debugging.
        #
        # Internal details are deliberately not returned to
        # clients to avoid exposing implementation information.

        print(
            "[VedicPassGen API Error] "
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
    """
    Return basic service status information.

    Useful for checking whether the Flask application is
    running successfully locally or on Vercel.
    """

    return jsonify({

        "status": "ok",

        "service":
            "VedicPassGen API",

        "generator":
            "Vedic Mathematics Password Generator",

        "generator_mode":
            "Vedic-Enhanced",

        "minimum_length":
            MIN_LENGTH,

        "maximum_length":
            MAX_LENGTH,

    }), 200


# ============================================================
# LOCAL DEVELOPMENT
# ============================================================

if __name__ == "__main__":

    app.run(
        host="127.0.0.1",
        port=5000,
        debug=True,
    )