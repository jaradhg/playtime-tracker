from pathlib import Path
import ast

class LogService:
    config_file_path = Path(__file__).parent.parent / "config.json"

    def __init__(self):
        self.core_to_rom_folders_map = {}
        with open(LogService.config_file_path, "r", encoding="utf-8") as file:
            file_data = file.read()
            file_data_dict = ast.literal_eval(file_data)

            self.roms_folder_path = file_data_dict["roms_folder_path"]
            self.core_to_rom_folders_map = file_data_dict.get("core_to_rom_folders_map")
        
    def get_rom_path(self, log_file_path: str) -> str:
        """Searches the device's 'Roms' folder and returns the path of the first
           ROM file whose `stem` matches that of the given path.
        """
        rom_name_from_log = Path(log_file_path).stem

        # Get list of ROM folders associated with given log file.
        core_name = Path(log_file_path).parent.stem.lower()
        rom_folder_names_list = self.core_to_rom_folders_map.get(core_name)
        list_contains_all_rom_folders = False
        # If no list mapped, add all ROM folders to list.
        if rom_folder_names_list is None:
            print(f"Core: \"{core_name}\" not found in config map. All ROM folders will be searched.")
            rom_folder_names_list = self._get_folders_in_directory(self.roms_folder_path)
            list_contains_all_rom_folders = True
        elif len(rom_folder_names_list) == 0:
            print(f"No ROM folders found for core: {core_name}. All ROM folders will be searched.")
            rom_folder_names_list = self._get_folders_in_directory(self.roms_folder_path)
            list_contains_all_rom_folders = True

        # rom_folder_names_list now contains all ROM folder names or a subset defined in config.json.

        # Search all folders in rom_folder_names_list for a ROM file with same stem as the log file.
        # If no match found, repeat search for all subfolders in device's 'Roms' folder.
        while True:
            for folder in rom_folder_names_list:
                rom_folder_path = Path(self.roms_folder_path) / folder
                if not rom_folder_path.exists():
                    print(f"ROM folder doesn't exist: \"{str(rom_folder_path)}\"\nSkipping...")
                    continue
                # ROM folder exists. Search it for ROM file.
                for entry in list(Path(rom_folder_path).iterdir()):
                    if entry.stem == rom_name_from_log:
                        return str(entry)
            
            if list_contains_all_rom_folders:
                break

            print(f"Couldn't find ROM file matching {log_file_path}\nSearched in {rom_folder_names_list}.\nRepeating search with all ROM folders...")
            rom_folder_names_list = self._get_folders_in_directory(self.roms_folder_path)
            list_contains_all_rom_folders = True
                
        print(f"Couldn't find ROM file matching: \"{rom_name_from_log}\"")
        return None
    
    def _get_folders_in_directory(self, directory_path: str):
        """Returns a list containing every folder name in the given directory, or [].
        """
        if not (Path(directory_path).exists() and Path(directory_path).is_dir()):
            return []
        folder_names = []
        for entry in list(Path(directory_path).iterdir()):
            if (entry.is_dir()):
                folder_names.append(entry.stem)
        return folder_names
