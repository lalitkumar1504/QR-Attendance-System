
import qrcode
import json
from pathlib import Path


def generate_student_qr(student_id, roll_number):

    data = {
        "student_id": student_id,
        "roll_number": roll_number,
        "type": "student_identification"
    }

    qr = qrcode.QRCode(
        version=1,
        box_size=10,
        border=4
    )

    qr.add_data(json.dumps(data))
    qr.make(fit=True)

    image = qr.make_image(
        fill_color="black",
        back_color="white"
    )

    folder = Path("static/qr_codes")
    folder.mkdir(parents=True, exist_ok=True)

    file_path = folder / f"student_{student_id}.png"

    image.save(file_path)

    return str(file_path)
