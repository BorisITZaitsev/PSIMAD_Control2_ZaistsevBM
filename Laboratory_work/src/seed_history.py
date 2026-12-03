import random
from datetime import datetime, timedelta
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))
import database

database.init_db()

OPERATORS = [('operator', 'оператор'), ('admin', 'администратор')]
REPORT_TYPES = ['debt_report', 'okved_stats', 'entity_card', 'by_okved']


def seed():
    conn = database.get_connection()
    ev = conn.execute("SELECT COUNT(*) FROM ЖурналСобытий").fetchone()[0]
    se = conn.execute("SELECT COUNT(*) FROM ЖурналСессий").fetchone()[0]
    conn.close()

    random.seed(42)
    now = datetime.now()
    events, sessions = [], []

    for day_offset in range(30, 0, -1):
        day = now - timedelta(days=day_offset)

        for _ in range(random.randint(1, 3)):
            login, role = random.choice(OPERATORS)
            start = day.replace(hour=random.randint(9, 17),
                                minute=random.randint(0, 59),
                                second=random.randint(0, 59))
            minutes = random.randint(5, 90)
            end = start + timedelta(minutes=minutes)
            sessions.append((
                login, role,
                start.strftime('%Y-%m-%d %H:%M:%S'),
                end.strftime('%Y-%m-%d %H:%M:%S'),
                minutes * 60,
            ))

        for _ in range(random.randint(0, 10)):
            login, role = random.choice(OPERATORS)
            ts = day + timedelta(hours=random.randint(9, 18),
                                 minutes=random.randint(0, 59))
            events.append(('entity_added', login, role, '',
                           ts.strftime('%Y-%m-%d %H:%M:%S')))

        for _ in range(random.randint(0, 5)):
            login, role = random.choice(OPERATORS)
            ts = day + timedelta(hours=random.randint(9, 18),
                                 minutes=random.randint(0, 59))
            rtype = random.choice(REPORT_TYPES)
            events.append(('report_generated', login, role, rtype,
                           ts.strftime('%Y-%m-%d %H:%M:%S')))

    conn = database.get_connection()
    conn.executemany(
        "INSERT INTO ЖурналСессий(Логин, Роль, Начало, Конец, Длительность) "
        "VALUES (?,?,?,?,?)", sessions)
    conn.executemany(
        "INSERT INTO ЖурналСобытий(ТипСобытия, Пользователь, Роль, Детали, ДатаВремя) "
        "VALUES (?,?,?,?,?)", events)
    conn.commit()
    conn.close()
    print(f'[seed] добавлено сессий: {len(sessions)}, событий: {len(events)}')


if __name__ == '__main__':
    seed()