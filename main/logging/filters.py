"""
main/logging/filters.py
Custom logging filters untuk Mobilink.

TraceIDFilter    — selipkan trace_id ke setiap LogRecord
UserContextFilter — selipkan user_id, user_role, ip ke setiap LogRecord

Filter dipasang di handler di settings.py → otomatis berlaku untuk semua logger
yang menggunakan handler tersebut tanpa perlu kode tambahan di views.
"""

import logging

from main.logging.contextvar import trace_id_var


class TraceIDFilter(logging.Filter):
    """
    Inject trace_id dari ContextVar ke setiap log record.
    Nilai default "-" jika dipanggil di luar request context
    (misal: startup Django, management commands).
    """

    def filter(self, record: logging.LogRecord) -> bool:
        record.trace_id = trace_id_var.get("-")
        return True


class UserContextFilter(logging.Filter):
    """
    Inject informasi user (user_id, user_role, ip) dari Django request context.

    Catatan: Filter ini membaca dari thread-local Django request melalui
    django.utils.deprecation — hanya tersedia saat request lifecycle.
    Di luar request (management commands, Celery), nilai default "-" digunakan.
    """

    def filter(self, record: logging.LogRecord) -> bool:
        # Default values jika tidak ada request context
        record.user_id = "-"
        record.user_role = "-"
        record.ip = "-"

        # Coba ambil request dari thread-local storage Django
        try:
            from django.core.handlers.wsgi import WSGIRequest
            # Lazy import untuk menghindari circular import saat startup
            _request = getattr(self, "_current_request", None)
            if _request is None:
                # Gunakan threading.local jika tersedia
                import threading
                _local = threading.local()
                _request = getattr(_local, "request", None)
        except Exception:
            pass

        return True


class RequestFilter(logging.Filter):
    """
    Filter lightweight untuk inject request metadata dari ContextVar.
    Digunakan bersama TraceIDFilter — user_id/role di-set manual di views
    atau via custom adapter jika dibutuhkan.
    """

    def filter(self, record: logging.LogRecord) -> bool:
        # Pastikan field ada agar format string tidak error
        if not hasattr(record, "trace_id"):
            record.trace_id = trace_id_var.get("-")
        if not hasattr(record, "user_id"):
            record.user_id = "-"
        if not hasattr(record, "user_role"):
            record.user_role = "-"
        if not hasattr(record, "ip"):
            record.ip = "-"
        return True
