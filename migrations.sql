create extension if not exists pgcrypto;

create table if not exists public.matches (
  id uuid primary key default gen_random_uuid(),
  discord_channel_id bigint,
  uploaded_by_discord_id bigint,
  source_filename text,
  tournament_name text,
  map_name text,
  created_at timestamptz not null default now()
);

create table if not exists public.teams (
  id uuid primary key default gen_random_uuid(),
  team_name text not null unique,
  created_at timestamptz not null default now()
);

create table if not exists public.match_results (
  id bigserial primary key,
  match_id uuid not null references public.matches(id) on delete cascade,
  placement_rank integer not null,
  team_id uuid references public.teams(id) on delete set null,
  players jsonb not null default '[]'::jsonb,
  kills integer not null default 0,
  placement_points integer not null default 0,
  total_points integer not null default 0,
  unique (match_id, placement_rank)
);

create table if not exists public.player_match_stats (
  id bigserial primary key,
  match_id uuid not null references public.matches(id) on delete cascade,
  placement_rank integer not null,
  player_ign text not null,
  kills integer not null default 0,
  unique (match_id, placement_rank, player_ign)
);

create table if not exists public.leaderboard (
  team_key text primary key,
  display_name text not null,
  matches_played integer not null default 0,
  total_kills integer not null default 0,
  total_placement_points integer not null default 0,
  total_points integer not null default 0,
  updated_at timestamptz not null default now()
);

create index if not exists idx_match_results_match_id on public.match_results(match_id);
create index if not exists idx_player_match_stats_match_id on public.player_match_stats(match_id);

grant usage on schema public to service_role;

grant select, insert, update, delete on all tables in schema public to service_role;
grant usage, select on all sequences in schema public to service_role;

alter default privileges in schema public
  grant select, insert, update, delete on tables to service_role;
alter default privileges in schema public
  grant usage, select on sequences to service_role;
