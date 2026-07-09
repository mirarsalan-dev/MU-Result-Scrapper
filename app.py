import time
import io
import textwrap
from flask import Flask, render_template, jsonify, send_file, request
from PIL import Image, ImageDraw, ImageFont

# Import our custom scraper module
from scraper import fetch_mu_results

def create_app():
    app = Flask(__name__)

    # ==========================================
    # 1. CACHING ENGINE
    # ==========================================
    CACHE_TIMEOUT = 600  # 10 minutes cache duration
    cache = {
        "data": None,
        "last_updated": 0
    }

    def get_cached_results():
        current_time = time.time()
        # If cache is empty or expired, trigger a fresh scrape
        if not cache["data"] or (current_time - cache["last_updated"] > CACHE_TIMEOUT):
            print("Cache expired or empty. Fetching fresh telemetry from MU...")
            cache["data"] = fetch_mu_results()
            cache["last_updated"] = current_time
        else:
            print("Serving data instantly from server-side cache.")
        return cache["data"]

    # ==========================================
    # 2. CORE WEB ROUTES
    # ==========================================
    @app.route('/')
    def index():
        data = get_cached_results()
        return render_template('dashboard.html', data=data)

    @app.route('/api/results')
    def api_results():
        data = get_cached_results()
        return jsonify(data)

    # ==========================================
    # 3. WHATSAPP / DISCORD IMAGE GENERATOR
    # ==========================================
    @app.route('/api/og-image/<faculty>/<path:title>')
    def generate_og_image(faculty, title):
        # Create a deep canvas matching our UI
        img = Image.new('RGB', (1200, 630), color=(13, 14, 18))
        draw = ImageDraw.Draw(img)
        
        # Faculty Color Mapping
        colors = {
            "technology": (0, 210, 255),  # Tech Blue
            "science": (0, 245, 212),     # Sci Mint
            "commerce": (123, 44, 191),   # Comm Purple
            "arts": (255, 159, 28)        # Arts Amber
        }
        neon_color = colors.get(faculty.lower(), (255, 255, 255))

        # Draw Neon Border
        draw.rectangle([20, 20, 1180, 610], outline=neon_color, width=8)

        # Try to load a font, fallback to default if standard font isn't found
        try:
            # On Windows, 'arial.ttf' usually works. On Linux/Mac, you might need a different path
            font_large = ImageFont.truetype("arial.ttf", 60)
            font_small = ImageFont.truetype("arial.ttf", 40)
        except IOError:
            font_large = ImageFont.load_default()
            font_small = ImageFont.load_default()

        # Write the Banner Text
        draw.text((60, 80), "MU ResultPulse", fill=neon_color, font=font_small)
        
        # Wrap long exam titles so they fit gracefully on the image
        wrapped_title = textwrap.fill(title, width=35)
        draw.text((60, 200), wrapped_title, fill=(243, 244, 246), font=font_large)

        # Footer Text
        draw.text((60, 500), "Results Declared • Tap to Check Now", fill=(156, 163, 175), font=font_small)

        # Serve the image instantly from memory (no disk saving required)
        img_io = io.BytesIO()
        img.save(img_io, 'PNG')
        img_io.seek(0)
        
        return send_file(img_io, mimetype='image/png')

    return app

if __name__ == '__main__':
    app = create_app()
    app.run(debug=True, host='0.0.0.0', port=5000)