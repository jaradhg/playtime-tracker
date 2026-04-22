import os
import ast
from pathlib import Path
from typing import List

log_path = "/mnt/vendor/deep/retro/playlists/logs"
config_file_path = Path(__file__).parent.resolve() / "config.json"

class Log():
    """Data model representing a RetroArch log entry.
    """
    def __init__(self, path: str, data: dict):
        """Initializes attributes from given path and data.

        Args:
            path (str): The file path of a log file.
            data (dict): Dictionary containing the file's data.
        """
        self.path = path

        file_name, ext = os.path.splitext(os.path.basename(path))
        self.file_name = file_name + ext
        
        self.pretty_file_name = self._get_pretty_file_name(self.file_name)
        self.runtime = data["runtime"]
        self.runtime_seconds = self._get_seconds(self.runtime)
        self.last_played = data["last_played"]
        self.console_name = data["console_name"]
        self.image_path = data["image_path"]
        # self.is_beat = False
        # self.runtime_when_beat = ''
        # self.date_beat = ''

    def _get_seconds(self, time: str):
        """
            Assumes given time string is formatted like '%H:%M:%S'.
        """
        
        h, m, s = map(int, time.split(':'))
        return h * 3600 + m * 60 + s
    
    def _get_pretty_file_name(self, file_name: str):
        """Returns only the title from the given file name.
            
            We assume the file name is formatted with the title at the beginning,
            followed by region codes and other flags.
        """
        delimiters = ['(', '[', '#']

        # Find lowest index in file_name of any character in delimiters.
        min_index = -1
        for char in delimiters:
            index = file_name.find(char)
            if index != -1:
                if min_index == -1 or index < min_index:
                    min_index = index
        
        # Return substring of file_name up to first occurrence of any delimiter.
        result = file_name
        if min_index != -1:
            result = result[:min_index]
            
        return result.strip()
    
data: List[Log] = []

def get_all_log_file_paths(directory_path: str):
    # Get paths for all directories in the given folder.
    # If given the logs directory path, these paths correspond to emulators.
    emulator_dir_paths = []
    for entry in os.listdir(directory_path):
        full_path = os.path.join(directory_path, entry)
        if os.path.isdir(full_path):
            emulator_dir_paths.append(full_path)
    
    # Get all log file paths.
    log_file_paths = []
    for path in emulator_dir_paths:
        for entry in os.listdir(path):
            full_path = os.path.join(path, entry)
            log_file_paths.append(full_path)

    return log_file_paths

def get_total_seconds():
    result = 0
    for log in data:
        result += log.runtime_seconds
    return result

def get_time_string(seconds: int):
    h = seconds // 3600
    m = (seconds - h * 3600) // 60
    s = seconds - h * 3600 - m * 60
    return f"{h}:{m}:{s}"

def get_console_and_image_path_for_log(log_file_path: str):
    """Returns a dictionary containing the console name and image path for
        the ROM associated with the given log file path, or None.
    """
    rom_name_from_log = os.path.splitext(os.path.basename(log_file_path))[0]

    with open(config_file_path, "r", encoding="utf-8") as file:
        file_data = file.read()
        file_data_dict = ast.literal_eval(file_data)

        roms_folder_path = file_data_dict["roms_folder_path"]
        rom_folder_to_console_dict = file_data_dict.get("rom_folder_to_console_name_map")

        # Get list of ROM folders associated with given log file.
        core_name = os.path.basename(os.path.dirname(log_file_path)).lower()
        core_to_rom_map = file_data_dict["core_to_rom_folders_map"]
        rom_folder_names_list = core_to_rom_map.get(core_name)
        list_contains_all_rom_folders = False
        if rom_folder_names_list is None:
            print(f"Core: \"{core_name}\" not found in config map. All ROM folders will be searched.")
            rom_folder_names_list = get_folders_in_directory(roms_folder_path)
            list_contains_all_rom_folders = True
        elif len(rom_folder_names_list) == 0:
            print(f"No ROM folders found for core: {core_name}. All ROM folders will be searched.")
            rom_folder_names_list = get_folders_in_directory(roms_folder_path)
            list_contains_all_rom_folders = True

        # rom_folder_names_list now contains all ROM folder names or a subset defined in config.json.

        # Repeat until we've searched all ROM folders: code in loop runs at least once, at most twice.
        while True:
            # Search all folders in rom_folder_names_list to find a ROM name that
            # matches the ROM name in the given log file.
            for folder in rom_folder_names_list:
                rom_folder_path = os.path.join(roms_folder_path, folder)
                if not os.path.exists(rom_folder_path):
                    print(f"ROM folder doesn't exist: \"{rom_folder_path}\"\nSkipping...")
                    continue
                # ROM folder exists. Search it for ROM file.
                for entry in os.listdir(rom_folder_path):
                    rom_name, ext = os.path.splitext(entry)
                    if rom_name == rom_name_from_log:
                        # Found a matching ROM file name, so we'll assume this is
                        # the right ROM folder. Build and return the image path and console name.
                        image_path = os.path.join(rom_folder_path, "Imgs", rom_name + ".png")
                        if not os.path.exists(image_path):
                            print(f"No image found at: {image_path}")
                            image_path = ""
                        #console_name = ext[1:].upper() # Use ROM file extension as console name.
                        # Use folder name to get console name so .zip'd ROMs don't mess us up.
                        console_name = folder if rom_folder_to_console_dict is None else rom_folder_to_console_dict.get(folder, folder)
                        return {"console_name": console_name, "image_path": image_path}
            
            if list_contains_all_rom_folders:
                break

            print(f"Couldn't find ROM file matching {log_file_path}\nSearched in {rom_folder_names_list}.\nRepeating search with all ROM folders...")
            rom_folder_names_list = get_folders_in_directory(roms_folder_path)
            list_contains_all_rom_folders = True
            
    print(f"Couldn't find ROM file matching: \"{rom_name_from_log}\"")
    return None

def get_folders_in_directory(directory_path: str):
    """Returns a list containing every folder name in the given directory, or [].
    """
    if not (os.path.exists(directory_path) and os.path.isdir(directory_path)):
        return []
    folder_names = []
    for entry in os.listdir(directory_path):
        full_path = os.path.join(directory_path, entry)
        if (os.path.isdir(full_path)):
            folder_names.append(entry)
    return folder_names



def load():
    """Reads RetroArch log data from the filesystem and stores it in `data` list.
    """
    global data
    data = []
    # Read data from log files, put it in the data array.
    log_file_paths = get_all_log_file_paths(log_path)
    for path in log_file_paths:
        with open(path, "r", encoding="utf-8") as file:
            file_data = file.read()
            file_data_dict = ast.literal_eval(file_data)

            console_and_image = get_console_and_image_path_for_log(path)
            file_data_dict["console_name"] = console_and_image.get("console_name", "") if console_and_image != None else ""
            file_data_dict["image_path"] = console_and_image.get("image_path", "") if console_and_image != None else ""

            to_add = Log(path, file_data_dict)
            data.append(to_add)

    # Sort data by descending runtime.
    data.sort(key=lambda log: log.runtime_seconds, reverse=True)

    # data now contains sorted log data.