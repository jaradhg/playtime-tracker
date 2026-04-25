from pathlib import Path
import sqlite3
import ra_log
from data.rom_data import RomData
from data.log_service import LogService
from typing import List

class DAO:
    
    def __init__(self, db_file=Path(__file__).parent.resolve() / "data.db"):
        self.db_file = db_file
        self.log_service = LogService()
        self.all_data = []

        # Create disk db if missing.
        if False:
            if not self.db_file.exists():
                print(f"DAO: Creating database at: {str(self.db_file)}")
                with sqlite3.connect(self.db_file) as disk_conn:
                    disk_conn.execute("""
                        CREATE TABLE IF NOT EXISTS logs(
                            log_path TEXT PRIMARY KEY,
                            runtime_seconds INTEGER,
                            last_played TEXT,
                            rom_path TEXT,
                            image_path TEXT,
                            is_beat INTEGER,
                            runtime_when_beat TEXT,
                            date_beat TEXT
                        )
                    """)

                    # TODO create index on "log_path"

        self._load_data()

        print("DAO: Data loaded.")

    def _load_data(self):
        print("DAO: Loading RetroArch logs")
        ra_log_list = ra_log.get_data() # should return a List[dict], not list of objects
        all_ra_log_data = {d["log_path"]: d for d in ra_log_list} # dict[path -> log dict]

        # TODO get data from db
        if False:
            print("DAO: Loading data from database")
            db_rows = []
            disk_conn = sqlite3.connect(self.db_file)
            with disk_conn:
                cur = disk_conn.cursor()
                cur.execute("SELECT log_path, rom_path, is_beat, runtime_when_beat, date_beat FROM logs")
                db_rows = cur.fetchall()
            disk_conn.close()

            all_db_data = {row["log_path"]: row for row in db_rows}

        # TODO Merge data into RomData objects.
        self.all_data = []
        for path in all_ra_log_data.keys():
            l = all_ra_log_data[path]
            rom_data = RomData(path, l["runtime"], l["last_played"])

            # TODO this when we use the db
            # ra_log_data = all_ra_log_data[path]
            # db_data = all_db_data[path]
            # rom_data = RomData.hydrate(ra_log_data, db_data)
            # Compute expensive derived attributes only for missing attributes.
            if rom_data.rom_path is None:
                rom_data.rom_path = self.log_service.get_rom_path(path)
            self.all_data.append(rom_data)

        self.all_data.sort(key=lambda x: x.runtime_seconds, reverse=True)

    def get_total_seconds(self):
        result = 0
        for d in self.all_data:
            result += d.runtime_seconds
        return result