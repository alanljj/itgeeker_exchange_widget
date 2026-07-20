import sys
import os
from PIL import Image, ImageDraw, ImageFont
from pathlib import Path


def generate_icon():
    output_dir = Path(__file__).parent / "resources"
    output_dir.mkdir(exist_ok=True)

    sizes = [(16, 16), (32, 32), (48, 48), (64, 64), (128, 128), (256, 256)]
    images = []

    for size in sizes:
        img = Image.new("RGBA", size, (0, 0, 0, 0))
        draw = ImageDraw.Draw(img)

        font_size = int(size[0] * 0.6)
        try:
            font = ImageFont.truetype("seguiemj.ttf", font_size)
        except:
            try:
                font = ImageFont.truetype("arial.ttf", font_size)
            except:
                font = ImageFont.load_default()

        text = "💱"
        bbox = draw.textbbox((0, 0), text, font=font)
        text_width = bbox[2] - bbox[0]
        text_height = bbox[3] - bbox[1]

        x = (size[0] - text_width) // 2
        y = (size[1] - text_height) // 2

        draw.text((x, y), text, font=font, fill=(255, 255, 255, 255))

        images.append(img)

    icon_path = output_dir / "icon.png"
    images[0].save(icon_path, format="PNG")
    print(f"Icon saved to {icon_path}")

    ico_path = output_dir / "icon.ico"
    images[-1].save(ico_path, format="ICO")
    print(f"Ico saved to {ico_path}")


if __name__ == "__main__":
    generate_icon()
