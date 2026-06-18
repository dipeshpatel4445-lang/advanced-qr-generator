from flask import Flask, render_template, request, jsonify
import qrcode
from qrcode.image.styledpil import StyledPilImage
from qrcode.image.styles.moduledrawers import (
    SquareModuleDrawer, GappedSquareModuleDrawer, CircleModuleDrawer, RoundedModuleDrawer
)
# કલર ગ્રેડિયન્ટ માટેનું પરફેક્ટ મોડ્યુલ
from qrcode.image.styles.colormasks import SolidFillColorMask, RadialGradiantColorMask
from PIL import Image
import os
import uuid

app = Flask(__name__)

QR_FOLDER = os.path.join("static", "qr")
UPLOAD_FOLDER = os.path.join("static", "uploads")

for folder in [QR_FOLDER, UPLOAD_FOLDER]:
    if not os.path.exists(folder):
        os.makedirs(folder)

def hex_to_rgb(hex_str):
    hex_str = hex_str.lstrip('#')
    return tuple(int(hex_str[i:i+2], 16) for i in (0, 2, 4))

@app.route("/")
def home():
    return render_template("index.html")

@app.route("/generate", methods=["POST"])
def generate():
    qr_text = request.form.get("text")
    color1_hex = request.form.get("color", "#000000")
    color2_hex = request.form.get("color2", "#000000")
    style_type = request.form.get("style", "square")
    is_gradient = request.form.get("isGradient") == "true"

    if not qr_text or qr_text.strip() == "":
        return jsonify({"success": False, "message": "Please enter some data first!"})

    # બોડી સ્ટાઇલ સેટિંગ્સ
    drawers = {
        "square": SquareModuleDrawer(),
        "gapped": GappedSquareModuleDrawer(),
        "circle": CircleModuleDrawer(),
        "rounded": RoundedModuleDrawer()
    }
    selected_drawer = drawers.get(style_type, SquareModuleDrawer())

    # કલર અને એડવાન્સ ગ્રેડિયન્ટ માસ્ક સેટિંગ
    rgb_color1 = hex_to_rgb(color1_hex)
    rgb_color2 = hex_to_rgb(color2_hex)
    
    if is_gradient:
        color_mask = RadialGradiantColorMask(back_color=(255, 255, 255), center_color=rgb_color1, edge_color=rgb_color2)
    else:
        color_mask = SolidFillColorMask(back_color=(255, 255, 255), front_color=rgb_color1)

    qr = qrcode.QRCode(
        version=1,
        error_correction=qrcode.constants.ERROR_CORRECT_H,
        box_size=10,
        border=4
    )
    qr.add_data(qr_text)
    qr.make(fit=True)

    # આ લાઇનથી એકદમ પ્રીમિયમ કસ્ટમ આઈઝ સાથેની ઈમેજ જનરેટ થશે
    img = qr.make_image(
        image_factory=StyledPilImage,
        module_drawer=selected_drawer,
        color_mask=color_mask
    ).convert('RGB')

    # સેન્ટર લોગો પ્રોસેસિંગ
    if 'logo' in request.files and request.files['logo'].filename != '':
        logo_file = request.files['logo']
        logo_ext = os.path.splitext(logo_file.filename)[1]
        logo_filename = f"temp_{uuid.uuid4()}{logo_ext}"
        logo_path = os.path.join(UPLOAD_FOLDER, logo_filename)
        logo_file.save(logo_path)

        logo = Image.open(logo_path)
        qr_width, qr_height = img.size
        logo_size = qr_width // 5
        logo = logo.resize((logo_size, logo_size), Image.LANCZOS)
        
        pos = ((qr_width - logo_size) // 2, (qr_height - logo_size) // 2)
        img.paste(logo, pos)
        
        try: os.remove(logo_path)
        except: pass

    filename = f"{uuid.uuid4()}.png"
    filepath = os.path.join(QR_FOLDER, filename)
    img.save(filepath)

    return jsonify({"success": True, "image": f"/static/qr/{filename}"})

if __name__ == "__main__":
    app.run(debug=True)