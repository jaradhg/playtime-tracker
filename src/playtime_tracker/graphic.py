from fcntl import ioctl
from PIL import Image, ImageDraw, ImageFont
import mmap
import os

fb: int
mm: mmap.mmap

screen_width = 640
screen_height = 480
bytes_per_pixel = 4
screen_size = screen_width * screen_height * bytes_per_pixel

# fontFile = {}
# fontFile[17] = ImageFont.truetype("/usr/share/fonts/TTF/DejaVuSansMono.ttf", 17)
# fontFile[15] = ImageFont.truetype("/usr/share/fonts/TTF/DejaVuSansMono.ttf", 15)
# fontFile[13] = ImageFont.truetype("/usr/share/fonts/TTF/DejaVuSansMono.ttf", 13)
# fontFile[11] = ImageFont.truetype("/usr/share/fonts/TTF/DejaVuSansMono.ttf", 11)

activeImage: Image.Image # The Image object we manipulate and display.
activeDraw: ImageDraw.ImageDraw # The object we use to manipulate activeImage.

def screen_reset():
    ioctl(fb, 0x4611, 0)

def draw_start():
    global fb, mm
    fb = os.open('dev/fb0', os.O_RDWR)
    mm = mmap.mmap(fb, screen_size)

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
    mm.seek(0)
    mm.write(activeImage.tobytes())

# TODO description.
def draw_clear():
    global activeDraw
    activeDraw.rectangle((0, 0, screen_width, screen_height), fill="black")


# Initialize

draw_start()
screen_reset()

imgMain = create_image()
draw_active(imgMain)