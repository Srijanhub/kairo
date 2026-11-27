import os
from PIL import Image, ImageDraw

def generate_icons(output_dir: str):
    os.makedirs(output_dir, exist_ok=True)
    sizes = [16, 32, 48, 128]
    
    # Colors: Dark petrol teal (#071a1b), Silver (#cbd5e1), Amber Gold (#f59e0b)
    bg_color = (7, 26, 27)
    envelope_color = (203, 213, 225)
    accent_color = (245, 158, 11)

    for size in sizes:
        img = Image.new("RGBA", (size, size), (0, 0, 0, 0))
        draw = ImageDraw.Draw(img)

        # Rounded background rectangle
        radius = size // 5
        draw.rounded_rectangle([0, 0, size - 1, size - 1], radius=radius, fill=bg_color)

        # Silver envelope body
        pad_x = size // 5
        pad_y = size // 4
        env_box = [pad_x, pad_y, size - pad_x, size - pad_y]
        draw.rectangle(env_box, outline=envelope_color, width=max(1, size // 16))

        # Flap lines
        top_left = (pad_x, pad_y)
        top_right = (size - pad_x, pad_y)
        mid_point = (size // 2, size // 2)
        draw.line([top_left, mid_point, top_right], fill=envelope_color, width=max(1, size // 16))

        # Amber gold notification jewel dot at top right
        dot_r = max(2, size // 6)
        dot_box = [size - pad_x - dot_r, pad_y - (dot_r // 2), size - pad_x + (dot_r // 2), pad_y + dot_r]
        draw.ellipse(dot_box, fill=accent_color)

        path = os.path.join(output_dir, f"icon{size}.png")
        img.save(path, "PNG")
        print(f"Generated {path} ({size}x{size})")

if __name__ == "__main__":
    generate_icons("extension/public/icons")
