-- Database for the reading guide's progress sync.
-- Run once in the Supabase dashboard: SQL Editor > New query > paste > Run.
--
-- reading-list.html stores one row per signed-in user: { issue id: true } for every issue read.
--   select: sb.from('progress').select('state').eq('user_id', id).single()
--   save:   sb.from('progress').upsert({ user_id, state, updated_at })

create table if not exists public.progress (
  user_id    uuid primary key references auth.users (id) on delete cascade,
  state      jsonb not null default '{}'::jsonb,
  updated_at timestamptz not null default now()
);

-- Let signed-in users reach the table through the Data API. New projects can be created with
-- "Grant API access to new tables automatically" turned off, so grant it explicitly.
-- Signed-out visitors (anon) get nothing.
grant select, insert, update on public.progress to authenticated;
revoke all on public.progress from anon;

-- Row level security: each user can only see and change their own row.
alter table public.progress enable row level security;

drop policy if exists "read own progress" on public.progress;
create policy "read own progress" on public.progress
  for select to authenticated
  using ((select auth.uid()) = user_id);

drop policy if exists "insert own progress" on public.progress;
create policy "insert own progress" on public.progress
  for insert to authenticated
  with check ((select auth.uid()) = user_id);

drop policy if exists "update own progress" on public.progress;
create policy "update own progress" on public.progress
  for update to authenticated
  using ((select auth.uid()) = user_id)
  with check ((select auth.uid()) = user_id);
