# Deploy backend ambis.in

Panduan menyiapkan dan menjalankan backend di server. Belum ada VPS; langkah 1-2 bisa dicoba di laptop.

## 0. Yang harus benar sebelum produksi

| Hal | Nilai produksi | Mengapa |
|---|---|---|
| `DEBUG` | `false` | `true` (default kode) membuat SQLAlchemy mencetak SQL beserta parameter: vektor dan jawaban siswa masuk ke log. Image Docker sudah men-set `DEBUG=false`, `.env` server jangan menimpanya. |
| `SECRET_KEY` | acak, >= 32 karakter | Default di kode adalah string publik. |
| `--reload` | tidak dipakai | Pemantau file untuk pengembangan; `Dockerfile` sudah tidak memakainya. |
| CORS | persempit | `app/main.py` memakai `allow_origins=["*"]`. Ganti ke domain frontend sebelum dibuka ke publik (belum dikerjakan). |
| Cache jawaban Ask | per proses | Satu worker uvicorn = satu cache. Bila memakai banyak worker, tiap worker punya cache sendiri; cache bersama (Redis) belum ada. |

## 1. Uji di laptop dengan Docker Compose

```
docker compose up --build        # db (pgvector) -> migrate (alembic upgrade head) -> api di :8013
curl http://127.0.0.1:8013/api/v1/health      # {"status":"ok","database":"connected",...}
docker compose down -v           # hentikan dan hapus data uji
```

- DB uji berisi skema saja, tanpa korpus buku. `deploy/auth_stub.sql` meniru skema `auth` milik Supabase supaya migrasi jalan.
- Tanpa kunci LLM, `/ask/visual` jatuh ke catatan `degraded`. Untuk mencoba jawaban sungguhan, buat `.env.compose`
  (tidak di-commit) berisi `LLM_*` dan `EMBEDDING_*` seperti `deploy/env.production.example`.
- Compose ini hanya untuk uji; jangan dipakai sebagai produksi (kata sandi DB tertanam).

## 2. Server (VPS)

1. Pasang Docker. Salin repo atau tarik image.
2. Buat `.env` dari `deploy/env.production.example`, isi nilainya langsung di server (`chmod 600 .env`).
3. Siapkan database: Supabase (session pooler, port 5432) atau Postgres dengan ekstensi `vector`.
4. Build dan migrasi:
   ```
   docker build -t ambis-api .
   docker run --rm --env-file .env ambis-api alembic upgrade head
   ```
5. Jalankan:
   ```
   docker run -d --name ambis-api --restart unless-stopped --env-file .env -p 127.0.0.1:8001:8001 ambis-api
   ```
   Pasang reverse proxy (Caddy/Nginx) dengan HTTPS di depan port 8001; jangan buka 8001 langsung ke internet.
6. Cek: `docker ps` (kolom STATUS harus `healthy`) dan `curl https://<domain>/api/v1/health`.
7. Korpus buku (92 chunk) tidak ikut migrasi. Di DB baru jalankan `scripts/ingest_book_chunks.py` lalu
   `scripts/backfill_embeddings.py` (keduanya menulis ke DB aktif dan memanggil API embedding).
   Pada Supabase bersama korpus sudah ada.

## 3. Operasional

- Log: `docker logs -f ambis-api`. Satu baris `ask_visual ...` per permintaan Ask: `cache_hit`, `refs`, `top1`, `attempts`, `ms`, `usage`.
- Restart: `docker restart ambis-api`. Cache jawaban Ask ikut kosong.
- Rilis baru: `git pull`, `docker build -t ambis-api .`, jalankan migrasi (langkah 4), lalu `docker rm -f ambis-api` dan jalankan ulang (langkah 5).
- Rollback: jalankan ulang image sebelumnya (beri tag per versi, misalnya `ambis-api:2026-12-15`). Migrasi yang sudah jalan
  tidak otomatis mundur: `alembic downgrade -1` hanya bila migrasi terbaru memang ingin dibatalkan.
