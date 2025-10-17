import os
from typing import List, Tuple
from PIL import Image
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4, LETTER
from reportlab.lib.utils import ImageReader

INPUT_DIR = "input_images"
OUTPUT_PDF = "output_new.pdf"
PAGE_SIZE = A4  # width, height in points (1 pt = 1/72 inch) 

def preprocess_image(path):
    im = Image.open(path).convert("RGBA")
    alpha = im.split()[-1]
    bbox = alpha.getbbox()
    if bbox:
        im = im.crop(bbox)
    # remove transparency by compositing to white
    bg = Image.new("RGBA", im.size, (255, 255, 255, 255))
    im = Image.alpha_composite(bg, im).convert("RGB")
    return im



def generate_pdf(input_dir, output_pdf_path, page_size):
    c = canvas.Canvas(output_pdf_path, pagesize=page_size)
    files = [f for f in sorted(os.listdir(input_dir)) if os.path.splitext(f.lower())[1] in {".png",".jpg",".jpeg"}]
    page_w, page_h = page_size
    margin = 36
    gap_x, gap_y = 6, 8
    usable_w = page_w - margin*2
    x = margin
    y_top = page_h - margin
    shelf_h = 0

    for name in files:
        im = preprocess_image(os.path.join(input_dir, name))
        w, h = im.size  # treat px ≈ pt
        if w > usable_w:
            s = usable_w / w
            w, h = w*s, h*s
        if shelf_h == 0:
            shelf_h = h
        if x + w > page_w - margin:
            y_top -= (shelf_h + gap_y)
            x = margin
            shelf_h = h
        if y_top - h < margin:
            c.showPage()
            x = margin
            y_top = page_h - margin
            shelf_h = h
        c.drawInlineImage(im, x, y_top - h, w, h)
        x += w + gap_x

    c.showPage()
    c.save()


def compress_images(input_image_path, output_image_path, compression_level=5):
    im = Image.open(input_image_path)
    level = max(0, min(9, int(compression_level)))
    ext = os.path.splitext(output_image_path.lower())[1]
    if ext == ".png":
        im.save(output_image_path, format="PNG", optimize=True, compress_level=level)
    else:
        quality = max(30, 95 - level*7)
        im.convert("RGB").save(output_image_path, format="JPEG", quality=quality, optimize=True)
    return output_image_path



if __name__ == "__main__":
    generate_pdf(INPUT_DIR, OUTPUT_PDF, PAGE_SIZE)