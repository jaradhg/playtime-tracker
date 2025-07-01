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

    # Draw.
    draw_input()

def draw_input():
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
    
    gr.draw_log(f"{keyName} pressed", fill=gr.colorBlue, outline=gr.colorBlueD1)
    gr.draw_paint()