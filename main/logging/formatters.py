"""
main/logging/formatters.py
Custom formatters untuk Mobilink.

MobilinkJsonFormatter — output log sebagai JSON satu baris (machine-readable).
Ideal untuk production environment (Docker, Kubernetes, AWS CloudWatch, Datadog).

Di development, gunakan format verbose string yang lebih mudah dibaca manusia
(dikonfigurasi langsung di settings.py LOGGING['formatters']['verbose']).
"""

import json
import logging
import traceback


class MobilinkJsonFormatter(logging.Formatter):
    """
    Format log record sebagai single-line JSON.

    Output contoh:
    {
      "timestamp": "2026-08-01T09:55:00.123000",
      "level": "ERROR",
      "logger": "main.views.auth_views",
      "message": "Login gagal: user tidak ditemukan",
      "trace_id": "a4f89b12-9c3e-4b21-8761",
      "user_id": "-",
      "user_role": "-",
      "ip": "-",
      "module": "auth_views",
      "line": 61,
      "exception": "..."  // hanya ada jika terjadi exception
    }
    """

    def format(self, record: logging.LogRecord) -> str:
        log_entry = {
            "timestamp": self.formatTime(record, datefmt="%Y-%m-%dT%H:%M:%S.%f"),
            "level": record.levelname,
            "logger": record.name,
            "message": record.getMessage(),
            # Metadata dari filter — default "-" jika filter tidak terpasang
            "trace_id": getattr(record, "trace_id", "-"),
            "user_id": getattr(record, "user_id", "-"),
            "user_role": getattr(record, "user_role", "-"),
            "ip": getattr(record, "ip", "-"),
            # Source location
            "module": record.module,
            "line": record.lineno,
        }

        # Sertakan exception traceback jika ada
        if record.exc_info:
            log_entry["exception"] = self.formatException(record.exc_info)

        return json.dumps(log_entry, ensure_ascii=False)
