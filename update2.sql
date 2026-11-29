-- Run once in the Supabase SQL Editor (safe to run again)
alter table public.jobs add column if not exists apply_link text;
alter table public.jobs add column if not exists image_url text;
alter table public.jobs add column if not exists source text;
alter table public.jobs add column if not exists source_id text;

-- Stops the same imported job being saved twice
create unique index if not exists jobs_source_id_key on public.jobs (source_id);

grant select, insert on public.jobs to service_role;
