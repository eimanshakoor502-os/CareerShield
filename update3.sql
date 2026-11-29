-- Run once in the Supabase SQL Editor, after update2.sql (safe to run again)
alter table public.jobs add column if not exists salary text;
alter table public.jobs add column if not exists posted_at timestamptz;

-- New jobs from the form get today's date
alter table public.jobs alter column posted_at set default now();

-- Lets the import refresh jobs that are already saved
grant select, insert, update on public.jobs to service_role;
