import sys
import input
import graphic as gr

def start():
    print("Starting Playtime Tracker...")


def update():
    # Handle input.
    input.check()

    if input.key("MENUF"):
        gr.draw_end()
        print("Exiting Playtime Tracker...")
        sys.exit()

    # TODO Draw.
    draw_input()

def draw_input():
    gr.draw_clear()
    gr.draw_paint()