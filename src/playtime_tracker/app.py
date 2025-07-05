import sys
import input
import graphic as gr
import log

cur_page = 0
num_pages = 0
logs = []

def start():
    global logs

    print("Starting Playtime Tracker...")

    # Load playtime data.
    # TODO we're gonna have to map all core names to content directory names to get images and console names.
    logs = log.data
    if False:
        for l in logs:
            for k, v in l.items():
                print(f"{k}: {v}")
            print("")

    # Draw stuff that doesn't update.
    gr.draw_clear()

    # bg
    gr.draw_rectangle([0, 0, gr.screen_width, gr.screen_height], gr.colorBg)
    # top bar
    gr.draw_rectangle([0, 0, gr.screen_width, 60], gr.colorBgL1)
    gr.draw_text((20, 50), "playtime tracker", 24, gr.colorGray, anchor="ls")
    # bottom bar
    gr.draw_rectangle([0, gr.screen_height - 60, gr.screen_width, gr.screen_height], gr.colorBgL1)
    gr.draw_button_circle((20, gr.screen_height - 60 + 15), "M", "Exit")

    gr.draw_paint()

    # TODO render page.


def update():
    # Handle input.
    input.check()

    if input.key("MENUF"):
        gr.draw_end()
        print("Exiting Playtime Tracker...")
        sys.exit()

    # Draw.
    render_input()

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

def render_page(page: int):
    pass