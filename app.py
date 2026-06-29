#act as bridge between webUI and python core

import os
import sys   #system module
import tempfile
import uuid

# Ensure the stego package is always importable - importing works correctly
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))   
#__file__ - returns current script path(relative path)
#abspath() - returns absolute path 
#dirname() - returns directories form abs path
#sys.path - list of folders 


from flask import Flask, request, jsonify, send_file, render_template

from python.encoder import encode_image, EncoderError
from python.decoder import decode_image, DecoderError

#Flask object 
app = Flask(__name__, template_folder="templates", static_folder="templates", static_url_path="")

# Temporary directory for uploads and outputs
UPLOAD_DIR = os.path.join(tempfile.gettempdir(), "stego_toolkit_uploads")
os.makedirs(UPLOAD_DIR, exist_ok=True)


@app.route("/")
def index():
    #main page
    return render_template("index.html")


@app.route("/encode", methods=["POST"])
def encode():

    if "image" not in request.files:
        return jsonify({"error": "No image file uploaded."}), 400

    file = request.files["image"]
    if file.filename == "":
        return jsonify({"error": "No file selected."}), 400

    message = request.form.get("message", "").strip()
    if not message:
        return jsonify({"error": "Message cannot be empty."}), 400

    #Save uploaded file to a temp
    uid = uuid.uuid4().hex[:8]
    input_path = os.path.join(UPLOAD_DIR, f"{uid}_cover.png")
    output_path = os.path.join(UPLOAD_DIR, f"{uid}_stego.png")

    try:
        file.save(input_path)

        #Run encoder
        stats = encode_image(input_path, output_path, message)

        #Return the stego image as a download
        response = send_file(
            output_path,
            mimetype="image/png",
            as_attachment=True,
            download_name="stego_image.png",
        )

        # Attach stats as custom headers so the frontend can display them
        response.headers["X-Capacity-Bits"] = str(stats["capacity_bits"])
        response.headers["X-Bits-Used"] = str(stats["bits_used"])
        response.headers["X-Percent-Used"] = str(stats["percent_used"])

        return response

    except EncoderError as e:
        return jsonify({"error": str(e)}), 400
    except FileNotFoundError as e:
        return jsonify({"error": str(e)}), 404
    except Exception as e:
        return jsonify({"error": f"Unexpected error: {e}"}), 500
    finally:
        #To Clean up input file
        if os.path.exists(input_path):
            try:
                os.remove(input_path)
            except OSError:
                pass


@app.route("/decode", methods=["POST"])
def decode():
  
    if "image" not in request.files:
        return jsonify({"error": "No image file uploaded."}), 400

    file = request.files["image"]
    if file.filename == "":
        return jsonify({"error": "No file selected."}), 400

    uid = uuid.uuid4().hex[:8]
    stego_path = os.path.join(UPLOAD_DIR, f"{uid}_stego_in.png")

    try:
        file.save(stego_path)

        #Run decoder
        message = decode_image(stego_path)

        return jsonify({"message": message})

    except DecoderError as e:
        return jsonify({"error": str(e)}), 400
    except FileNotFoundError as e:
        return jsonify({"error": str(e)}), 404
    except Exception as e:
        return jsonify({"error": f"Unexpected error: {e}"}), 500
    finally:
        if os.path.exists(stego_path):
            try:
                os.remove(stego_path)
            except OSError:
                pass


if __name__ == "__main__":
    app.run(debug=True, host="127.0.0.1", port=5000)
