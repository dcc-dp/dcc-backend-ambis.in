# AGENTS.md — dcc-backend-ambis.in

Backend FastAPI (async SQLAlchemy + asyncpg), Python 3.11. Dibaca oleh agent AI mana pun
(Claude Code, DSH, dll.). Fakta di sini diverifikasi dari kode; kalau berbeda dengan repo,
repo yang benar dan berkas ini harus diperbaiki.

## Perintah
- Periksa semuanya: `scripts/check` (test dengan pagar DB/LLM). Jalankan sebelum menyatakan selesai.
- Satu test: `scripts/check tests/test_visual_ask.py -k nama`.
- Jalankan app: `uvicorn app.main:app --reload --port 8001` (entry `app/main.py`).
- Pakai `.venv` (Python 3.11), bukan Python sistem.

## Struktur
- `app/core/` konfigurasi, DB, utilitas; `app/api/v1/` route dan service; `app/models/`; `app/tools/`.
- `alembic/` migrasi; `prompts/` template Jinja2; `eval/` kasus emas; `tests/` unit test.
- `scripts/` skrip manual, bukan bagian pytest (kecuali `check`).

## Aturan keras
- Database dev **dipakai bersama seluruh tim** (Supabase). Jangan buat Postgres/Supabase sendiri.
- Jangan menjalankan `alembic upgrade`, `scripts/ingest_book_chunks.py`, `backfill_embeddings.py`,
  `smoke_hermes_pipeline.py` tanpa izin eksplisit user: semuanya menulis ke DB yang aktif di `.env`.
- Jangan membaca atau mencetak `.env`. Nama variabel ada di `.env.example`.
- Test memakai fake (`FakeSession`, `monkeypatch`, `dependency_overrides[get_db]`), tidak butuh DB.
  Test baru harus mengikuti pola itu. `scripts/check` memaksa `DATABASE_URL` ke alamat mati.
- Jangan commit `.env`. Jangan menambah dependency tanpa konfirmasi.

## Konvensi
- Commit conventional: `feat(ask): ...`, `fix(llm): ...`. Branch `feat/`, `fix/`, `test/`, `chore/`.
- Perubahan lewat PR ke `main` (remote `dcc-dp`).
- Type check opsional: `pyright` (config di `pyrightconfig.json`); belum ada ruff/black/CI.

## Dokumen
- `README.md` (Indonesia), `docs/SUPABASE_SETUP.md` (env), `docs/TOOL_SIGNATURES.md` (kontrak tool Hermes).
