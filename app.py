import time
import io
import textwrap
import os
import logging
from flask import Flask, render_template, jsonify, send_file, request
from PIL import Image, ImageDraw, ImageFont
from flask_limiter import Limiter
from flask_limiter.util import get_remote_address
from flask_talisman import Talisman

from scraper import fetch_mu_results

# Initialize top-level application logger
logging.basicConfig(level=logging.INFO)

def create_app():
    app = Flask(__name__)

    # ==========================================
    # SECURITY FIX 3: INSECURE SESSION DEFAULT MITIGATION
    # ==========================================
    app.config.update(
        SECRET_KEY=os.environ.get('FLASK_SECRET_KEY', os.urandom(24)),
        SESSION_COOKIE_SECURE=True,
        SESSION_COOKIE_HTTPONLY=True,
        SESSION_COOKIE_SAMESITE='Lax',
    )

    Talisman(
        app, 
        content_security_policy=None,
        force_https=False if os.environ.get('FLASK_ENV') == 'development' else True
    )

    limiter = Limiter(
        key_func=get_remote_address,
        app=app,
        default_limits=["200 per day", "60 per minute"],
        storage_uri="memory://"
    )

    CACHE_TIMEOUT = 600
    cache = {
        "data": None,
        "last_updated": 0
    }

    def get_cached_results():
        current_time = time.time()
        if not cache["data"] or (current_time - cache["last_updated"] > CACHE_TIMEOUT):
            app.logger.info("Cache expired or empty. Fetching fresh telemetry from MU...")
            cache["data"] = fetch_mu_results()
            cache["last_updated"] = current_time
        else:
            app.logger.info("Serving data instantly from server-side cache.")
        return cache["data"]

    @app.route('/')
    def index():
        data = get_cached_results()
        return render_template('dashboard.html', data=data)

    @app.route('/api/results')
    def api_results():
        data = get_cached_results()
        return jsonify(data)

    @app.route('/api/og-image/<faculty>/<path:title>')
    @limiter.limit("10 per minute")
    def generate_og_image(faculty, title):
        img = Image.new('RGB', (1200, 630), color=(13, 14, 18))
        draw = ImageDraw.Draw(img)
        
        colors = {
            "technology": (0, 210, 255),
            "science": (0, 245, 212),
            "commerce": (123, 44, 191),
            "arts": (255, 159, 28)
        }
        neon_color = colors.get(faculty.lower(), (255, 255, 255))

        draw.rectangle([20, 20, 1180, 610], outline=neon_color, width=8)

        try:
            font_large = ImageFont.truetype("arial.ttf", 60)
            font_small = ImageFont.truetype("arial.ttf", 40)
        except IOError:
            font_large = ImageFont.load_default()
            font_small = ImageFont.load_default()

        draw.text((60, 80), "MU ResultPulse", fill=neon_color, font=font_small)
        
        wrapped_title = textwrap.fill(title, width=35)
        draw.text((60, 200), wrapped_title, fill=(243, 244, 246), font=font_large)
        draw.text((60, 500), "Results Declared • Tap to Check Now", fill=(156, 163, 175), font=font_small)

        img_io = io.BytesIO()
        img.save(img_io, 'PNG')
        img_io.seek(0)
        
        return send_file(img_io, mimetype='image/png')

    return app

if __name__ == '__main__':
    is_debug = os.environ.get('FLASK_DEBUG', 'False').lower() == 'true'
    app = create_app()
    app.run(debug=is_debug, host='0.0.0.0', port=5000)