import asyncio
import csv
import sqlite3
import threading
from datetime import datetime


class ThreadSafeFrameLogger:
    def __init__(self, db_path='frame_log.db', batch_size=100):
        self.db_path = db_path
        self.batch_size = batch_size
        self.batch = []
        self.lock = threading.Lock()
        self._setup_db()

    def _setup_db(self):
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS frame_log (
                    frame_number INTEGER,
                    timestamp TEXT
                )
            ''')
            conn.commit()

    def log_frame(self, frame_number):
        timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S.%f')
        with self.lock:
            self.batch.append((frame_number, timestamp))
            if len(self.batch) >= self.batch_size:
                self._write_batch_to_db()

    def _write_batch_to_db(self):
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.executemany('INSERT INTO frame_log (frame_number, \
                               timestamp) VALUES (?, ?)', self.batch)
            conn.commit()
        self.batch.clear()

    def flush(self):
        with self.lock:
            if self.batch:
                self._write_batch_to_db()

    def export_to_csv(self, csv_path):
        with self.lock, sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute('SELECT * FROM frame_log')
            frame_logs = cursor.fetchall()

            with open(csv_path, 'w', newline='') as csv_file:
                writer = csv.writer(csv_file)
                writer.writerow(['frame_number', 'timestamp'])
                writer.writerows(frame_logs)

    def clear_database(self):
        with self.lock, sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute('DELETE FROM frame_log')
            conn.commit()


class AsyncFrameLogger:
    def __init__(self, db_path='frame_log.db', batch_size=100):
        self.db_path = db_path
        self.batch_size = batch_size
        self.batch = []
        self.lock = asyncio.Lock()
        self.loop = asyncio.get_running_loop()

    async def _setup_db(self):
        async with self.lock:
            await self.loop.run_in_executor(None, self._sync_setup_db)

    def _sync_setup_db(self):
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS frame_log (
                    frame_number INTEGER,
                    timestamp TEXT
                )
            ''')
            conn.commit()

    async def log_frame(self, frame_number, timestamp):
        async with self.lock:
            self.batch.append((frame_number,
                               timestamp.strftime('%Y-%m-%d %H:%M:%S.%f')))
            if len(self.batch) >= self.batch_size:
                await self._write_batch_to_db()

    async def _write_batch_to_db(self):
        batch_copy = self.batch.copy()
        self.batch.clear()
        await self.loop.run_in_executor(None, self._sync_write_batch_to_db, batch_copy)

    def _sync_write_batch_to_db(self, batch):
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.executemany('INSERT INTO frame_log (frame_number, \
                               timestamp) VALUES (?, ?)', batch)
            conn.commit()

    async def flush(self):
        async with self.lock:
            if self.batch:
                await self._write_batch_to_db()

    async def clear_database(self):
        async with self.lock:
            await self.loop.run_in_executor(None, self._sync_clear_database)

    def _sync_clear_database(self):
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute('DELETE FROM frame_log')
            conn.commit()

    async def export_to_csv(self, csv_path):
        async with self.lock:
            await self.loop.run_in_executor(None,
                                            self._sync_export_to_csv, csv_path)

    def _sync_export_to_csv(self, csv_path):
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute('SELECT * FROM frame_log')
            frame_logs = cursor.fetchall()

            with open(csv_path, 'w', newline='') as csv_file:
                writer = csv.writer(csv_file)
                writer.writerow(['frame_number', 'timestamp'])
                writer.writerows(frame_logs)
