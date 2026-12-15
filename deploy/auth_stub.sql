-- Stub minimal skema `auth` milik Supabase supaya migration backend jalan di Postgres lokal.
-- Hanya untuk container lokal ambis-pg-local, bukan untuk Supabase.
create schema if not exists auth;
create table if not exists auth.users (id uuid primary key);
create or replace function auth.uid() returns uuid language sql stable as $$ select null::uuid $$;
