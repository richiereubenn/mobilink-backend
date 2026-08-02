"""
main/logging/middleware.py
TraceIDMiddleware — inject UUID unik ke ContextVar untuk setiap HTTP request.

Flow:
  1. process_request: Baca X-Request-ID dari header (jika ada, misal dari API Gateway
     atau Nginx), atau buat UUID baru. Set ke ContextVar agar semua logger dalam
     request ini otomatis mendapat trace_id yang sama.
  2. process_response: Tempelkan trace_id ke response header X-Request-ID agar
     frontend/klien bisa melakukan log correlation dari sisi mereka.

Posisi di MIDDLEWARE: harus di index awal (setelah SecurityMiddleware) agar
semua middleware berikutnya sudah punya trace_id.
"""

import uuid

from django.utils.deprecation import MiddlewareMixin

from main.logging.contextvar import trace_id_var


class TraceIDMiddleware(MiddlewareMixin):
    """
    Inject Trace ID unik ke setiap HTTP request.
    Prioritas: header X-Request-ID → buat UUID baru.
    """

    def process_request(self, request):
        # Terima Trace ID dari upstream (API Gateway, Nginx) jika ada.
        # Jika tidak ada, buat UUID baru untuk request ini.
        incoming = request.headers.get("X-Request-ID")
        trace_id = incoming if incoming else str(uuid.uuid4())

        # Simpan ke ContextVar — aman untuk concurrent requests (tidak shared antar thread)
        trace_id_var.set(trace_id)

        # Attach ke request object agar bisa diakses di view jika perlu
        request.trace_id = trace_id

    def process_response(self, request, response):
        # Kirimkan trace_id kembali ke klien via response header
        if hasattr(request, "trace_id"):
            response["X-Request-ID"] = request.trace_id
        return response
