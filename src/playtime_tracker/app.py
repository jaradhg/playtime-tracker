import sys
import input

def start():
    print("Starting Playtime Tracker...")


def update():
    input.check()

    if input.key("B"):
        #gr.draw_end()
        print("User pressed \"B\"")
        print("Exiting Playtime Tracker...")
        sys.exit()

    # TODO Handle input.
