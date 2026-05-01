# Playtime Tracker for Anbernic RG35XX Plus

Shows how much time you've ~~wasted~~ *invested* playing retro games!

![Screenshot](Screenshot.png)

Reads auto-generated RetrArch logs to display playtimes. ROM names (for box art) and core names are read from the logs, too. Playtime Tracker is basically a GUI wrapper displaying your RetroArch logs.

## Features

- Lists playtime for every ROM found in your device's RetroArch logs
- Shows total combined playtime for all ROMs
- Take a screenshot to share with your friends
- Mark when you beat a game

## Installation

1. Download the latest release
    - Navigate to the [Releases](https://github.com/jaradhg/playtime-tracker/releases) page and download the latest version of `playtime_tracker.zip`
2. Modify `playtime_tracker/config.json`
    - Extract the ZIP somewhere on your computer
    - Open the `playtime_tracker/config.json` file with a text editor and make sure the value for `"roms_folder_path"` is the path to your `Roms` folder on your device (it should be `"/mnt/mmc/Roms"` for the SD1 card, and `"/mnt/sdcard/Roms"` for the SD2 card)
3. Move files to your device
    - Copy all extracted files to your device's `APPS` folder (should be `/mnt/mmc/Roms/APPS` for SD1 card, and `/mnt/sdcard/Roms/APPS` for SD2)
4. Launch Playtime Tracker
    - Boot up your device and find the Playtime Tracker app inside the App Center

## Compatibility

<img src="https://cdn3.emoji.gg/emojis/8998-gameboy-color.png" width="20px" alt="device" />:
I've only tested this with the **RG35XX Plus**. It might work on other XX devices, but I really don't know. At the very least, it will probably display incorrectly on different sized screens.

💾:
And I've only tested it with the **stock operating system** that ships from Anbernic. I'm not sure if it will work with the "modded" stock OS, because it uses some hardcoded file paths.

## Notes

- All my personal testing has been done with a Feb 2025 RG35XX Plus device with **no changes at all** except for adding/deleting ROMs and images.
- Playtime Tracker doesn't "track" your playtime itself -- it just puts a pretty UI over the log data that RetroArch automatically generates when you play ROMs. So it can't calculate fancy stuff like your average session time or a session history or whatnot.
- Screenshots are saved in the "Screenshots" folder within the "playtime-tracker" folder on your device.
- Errors/Logs should be logged in `playtime_tracker/log.txt` on your device.

## Known Issues

- As mentioned before, I've only tested with the RG35XX Plus. Results with other devices are *undefined*.
- Currently, the app lists the same ROM played on different emulators as different entries in the list. We should be able to fix that in an update soon.
- Sometimes the app just shows a black screen. Probably there's an unhandled error with a ROM's file name, but I'm not sure yet. Working on fixing it. You can just exit by pressing [Menu].

## Credits

- [Z3R0C1PH3R's YouTube app](https://github.com/Z3R0C1PH3R/Z3apps) for first showing me it's possible to make apps for the RGXX devices.
- [Julioevm's Tiny Scraper](https://github.com/Julioevm/tiny-scraper) for providing a template for how to build GUI apps for these devices.
- [Onion OS's Activity Tracker](https://onionui.github.io/docs/apps/activity-tracker) for UI inspiration.