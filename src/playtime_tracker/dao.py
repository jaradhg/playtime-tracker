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

        # Create and initialize disk db if needed.
        with sqlite3.connect(self.db_file) as conn:
            conn.execute("""
                CREATE TABLE IF NOT EXISTS rom_data(
                    log_path TEXT PRIMARY KEY,
                    runtime_seconds INTEGER,
                    last_played TEXT,
                    rom_path TEXT,
                    is_beat INTEGER,
                    runtime_seconds_when_beat INTEGER,
                    date_beat TEXT
                )
            """)

        self._load_data()

        print("DAO: Data loaded.")

    def _load_data(self):
        print("DAO: Loading RetroArch logs")
        ra_log_list = ra_log.get_data()

        print("DAO: Loading data from database")
        # Load data from db.
        # Backup disk db to memory db for minimal SD card wear.
        disk_conn = sqlite3.connect(self.db_file)
        self.mem_conn = sqlite3.connect(':memory:')
        self.mem_conn.row_factory = sqlite3.Row # access returned values by name
        disk_conn.backup(self.mem_conn)
        disk_conn.close()

        print("DAO: Merging RetroArch log data into database")
        # Merge fresh ra_log data into db data.
        with self.mem_conn:
            cur = self.mem_conn.cursor()

            # Delete db records for logs that don't exist in log data.
            cur.execute("CREATE TEMP TABLE keep_paths (log_path TEXT PRIMARY KEY)")

            log_paths_to_keep = [(l["log_path"],) for l in ra_log_list]
            cur.executemany("INSERT INTO keep_paths VALUES (?)", log_paths_to_keep)

            cur.execute("""
                DELETE FROM rom_data
                WHERE log_path NOT IN (SELECT log_path FROM keep_paths)
            """)

            # Update db records with ra_log data via 'Upsert'.
            cur.executemany("""
                INSERT INTO rom_data (log_path, runtime_seconds, last_played)
                VALUES (:log_path, :runtime_seconds, :last_played)
                ON CONFLICT(log_path) DO UPDATE SET
                    runtime_seconds = excluded.runtime_seconds,
                    last_played = excluded.last_played
            """, ra_log_list)

            # Cleanup.
            cur.execute("DROP TABLE keep_paths")
            
            print("DAO: Calculating missing rom_paths")
            # Calculate "rom_path" for records without one.
            cur.execute("SELECT log_path FROM rom_data WHERE rom_path IS NULL")
            results = cur.fetchall()
            params = [(self.log_service.get_rom_path(res[0]), res[0]) for res in results]
            cur.executemany("UPDATE rom_data SET rom_path = ? WHERE log_path = ?", params)

    def get_total_seconds(self):
        with self.mem_conn:
            cur = self.mem_conn.cursor()
            cur.execute("SELECT SUM(runtime_seconds) FROM rom_data")
            return cur.fetchone()[0]
        
    def get_num_items(self):
        with self.mem_conn:
            cur = self.mem_conn.cursor()
            cur.execute("SELECT COUNT(*) FROM rom_data")
            return cur.fetchone()[0]
    
    def get_page(self, start: int, page_size: int):
        """Returns page_size items from the memory database starting at start index."""
        with self.mem_conn:
            cur = self.mem_conn.cursor()
            cur.execute("""
                SELECT * FROM rom_data
                ORDER BY runtime_seconds DESC
                LIMIT ? OFFSET ?
            """, (page_size, start))
            rows = cur.fetchall()

            # Return List of RomData objects.
            return [RomData(r["log_path"], r["runtime_seconds"], r["last_played"], r["rom_path"], r["is_beat"], r["runtime_seconds_when_beat"], r["date_beat"]) for r in rows]
        
    def update_rom_beat(self, log_path: str, is_beat: bool, runtime_seconds_when_beat: int, date_beat: str):
        with self.mem_conn:
            cur = self.mem_conn.cursor()
            cur.execute(
                "UPDATE rom_data SET is_beat = ?, runtime_seconds_when_beat = ?, date_beat = ? WHERE log_path = ?",
                (is_beat, runtime_seconds_when_beat, date_beat, log_path))
    
    def on_exit(self):
        print("DAO: Saving to disk database")
        # Backup memory db to disk.
        disk_conn = sqlite3.connect(self.db_file)
        self.mem_conn.backup(disk_conn)
        self.mem_conn.close()
        disk_conn.close()