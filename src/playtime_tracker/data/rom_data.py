from dataclasses import dataclass, field
from pathlib import Path

@dataclass
class RomData:
    """Data model storing data about a ROM.
    """
    # Attributes from RetroArch log.
    log_path: str
    runtime: str
    last_played: str

    # Attributes from database.
    rom_path: str = None
    is_beat: bool = False
    date_beat: str = ""
    runtime_when_beat: str = ""

    # Derived attributes.
    runtime_seconds: int = field(init=False)
    display_name: str = field(init=False)

    @property
    def rom_folder_name(self):
        return None if not self.rom_path else Path(self.rom_path).parent.stem
    
    @property
    def img_path(self):
        return None if not self.rom_path else Path(self.rom_path).parent / 'Imgs' / f"{Path(self.rom_path).stem}.png"

    def __post_init__(self):
        # Calculate pure derived attributes.
        self.runtime_seconds = self._get_seconds(self.runtime)
        
        self.display_name = self._get_pretty_file_name(Path(self.log_path).stem)

    @classmethod
    def hydrate(cls, ra_log, db_row):
        return cls(
            log_path = ra_log["log_path"],
            runtime = ra_log["runtime"],
            last_played = ra_log["last_played"],
            rom_path = db_row["rom_path"],
            is_beat = db_row["is_beat"],
            date_beat = db_row["date_beat"],
            runtime_when_beat = db_row["runtime_when_beat"]
        )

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