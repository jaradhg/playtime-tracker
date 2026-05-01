import sys
import math
import input
from datetime import datetime
from pathlib import Path
from enum import Enum
import time
import graphic as gr
from dao import DAO

ITEMS_PER_PAGE = 4

class Screen(Enum):
    MAIN = 0
    DETAILS = 1
    SHOWING_BEAT_CONFIRM_DIALOG = 2

dao = DAO()
current_page = 0
num_pages = 0
total_playtime = ""
logs = []
selection_offset = 0
current_screen = Screen.MAIN

def start():
    global dao, logs, num_pages, total_playtime

    print("Starting Playtime Tracker...")

    logs = dao.get_page(0, ITEMS_PER_PAGE)
    num_pages = math.ceil(dao.get_num_items() / ITEMS_PER_PAGE)

    total_playtime = _get_time_string(dao.get_total_seconds())

    # Render main page.
    render()


def update():
    global dao, logs, current_page, num_pages, selection_offset, current_screen

    # Handle input.
    input.check()

    if input.key("MENUF"):
        if current_screen is Screen.MAIN:
            gr.draw_end()
            dao.on_exit()
            print("Exiting Playtime Tracker...")
            sys.exit()
        elif current_screen is Screen.DETAILS:
            current_screen = Screen.MAIN
    elif input.key("X"):
        # Save screenshot.
        time_str = datetime.now().strftime("%Y-%m-%d %H-%M-%S")
        app_directory_path = Path(__file__).parent
        screenshot_path = app_directory_path / "Screenshots" / f"Playtime tracker - {time_str}.png"
        gr.save_screenshot(screenshot_path)
        gr.draw_log("Screenshot saved", gr.colorBlue, gr.colorBlue)
        gr.draw_paint()
        time.sleep(1)
    elif input.key("Y"):
        if current_screen == Screen.DETAILS:
            # Show confirmation dialog
            is_beat = logs[selection_offset].is_beat
            msg = 'Delete "Beat" data?' if is_beat else 'Mark ROM as Beat?'
            confirm_str = "Delete" if is_beat else "Beat"
            gr.draw_dialog(msg, confirm_str)
            gr.draw_paint()
            current_screen = Screen.SHOWING_BEAT_CONFIRM_DIALOG
    elif input.key("A"):
        if current_screen is Screen.MAIN:
            current_screen = Screen.DETAILS
        elif current_screen == Screen.SHOWING_BEAT_CONFIRM_DIALOG:
            # Set selected RomData's "Beat" related attributes.
            l = logs[selection_offset]
            l.is_beat = not l.is_beat
            time_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S") if l.is_beat else None
            runtime = l.runtime_seconds if l.is_beat else None
            l.date_beat = time_str
            l.runtime_seconds_when_beat = runtime
            # Update object via DAO.
            dao.update_rom_beat(l.log_path, l.is_beat, l.runtime_seconds_when_beat, l.date_beat)
            current_screen = Screen.DETAILS
    elif input.key("B"):
        if current_screen is Screen.DETAILS:
            current_screen = Screen.MAIN
        elif current_screen == Screen.SHOWING_BEAT_CONFIRM_DIALOG:
            current_screen = Screen.DETAILS

    if input.key("DX"):
        if current_screen == Screen.MAIN:
            current_page += input.value
            if current_page < 0:
                current_page = num_pages - 1
            elif current_page >= num_pages:
                current_page = 0
            logs = dao.get_page(current_page * ITEMS_PER_PAGE, ITEMS_PER_PAGE)
            # selection_offset might be out of range now, so we check and fix it.
            if selection_offset >= len(logs):
                selection_offset = len(logs) - 1
        elif current_screen == Screen.DETAILS:
            # We retrofit MAIN screen's navigation variables for DETAILS screen,
            # so it requires some not-so-elegant logic.
            selection_offset += input.value
            if selection_offset not in range(len(logs)):
                current_page += input.value
                current_page %= num_pages
                logs = dao.get_page(current_page * ITEMS_PER_PAGE, ITEMS_PER_PAGE)
                selection_offset = len(logs) - 1 if selection_offset < 0 else 0

    if input.key("DY"):
        if current_screen == Screen.MAIN:
            selection_offset += input.value
            selection_offset %= len(logs)

    # Draw.
    # render_input()
    render()

def render_input():
    keyName: str = (
        "A" if input.key("A")
        else "B" if input.key("B")
        else "Y" if input.key("Y")
        else "X" if input.key("X")
        else "L1" if input.key("L1")
        else "R1" if input.key("R1")
        else "L2" if input.key("L2")
        else "R2" if input.key("R2")
        else "DY" if input.key("DY")
        else "DX" if input.key("DX")
        else "START" if input.key("START")
        else "SELECT" if input.key("SELECT")
        else "MENUF" if input.key("MENUF")
        else "V+" if input.key("V+")
        else "V-" if input.key("V-")
        else "NO_INPUT"
    )
    
    gr.draw_log(f"{keyName} pressed", fill=gr.colorBlue, outline=gr.colorBlue)
    gr.draw_paint()

def render():
    if current_screen is Screen.MAIN:
        render_main()
    elif current_screen is Screen.DETAILS:
        render_details()

def render_main():
    """Renders the main app page.
    """
    global current_page, num_pages, logs, total_playtime, selection_offset

    # Draw.
    gr.draw_clear()

    # Bg.
    gr.draw_rectangle([0, 0, gr.screen_width, gr.screen_height], gr.colorBg)
    # Header.
    gr.draw_rectangle([0, 0, gr.screen_width, 60], gr.colorBgL1)
    gr.draw_text((20, 50), "playtime tracker", 24, gr.colorGray, anchor="ls")
    gr.draw_text((gr.screen_width - 20, 50), total_playtime, 24, gr.colorRed, anchor="rs")

    # Main content.
    start_index = current_page * ITEMS_PER_PAGE
    num_width = 50
    if start_index + ITEMS_PER_PAGE >= 10:
        num_width += 20
    if start_index + ITEMS_PER_PAGE >= 100:
        num_width += 20
    for i in range(len(logs)):
        data = logs[i]
        # Draw log data.
        # "Beat" indicator
        if data.is_beat:
            beat_x0 = 10
            beat_x1 = num_width + 5
            beat_y0 = 85 + 90 * i
            beat_y1 = beat_y0 + 45
            gr.draw_rectangle_r([beat_x0, beat_y0, beat_x1, beat_y1], 4, gr.colorGold)
        # number
        num_color = gr.colorBg if data.is_beat else gr.colorGrayD1
        gr.draw_text((num_width, 120 + 90 * i), str(start_index + i + 1), 24, num_color, anchor="rs")
        #gr.draw_text((num_width, 100 + 90 * i), str(start_index + i + 1), 17, gr.colorGrayD1, anchor="rs")
        # ROM image
        rom_image_x = num_width + 10
        rom_image_y = 60 + 10 + 90 * i
        #gr.draw_rectangle([rom_image_x, rom_image_y, rom_image_x + 80, rom_image_y + 80], gr.colorGrayD1)
        image_path = data.img_path
        if image_path:
            gr.draw_thumbnail([rom_image_x, rom_image_y], [80, 80], image_path)
        # ROM name
        gr.draw_text((rom_image_x + 90, rom_image_y + 30), data.display_name, 17, gr.colorGray, anchor="ls")
        #gr.draw_text((rom_image_x + 0, rom_image_y + 30), data.display_name, 17, gr.colorGray, anchor="ls")
        # playtime
        gr.draw_text((rom_image_x + 90, rom_image_y + 70), data.runtime, 17, gr.colorBlue, anchor="ls")
        #gr.draw_text((rom_image_x + 0, rom_image_y + 70), data.runtime, 17, gr.colorBlue, anchor="ls")
        # Console name
        console_name = data.rom_folder_name
        if console_name == 'FC': console_name = 'NES'
        elif console_name == 'SFC': console_name = 'SNES'
        console_name_font = 218
        runtime_width = gr.textsize(data.runtime, 17)[0]
        console_name_width, console_name_height = gr.textsize(console_name, console_name_font)
        console_rect_margin = 4
        console_x0 = rom_image_x + 90 + runtime_width + 10
        console_x1 = console_x0 + console_name_width + console_rect_margin * 2
        console_y0 = rom_image_y + 70 - console_name_height - console_rect_margin * 2
        console_y1 = rom_image_y + 70
        gr.draw_rectangle_r([console_x0, console_y0, console_x1, console_y1], 4, gr.colorPurple)
        gr.draw_text((console_x0 + console_rect_margin, console_y1 - console_rect_margin), console_name, console_name_font, gr.colorBg, anchor="ls")
        
    # Selected ROM indicator
    x0 = 0
    x1 = 5
    y0 = 60 + 90*selection_offset
    y1 = y0 + 90
    gr.draw_rectangle([x0, y0, x1, y1], gr.colorBlue)

    # Footer.
    gr.draw_rectangle([0, gr.screen_height - 60, gr.screen_width, gr.screen_height], gr.colorBgL1)
    gr.draw_button_circle((20, gr.screen_height - 60 + 15), "M", "Exit")
    gr.draw_button_circle((20 + gr.button_circle_size("Exit")[0] + 20, gr.screen_height - 60 + 15), "X", "Screenshot")
    gr.draw_button_circle((20 + gr.button_circle_size("Exit")[0] + 20 + gr.button_circle_size("Screenshot")[0] + 20, gr.screen_height - 60 + 15), "A", "Details")
    gr.draw_text((gr.screen_width - 20, gr.screen_height - 17), f"{current_page + 1}/{num_pages}", 24, gr.colorGray, anchor="rs")

    gr.draw_paint()

def render_details():
    """Renders the 'ROM details' app screen."""
    global logs, selection_offset, current_page

    data = logs[selection_offset]
    rom_number = current_page * ITEMS_PER_PAGE + selection_offset + 1
    badge_rect_margin = 4
    
    gr.draw_clear()

    # Bg.
    gr.draw_rectangle([0, 0, gr.screen_width, gr.screen_height], gr.colorBg)
    # Header.
    gr.draw_rectangle([0, 0, gr.screen_width, 60], gr.colorBgL1)
    gr.draw_text((20, 50), "playtime tracker", 24, gr.colorGray, anchor="ls")
    # ROM badge/number
    if data.is_beat:
        w, h = gr.textsize(str(rom_number), 24)
        rom_name_x = gr.screen_width - 20
        gr.draw_rectangle_r([rom_name_x - w - 20 - badge_rect_margin, 50 - h - badge_rect_margin, rom_name_x + badge_rect_margin, 50 + badge_rect_margin], 4, gr.colorGold)
    gr.draw_text((gr.screen_width - 20, 50), str(rom_number), 24, gr.colorBg if data.is_beat else gr.colorGrayD1, anchor="rs")

    # Main section.
    col_2_x = 150
    # ROM image
    rom_image_x = 10
    rom_image_y = 60 + 10
    rom_image_size = 130
    image_path = data.img_path
    if image_path:
        gr.draw_thumbnail([rom_image_x, rom_image_y], [rom_image_size, rom_image_size], image_path)
    # ROM name
    gr.draw_text((col_2_x, 60 + 30), data.display_name, 17, gr.colorGray, anchor="ls")
    # Location
    gr.draw_text((col_2_x, 60 + 60), str(data.rom_path), 13, gr.colorGray, anchor="ls")
    # Console badge - NOTE: duplicated from render_main() - TODO: make a graphic::draw_badge() function.
    console_name = data.rom_folder_name
    if console_name == 'FC': console_name = 'NES'
    elif console_name == 'SFC': console_name = 'SNES'
    console_name_font = 218
    console_name_width, console_name_height = gr.textsize(console_name, console_name_font)
    console_x0 = col_2_x
    console_x1 = console_x0 + console_name_width + badge_rect_margin * 2
    console_y0 = 60 + 90
    console_y1 = console_y0 + console_name_height + badge_rect_margin * 2
    gr.draw_rectangle_r([console_x0, console_y0, console_x1, console_y1], 4, gr.colorPurple)
    gr.draw_text((console_x0 + badge_rect_margin, console_y1 - badge_rect_margin), console_name, console_name_font, gr.colorBg, anchor="ls")

    # Parameters.
    params_y0 = rom_image_y + rom_image_size + 10
    params_font = 15
    key_color = gr.colorGrayD1
    value_color = gr.colorGray
    line_height = 32
    param_text_y_offset = -4 # bottom margin so param text doesn't touch line separator
    # Parameters - Line indicators
    gr.draw_rectangle([0, params_y0, gr.screen_width, params_y0 + line_height], gr.colorBgL1)
    gr.draw_rectangle([0, params_y0 + line_height*2, gr.screen_width, params_y0 + line_height*3], gr.colorBgL1)
    # Parameters - Text
    gr.draw_text((10, params_y0 + line_height + param_text_y_offset), "Runtime:", params_font, key_color, anchor="ls")
    gr.draw_text((col_2_x, params_y0 + line_height + param_text_y_offset), data.runtime, params_font, value_color, anchor="ls")
    gr.draw_text((10, params_y0 + line_height*2 + param_text_y_offset), "Last Played:", params_font, key_color, anchor="ls")
    gr.draw_text((col_2_x, params_y0 + line_height*2 + param_text_y_offset), data.last_played, params_font, value_color, anchor="ls")
    gr.draw_text((10, params_y0 + line_height*3 + param_text_y_offset), "Status:", params_font, key_color, anchor="ls")
    if data.is_beat:
        # "Beat" badge
        text_width, text_height = gr.textsize("Beat", console_name_font)
        gr.draw_rectangle_r([col_2_x, params_y0 + line_height*3 - text_height - badge_rect_margin + param_text_y_offset, col_2_x + text_width + badge_rect_margin*2, params_y0 + line_height*3 + badge_rect_margin + param_text_y_offset], 4, gr.colorGold)
        gr.draw_text((col_2_x + badge_rect_margin, params_y0 + line_height*3 + param_text_y_offset), "Beat", console_name_font, gr.colorBg, anchor="ls")
        # Date beat
        gr.draw_text((10, params_y0 + line_height*4 + param_text_y_offset), "Date Beat:", params_font, key_color, anchor="ls")
        gr.draw_text((col_2_x, params_y0 + line_height*4 + param_text_y_offset), data.date_beat, params_font, value_color, anchor="ls")
        # Runtime when beat
        gr.draw_rectangle([0, params_y0 + line_height*4, gr.screen_width, params_y0 + line_height*6], gr.colorBgL1)
        gr.draw_text((10, params_y0 + line_height*5 + param_text_y_offset), "Runtime\nwhen Beat:", params_font, key_color, anchor="ls")
        gr.draw_text((col_2_x, params_y0 + line_height*6 + param_text_y_offset - 8), data.runtime_when_beat, params_font, value_color, anchor="ls")
    else:
        gr.draw_text((col_2_x, params_y0 + line_height*3 + param_text_y_offset), "Not beat", params_font, value_color, anchor="ls")

    # Footer.
    gr.draw_rectangle([0, gr.screen_height - 60, gr.screen_width, gr.screen_height], gr.colorBgL1)
    gr.draw_button_circle((20, gr.screen_height - 60 + 15), "B", "Back")
    gr.draw_button_circle((20 + gr.button_circle_size("Back")[0] + 20, gr.screen_height - 60 + 15), "X", "Screenshot")
    beat_text = "Beat" if not data.is_beat else "Unbeat"
    gr.draw_button_circle((20 + gr.button_circle_size("Back")[0] + 20 + gr.button_circle_size("Screenshot")[0] + 20, gr.screen_height - 60 + 15), "Y", beat_text)

    gr.draw_paint()

def _get_time_string(seconds: int):
    h = seconds // 3600
    m = (seconds - h * 3600) // 60
    s = seconds - h * 3600 - m * 60
    return f"{h:02}:{m:02}:{s:02}"