import os
import ast

log_path = "/mnt/vendor/deep/retro/playlists/logs"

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

def get_data():
    """Reads RetroArch log data from the filesystem and returns it as a List[Dict].
    """
    data = []
    # Read data from log files, put it in the data array.
    log_file_paths = get_all_log_file_paths(log_path)
    for path in log_file_paths:
        with open(path, "r", encoding="utf-8") as file:
            file_data = file.read()
            file_data_dict = ast.literal_eval(file_data)

            to_add = {"log_path": path}
            runtime = file_data_dict.get("runtime", "00:00:00")
            to_add["runtime"] = runtime
            h, m, s = map(int, runtime.split(':'))
            to_add["runtime_seconds"] = h * 3600 + m * 60 + s
            to_add["last_played"] = file_data_dict.get("last_played", "0000-00-00 00:00:00")
            data.append(to_add)

    return data