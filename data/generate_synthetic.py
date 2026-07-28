"""Generate a synthetic mobile-game analytics dataset into data/game.db.

Tables: players, sessions, missions, revenue. Everything is randomly generated —
no real users or business data. Run: python data/generate_synthetic.py
"""
import os
import random
import sqlite3
from datetime import date, datetime, timedelta

random.seed(42)

N_PLAYERS = 2000
START = date(2021, 3, 1)
DB = os.path.join(os.path.dirname(__file__), "game.db")
RAM_CHOICES = [1024, 1536, 2048, 3072, 4096, 6144]
COUNTRIES = ["RU", "US", "DE", "BR", "TR"]


def main() -> None:
    con = sqlite3.connect(DB)
    cur = con.cursor()
    cur.executescript(
        """
        DROP TABLE IF EXISTS players;
        DROP TABLE IF EXISTS sessions;
        DROP TABLE IF EXISTS missions;
        DROP TABLE IF EXISTS revenue;
        CREATE TABLE players(
            player_id INTEGER PRIMARY KEY, install_date TEXT,
            country TEXT, device_ram_mb INTEGER);
        CREATE TABLE sessions(
            player_id INTEGER, session_start TEXT, duration_sec INTEGER);
        CREATE TABLE missions(
            player_id INTEGER, mission_id TEXT, result TEXT,
            duration_sec INTEGER, started_at TEXT);
        CREATE TABLE revenue(
            player_id INTEGER, date TEXT, ad_revenue REAL, iap_revenue REAL);
        """
    )

    players, sessions, missions, revenue = [], [], [], []
    for pid in range(1, N_PLAYERS + 1):
        install = START + timedelta(days=random.randint(0, 60))
        players.append((pid, install.isoformat(), random.choice(COUNTRIES),
                        random.choice(RAM_CHOICES)))

        # retention decays: most players are active only a day or two
        active_days = random.choices([1, 2, 5, 10, 20], weights=[40, 25, 20, 10, 5])[0]
        for d in range(active_days):
            day = install + timedelta(days=d)
            for _ in range(random.randint(1, 4)):
                ts = datetime.combine(day, datetime.min.time()) + timedelta(
                    seconds=random.randint(0, 86399))
                sessions.append((pid, ts.isoformat(sep=" "), random.randint(60, 1800)))
                for _ in range(random.randint(0, 3)):
                    missions.append((
                        pid, f"m{random.randint(1, 10)}",
                        random.choices(["win", "lose"], weights=[60, 40])[0],
                        random.randint(30, 600), day.isoformat()))
            ad = round(random.random() * 0.5, 4)
            iap = (random.choice([0.99, 4.99, 9.99]) if random.random() < 0.1 else 0.0)
            revenue.append((pid, day.isoformat(), ad, iap))

    cur.executemany("INSERT INTO players VALUES (?,?,?,?)", players)
    cur.executemany("INSERT INTO sessions VALUES (?,?,?)", sessions)
    cur.executemany("INSERT INTO missions VALUES (?,?,?,?,?)", missions)
    cur.executemany("INSERT INTO revenue VALUES (?,?,?,?)", revenue)
    con.commit()
    print(f"players={len(players)} sessions={len(sessions)} "
          f"missions={len(missions)} revenue={len(revenue)} -> {DB}")
    con.close()


if __name__ == "__main__":
    main()
