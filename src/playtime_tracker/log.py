import os
import ast

log_path = "/mnt/vendor/deep/retro/playlists/logs"

data = []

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

def get_seconds(time: str):
    '''
        Assumes given time string is formatted like '%H:%M:%S'.
    '''
    h, m, s = map(int, time.split(':'))
    return h * 3600 + m * 60 + s

def get_total_seconds():
    result = 0
    for log in data:
        result += log["runtime_seconds"]
    return result

def get_time_string(seconds: int):
    h = seconds // 3600
    m = (seconds - h * 3600) // 60
    s = seconds - h * 3600 - m * 60
    return f"{h}:{m}:{s}"

def get_pretty_file_name(file_name: str):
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



# Read data from log files, put it in the data array.
log_file_paths = get_all_log_file_paths(log_path)
for path in log_file_paths:
    with open(path, "r", encoding="utf-8") as file:
        file_data = file.read()
        file_data_dict = ast.literal_eval(file_data)

        # Parse file data.
        file_name, ext = os.path.splitext(os.path.basename(path))
        pretty_file_name = get_pretty_file_name(file_name)
        runtime = file_data_dict["runtime"]
        runtime_seconds = get_seconds(runtime)
        last_played = file_data_dict["last_played"]

        dict_to_add = {
            "path": path,
            "file_name": file_name + ext,
            "pretty_file_name": pretty_file_name,
            "runtime": runtime,
            "runtime_seconds": runtime_seconds,
            "last_played": last_played
        }
        data.append(dict_to_add)

# Sort data by runtime.
data.sort(key=lambda x: x["runtime_seconds"], reverse=True)

# data now contains sorted log data.