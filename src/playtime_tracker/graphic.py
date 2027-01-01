from fcntl import ioctl
from PIL import Image, ImageDraw, ImageFont
import mmap
import os
from pathlib import Path
from framebuffer import framebuffer_size, write_visible_frame

fb: int
mm: mmap.mmap

screen_width = 640
screen_height = 480
bytes_per_pixel = 4
screen_size = screen_width * screen_height * bytes_per_pixel

fontFile = {}
# TODO normal font isn't mono, and the sizes don't match the fonts in the
# truetype/dejavu folder. Might want to switch to fonts in truetype/dejavu
# folder eventually.
fontFile[30] = ImageFont.truetype("/usr/share/fonts/TTF/DejaVuSansMono.ttf", 30)
fontFile[24] = ImageFont.truetype("/usr/share/fonts/TTF/DejaVuSansMono.ttf", 24)
fontFile[17] = ImageFont.truetype("/usr/share/fonts/TTF/DejaVuSansMono.ttf", 17)
fontFile[15] = ImageFont.truetype("/usr/share/fonts/TTF/DejaVuSansMono.ttf", 15)
fontFile[13] = ImageFont.truetype("/usr/share/fonts/TTF/DejaVuSansMono.ttf", 13)
fontFile[11] = ImageFont.truetype("/usr/share/fonts/TTF/DejaVuSansMono.ttf", 11)
fontFile[218] = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 18)
# colorBlue = "#bb7200"
# colorBlueD1 = "#7f4f00"
# colorGray = "#292929"
# colorGrayL1 = "#383838"
# colorGrayD2 = "#141414"

# PIL expects BGR colors?
# Expected format: '#RRGGBB' or '#RRGGBBAA'.
def RGB_2_BGR(rgb: str):
    if len(rgb) != 7 and len(rgb) != 9:
        return "#00ff00"
    bgr = "#" + rgb[5] + rgb[6] + rgb[3] + rgb[4] + rgb[1] + rgb[2]
    if len(rgb) == 9:
        bgr += rgb[7] + rgb[8]
    return bgr

colorBg = RGB_2_BGR("#0d1117")
colorBgL1 = RGB_2_BGR("#151b23")
colorGray = RGB_2_BGR("#cae1f4")
colorGrayD1 = RGB_2_BGR("#a8a095")
colorBlue = RGB_2_BGR("#6ec0ff")
colorPurple = RGB_2_BGR("#c58fff")
colorRed = RGB_2_BGR("#ff7369")
colorGreen = RGB_2_BGR("#60ac39")
colorGold = RGB_2_BGR("#f2cb00")
colorScrim = RGB_2_BGR("#00000033")

activeImage: Image.Image # The Image object we manipulate and display.
activeDraw: ImageDraw.ImageDraw # The object we use to manipulate activeImage.

def screen_reset():
    ioctl(fb, 0x4611, 0)

def draw_start():
    global fb, mm
    size = framebuffer_size(screen_width, screen_height)
    fb = os.open('/dev/fb0', os.O_RDWR)
    try:
        mm = mmap.mmap(fb, size)
    except Exception:
        os.close(fb)
        raise

def draw_end():
    global fb, mm
    mm.close()
    os.close(fb)

def create_image():
    image = Image.new("RGBA", (screen_width, screen_height), color="black")
    return image

def draw_active(image):
    global activeImage, activeDraw
    activeImage = image
    activeDraw = ImageDraw.Draw(activeImage)

# Write activeImage to the device's display.
def draw_paint():
    global activeImage
    write_visible_frame(mm, activeImage.tobytes(), screen_width, screen_height)

def draw_clear():
    global activeDraw
    activeDraw.rectangle((0, 0, screen_width, screen_height), fill="black")

def draw_text(position, text, font=15, color="white", **kwargs):
    global activeDraw
    activeDraw.text(position, text, font=fontFile[font], fill=color, **kwargs)

def textsize(text: str, font: int):
    """Returns (width, height) of bounding box of given text rendered with given font.
    """
    left, top, right, bottom = activeDraw.textbbox((0, 0), text, font=fontFile[font])
    return (right - left, bottom - top)

def draw_rectangle(position, fill=None, outline=None, width=1):
    global activeDraw
    activeDraw.rectangle(position, fill=fill, outline=outline, width=width)

def draw_rectangle_r(position, radius, fill=None, outline=None):
    global activeDraw
    activeDraw.rounded_rectangle(position, radius, fill=fill, outline=outline)

def draw_circle(position, diameter, fill=None, outline="white"):
    global activeDraw
    activeDraw.ellipse(
        [position[0], position[1], position[0] + diameter, position[1] + diameter],
        fill=fill,
        outline=outline,
    )

def draw_button_circle(pos: tuple[int, int], button: str, text: str) -> None:
    draw_circle(pos, 25, fill=colorGray, outline=colorGray)
    draw_text((pos[0] + 12, pos[1] + 12), button, color=colorBg, anchor="mm")
    draw_text((pos[0] + 30, pos[1] + 12), text, font=13, color=colorGray, anchor="lm")

def button_circle_size(text: str):
    """Returns (width, height) of the bounding box of the entire 'button circle element' with given text."""
    return (30 + textsize(text, 13)[0], 25)

def draw_button_rectangle(pos: tuple[int, int], button: str, text: str) -> None:
    draw_rectangle_r(
        (pos[0], pos[1], pos[0] + 60, pos[1] + 25), 5, fill=colorGray
    )
    draw_text((pos[0] + 30, pos[1] + 12), button, color=colorBg, anchor="mm")
    draw_text((pos[0] + 65, pos[1] + 12), text, font=13, color=colorGray, anchor="lm")

def draw_thumbnail(pos: tuple[int, int], max_size: tuple[float, float], image_path):
    global activeImage

    try:
        with Image.open(image_path) as img:
            # TODO this causes UI to hang a bit.
            
            img.thumbnail(max_size, Image.LANCZOS)
            # Center thumbnail.
            if img.size[0] < max_size[0]:
                pos[0] += (max_size[0] - img.size[0]) // 2
            if img.size[1] < max_size[1]:
                pos[1] += (max_size[1] - img.size[1]) // 2

            # Convert image to BGRA.
            if img.mode != "RBGA":
                img = img.convert("RGBA")
            bgra_pixels = []
            for r,g,b,a in list(img.getdata()):
                bgra_pixels.append((b,g,r,a)) # Swap R and B channels.
            bgra_img = Image.new("RGBA", img.size)
            bgra_img.putdata(bgra_pixels)

            alpha = bgra_img.getchannel("A")
            activeImage.paste(bgra_img, pos, alpha)
    except FileNotFoundError:
        pass
    except:
        pass

def draw_log(text, fill="Black", outline="black", width=500):
    height = 80
    # Center the rectangle horizontally.
    x = (screen_width - width) / 2
    # Center the rectangle vertically.
    y = (screen_height - height) / 2
    draw_rectangle_r([x, y, x + width, y + height], 5, fill=fill, outline=outline)

    # Center the text within the rectangle
    text_x = x + width / 2
    text_y = y + height / 2
    draw_text((text_x, text_y), text, color=colorBg, anchor="mm") # Use middle-middle anchor.

def save_screenshot(path_str: str):
    global activeImage
    try:
        path = Path(path_str)
        path.parent.mkdir(parents=True, exist_ok=True) # Create parent directories if they don't exist.

        # We have to swap R and B channels for some reason.
        r,g,b,a = activeImage.split()
        output = Image.merge("RGBA", (b, g, r, a))

        output.save(path)
    except Exception as e:
        print(f"Error saving screenshot to file: \"{path}\"\n{e}")

def draw_dialog(msg: str, confirm_str="Ok", fill=colorBgL1, outline=colorGray, radius=4):
    """Draws a confirmation dialog over the screen."""
    draw_rectangle([0, 0, screen_width, screen_height], colorScrim)
    
    button_y_offset = 25 + 10
    msg_w, msg_h = textsize(msg, 15)
    w = max(msg_w + 40, 300)
    h = max(msg_h + button_y_offset + 40, 150)
    # Dialog is centered in screen bounds.
    pos = [screen_width/2 - w/2, screen_height/2 - h/2, screen_width/2 + w/2, screen_height/2 + h/2]
    draw_rectangle_r(pos, radius, fill, outline)

    # Dialog message is centered in message area (above buttons).
    draw_text((screen_width/2, (screen_height - button_y_offset)/2), msg, 15, anchor="mm")

    button_x = pos[0] + 10
    button_y = pos[3] - button_y_offset
    draw_button_circle((button_x, button_y), "B", "Cancel")
    draw_button_circle((button_x + 120, button_y), "A", confirm_str)


# Initialize

draw_start()
screen_reset()

imgMain = create_image()
draw_active(imgMain)