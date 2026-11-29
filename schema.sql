-- Safe to run again: it will not delete your jobs
create table if not exists public.jobs (
  id bigint generated always as identity primary key,
  title text not null,
  company text not null,
  location text not null,
  description text not null,
  status text not null check (status in ('genuine', 'suspicious'))
);

alter table public.jobs enable row level security;

grant usage on schema public to anon, service_role;
grant select on public.jobs to anon;
grant select, insert on public.jobs to service_role;

drop policy if exists "Public can read jobs" on public.jobs;
create policy "Public can read jobs"
  on public.jobs for select to anon using (true);

-- Made-up sample jobs for testing CV matching
insert into public.jobs (title, company, location, description, status)
select * from (values
  ('Python Developer Intern', 'Sample Soft (demo)', 'Lahore',
   'Skills: Python, Flask, SQL, Git.', 'genuine'),
  ('Frontend Developer', 'Demo Web Studio', 'Multan',
   'Skills: HTML, CSS, JavaScript, React.', 'genuine'),
  ('SEO and Marketing Assistant', 'Sample Media (demo)', 'Remote',
   'Skills: SEO, Digital Marketing, Content Writing.', 'genuine'),
  ('Data Analyst Intern', 'Demo Analytics', 'Islamabad',
   'Skills: Python, Excel, SQL, Data Analysis.', 'genuine')
) as v(title, company, location, description, status)
where not exists (
  select 1 from public.jobs j where j.title = v.title and j.company = v.company
);
