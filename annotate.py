from PIL import Image, ImageDraw, ImageFont
import io
import base64

def annotate_screenshot(pil_image, boxes=None, arrows=None):
    draw = ImageDraw.Draw(pil_image)
    try:
        font = ImageFont.truetype("arial.ttf", 20)
    except:
        font = ImageFont.load_default()

    if boxes:
        for box in boxes:
            x1, y1, x2, y2 = box["coords"]
            label = box.get("label", "")
            color = box.get("color", "red")
            outline = color.upper()
            draw.rectangle([x1, y1, x2, y2], outline=outline, width=3)
            if label:
                bbox = draw.textbbox((x1, y1 - 25), label, font=font)
                draw.rectangle(bbox, fill=outline)
                draw.text((x1, y1 - 25), label, fill="white", font=font)

    if arrows:
        for arrow in arrows:
            x1, y1 = arrow["start"]
            x2, y2 = arrow["end"]
            color = arrow.get("color", "cyan")
            draw.line([(x1, y1), (x2, y2)], fill=color.upper(), width=3)

    return pil_image

def image_to_base64(pil_image, format="JPEG", quality=85):
    img = pil_image.copy()
    img.thumbnail((1024, 1024))
    buffered = io.BytesIO()
    img.save(buffered, format=format, quality=quality)
    return base64.b64encode(buffered.getvalue()).decode("utf-8")
