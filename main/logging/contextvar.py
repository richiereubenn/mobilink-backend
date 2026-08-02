"""
main/logging/contextvar.py
Deklarasi ContextVar trace_id_var — satu sumber kebenaran untuk Trace ID.
Digunakan oleh TraceIDMiddleware (inject) dan TraceIDFilter (baca).
"""

import contextvars

# Trace ID unik per-request. Default "-" jika dipanggil di luar request context
# (misal: management commands, Celery tasks).
trace_id_var: contextvars.ContextVar[str] = contextvars.ContextVar(
    "trace_id", default="-"
)
