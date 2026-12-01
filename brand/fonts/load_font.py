import base64, hashlib, io
from pathlib import Path
from PIL import ImageFont

def font(size, bold=True):
    data = base64.b64decode(Path(__file__).with_name("InstrumentSans.ttf.b64").read_text(), validate=False)
    assert hashlib.sha1(b"blob " + str(len(data)).encode() + b"\0" + data).hexdigest() == "3589b81b22d3defc725dfdcdf16b5da7c9adc691"
    f = ImageFont.truetype(io.BytesIO(data), size)
    axes = f.get_variation_axes()
    f.set_variation_by_axes([600 if a["name"] == b"Weight" and bold else 400 if a["name"] == b"Weight" else a["default"] for a in axes])
    return f
