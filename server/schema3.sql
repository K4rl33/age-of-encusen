-- Age of Encusen: aggiornamento 3 (canali alpha/beta ad accesso ristretto, profilo speciale automatico)
create table if not exists public.access (
  email text primary key,                       -- sempre in minuscolo
  level text not null check (level in ('alpha','beta')),
  added_at timestamptz not null default now()
);
alter table public.access enable row level security;   -- nessuna policy: si legge solo dalle funzioni

create or replace function public._me() returns public.profiles
language plpgsql security definer set search_path = public as $$
declare p public.profiles; em text := lower(coalesce(auth.jwt()->>'email',''));
begin
  if auth.uid() is null then raise exception 'non_autenticato'; end if;
  insert into profiles(id) values (auth.uid()) on conflict do nothing;
  -- chi è nell'elenco alpha ha il profilo speciale: tutto sbloccato
  update profiles set admin = true, legends = '{0,1,2,3,4,5,6}'
   where id = auth.uid() and not admin and exists (select 1 from access where email = em and level = 'alpha');
  select * into p from profiles where id = auth.uid() for update;
  return p;
end $$;
revoke all on function public._me() from public, anon, authenticated;

-- il gioco chiede: questo account può usare il canale 'alpha' o 'beta'?
create or replace function public.channel_ok(p_ch text) returns boolean
language sql stable security definer set search_path = public as $$
  select auth.uid() is not null and exists (
    select 1 from access where email = lower(coalesce(auth.jwt()->>'email',''))
      and (level = 'alpha' or (p_ch = 'beta' and level = 'beta')))
$$;
revoke all on function public.channel_ok(text) from public, anon;
grant execute on function public.channel_ok(text) to authenticated;
