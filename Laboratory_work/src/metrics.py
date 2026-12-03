import time

from prometheus_client import Counter, Histogram, REGISTRY, start_http_server
from prometheus_client.core import GaugeMetricFamily

import database

# ─── состояние процесса ───
_current_user = {'login': None, 'role': None}
_session_start = None
_session_db_id = None
_server_started = False

# ─── счётчики (обновляются из приложения) ───
ENTITIES_ADDED_TOTAL = Counter(
    'taxapp_entities_added_total',
    'Всего добавлено юридических лиц',
    ['user', 'role'],
)

REPORTS_GENERATED_TOTAL = Counter(
    'taxapp_reports_generated_total',
    'Всего сгенерировано отчётов',
    ['report_type'],
)

REPORT_GENERATION_DURATION = Histogram(
    'taxapp_report_generation_seconds',
    'Длительность генерации отчёта, секунды',
    ['report_type'],
    buckets=(0.001, 0.005, 0.01, 0.025, 0.05, 0.1, 0.25, 0.5, 1.0),
)


# ─── динамические gauge-метрики (пересчитываются на каждом scrape) ───
class _TaxAppCollector:
    def collect(self):
        yield self._current_session()
        yield self._avg_session()
        yield self._avg_daily_entities()
        yield self._avg_daily_reports()

    def _current_session(self):
        g = GaugeMetricFamily(
            'taxapp_current_session_seconds',
            'Длительность текущей сессии, секунды',
            labels=['role', 'user'],
        )
        if _session_start is not None and _current_user['login']:
            g.add_metric(
                [_current_user['role'] or 'unknown', _current_user['login']],
                time.monotonic() - _session_start,
            )
        else:
            g.add_metric(['none', 'none'], 0.0)
        return g

    def _avg_session(self):
        g = GaugeMetricFamily(
            'taxapp_avg_session_seconds',
            'Средняя длительность сессии по роли, секунды',
            labels=['role'],
        )
        try:
            data = dict(database.get_avg_session_by_role())
        except Exception as e:
            print(f'[metrics] _avg_session: {e}')
            data = {}
        for role in ('оператор', 'администратор'):
            g.add_metric([role], data.get(role, 0.0))
        return g

    def _avg_daily_entities(self):
        g = GaugeMetricFamily(
            'taxapp_avg_daily_entities',
            'Среднесуточное количество добавленных юрлиц (окно 30 дней)',
        )
        try:
            g.add_metric([], database.get_avg_daily_entities(days=30))
        except Exception as e:
            print(f'[metrics] _avg_daily_entities: {e}')
            g.add_metric([], 0.0)
        return g

    def _avg_daily_reports(self):
        g = GaugeMetricFamily(
            'taxapp_avg_daily_reports',
            'Среднесуточное количество сгенерированных отчётов (окно 30 дней)',
        )
        try:
            g.add_metric([], database.get_avg_daily_reports(days=30))
        except Exception as e:
            print(f'[metrics] _avg_daily_reports: {e}')
            g.add_metric([], 0.0)
        return g


REGISTRY.register(_TaxAppCollector())


# ─── публичное API ───
def start_server(port: int = 8000) -> None:
    """Запускает HTTP-сервер :8000/metrics в фоновом потоке. Идемпотентно."""
    global _server_started
    if _server_started:
        return
    try:
        start_http_server(port)
        _server_started = True
        print(f'[metrics] HTTP-сервер запущен: http://localhost:{port}/metrics')
    except OSError as e:
        print(f'[metrics] не удалось запустить сервер: {e}')


def session_started(login: str, role: str) -> None:
    global _session_start, _session_db_id
    _current_user['login'] = login
    _current_user['role'] = role
    _session_start = time.monotonic()
    try:
        _session_db_id = database.log_session_start(login, role)
        print(f'[metrics] сессия открыта: {login} ({role}), id={_session_db_id}')
    except Exception as e:
        print(f'[metrics] не удалось записать сессию: {e}')


def session_ended() -> None:
    global _session_start, _session_db_id
    if _session_start is None or _session_db_id is None:
        return
    duration = int(time.monotonic() - _session_start)
    try:
        database.log_session_end(_session_db_id, duration)
        print(f'[metrics] сессия {_session_db_id} закрыта, {duration} с')
    except Exception as e:
        print(f'[metrics] не удалось закрыть сессию: {e}')
    _session_start = None
    _session_db_id = None


def record_entity_added() -> None:
    user = _current_user['login'] or 'unknown'
    role = _current_user['role'] or 'unknown'
    ENTITIES_ADDED_TOTAL.labels(user=user, role=role).inc()
    try:
        database.log_event('entity_added', user, role, '')
    except Exception as e:
        print(f'[metrics] log_event(entity_added): {e}')


def record_report(report_type: str, duration_sec: float | None = None) -> None:
    REPORTS_GENERATED_TOTAL.labels(report_type=report_type).inc()
    if duration_sec is not None:
        REPORT_GENERATION_DURATION.labels(report_type=report_type).observe(duration_sec)
    user = _current_user['login'] or 'unknown'
    role = _current_user['role'] or 'unknown'
    try:
        database.log_event('report_generated', user, role, report_type)
    except Exception as e:
        print(f'[metrics] log_event(report_generated): {e}')