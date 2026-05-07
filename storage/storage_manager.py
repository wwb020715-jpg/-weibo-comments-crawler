#!/usr/bin/env python
# -*- coding: utf-8 -*-
import json
import csv
import sqlite3
from pathlib import Path
from config import OUTPUT_DIR

class StorageManager:
    def __init__(self):
        Path(OUTPUT_DIR).mkdir(parents=True, exist_ok=True)

    def save_to_json(self, data, filename: str):
        path = f'{OUTPUT_DIR}/{filename}'
        with open(path, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
        return path

    def save_to_csv(self, data, filename: str):
        if not data:
            return None
        path = f'{OUTPUT_DIR}/{filename}'
        keys = list(data[0].keys())
        with open(path, 'w', encoding='utf-8', newline='') as f:
            writer = csv.DictWriter(f, fieldnames=keys)
            writer.writeheader()
            writer.writerows(data)
        return path

    def save_to_sqlite(self, data, db_name: str = 'weibo_crawler.db'):
        if not data:
            return None
        db_path = f'{OUTPUT_DIR}/{db_name}'
        conn = sqlite3.connect(db_path)
        cur = conn.cursor()
        keys = list(data[0].keys())
        cols = ','.join([f"'{k}' TEXT" for k in keys])
        cur.execute(f"CREATE TABLE IF NOT EXISTS weibos ({cols})")
        for row in data:
            vals = [str(row.get(k,'')) for k in keys]
            placeholders = ','.join(['?']*len(vals))
            cur.execute(f"INSERT INTO weibos VALUES ({placeholders})", vals)
        conn.commit(); conn.close()
        return db_path
