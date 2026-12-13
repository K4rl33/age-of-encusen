-- Statistiche anonime (13/12/2026). Nessun dato personale: solo un codice casuale per dispositivo.
-- Il gioco scrive solo con stat_log; i numeri si leggono solo con stat_summary e la chiave di Carlo.
create table if not exists public.stats_events (
  id bigserial primary key,
  at timestamptz not null default now(),
  dev text not null,          -- codice casuale del dispositivo
  ev text not null,           -- avvio | inizio | fine
  ch text,                    -- stabile | beta | alpha
  ver text,                   -- versione (es. 1.6.2 o 1.6.2.38)
  pl text,                    -- apk | android | iphone | pc
  info text                   -- avvio: installata/browser; inizio: pc/amici/forgia; fine: vittoria/sconfitta
);
create index if not exists stats_events_dev_at on public.stats_events (dev, at);
create index if not exists stats_events_at on public.stats_events (at);
alter table public.stats_events enable row level security;   -- nessuna policy: niente accesso diretto

create table if not exists public.stats_keys (k text primary key);  -- sha256 della chiave di lettura
alter table public.stats_keys enable row level security;

create or replace function public.stat_log(p_dev text, p_ev text, p_ch text default null, p_ver text default null, p_pl text default null, p_info text default null)
returns void language plpgsql security definer set search_path = public as $$
begin
  if p_dev is null or p_dev !~ '^[a-z0-9]{8,40}$' then return; end if;
  if p_ev not in ('avvio','inizio','fine') then return; end if;
  if (select count(*) from stats_events where dev = p_dev and at > now() - interval '1 day') >= 300 then return; end if;
  if (select count(*) from stats_events where at > now() - interval '1 minute') >= 3000 then return; end if;
  insert into stats_events (dev, ev, ch, ver, pl, info)
  values (p_dev, p_ev, left(p_ch, 10), left(p_ver, 20), left(p_pl, 10), left(p_info, 20));
end $$;
revoke all on function public.stat_log(text,text,text,text,text,text) from public;
grant execute on function public.stat_log(text,text,text,text,text,text) to anon, authenticated;

create or replace function public.stat_summary(p_key text)
returns json language plpgsql security definer set search_path = public as $$
declare r json;
begin
  if p_key is null or not exists (select 1 from stats_keys where k = encode(sha256(convert_to(p_key, 'UTF8')), 'hex')) then
    raise exception 'chiave_non_valida';
  end if;
  with e as (select *, (at at time zone 'Europe/Rome')::date as d from stats_events),
  first as (select dev, min(d) as d0 from e group by dev),
  days as (select generate_series((now() at time zone 'Europe/Rome')::date - 29, (now() at time zone 'Europe/Rome')::date, '1 day')::date as d)
  select json_build_object(
    'ora', now(),
    'dispositivi', (select count(distinct dev) from e),
    'attivi_oggi', (select count(distinct dev) from e where d = (now() at time zone 'Europe/Rome')::date),
    'attivi_7', (select count(distinct dev) from e where at > now() - interval '7 days'),
    'attivi_30', (select count(distinct dev) from e where at > now() - interval '30 days'),
    'partite', json_build_object(
       'iniziate', (select count(*) from e where ev = 'inizio'),
       'finite', (select count(*) from e where ev = 'fine'),
       'vinte', (select count(*) from e where ev = 'fine' and info = 'vittoria'),
       'tipo', (select coalesce(json_object_agg(info, n), '{}') from (select info, count(*) n from e where ev = 'inizio' group by info) x)),
    'giorni', (select json_agg(json_build_object('d', days.d,
         'disp', (select count(distinct dev) from e where e.d = days.d),
         'nuovi', (select count(*) from first where first.d0 = days.d),
         'iniziate', (select count(*) from e where e.d = days.d and ev = 'inizio'),
         'finite', (select count(*) from e where e.d = days.d and ev = 'fine')) order by days.d) from days),
    'piattaforme', (select coalesce(json_object_agg(pl, n), '{}') from (select coalesce(pl,'?') pl, count(distinct dev) n from e group by 1) x),
    'canali', (select coalesce(json_object_agg(ch, n), '{}') from (select coalesce(ch,'?') ch, count(distinct dev) n from e where at > now() - interval '30 days' group by 1) x),
    'versioni', (select coalesce(json_object_agg(ver, n), '{}') from (select coalesce(ch,'?')||' '||coalesce(ver,'?') ver, count(distinct dev) n from e where at > now() - interval '30 days' group by 1) x),
    'installata', (select count(distinct dev) from e where ev = 'avvio' and info = 'installata')
  ) into r;
  return r;
end $$;
revoke all on function public.stat_summary(text) from public;
grant execute on function public.stat_summary(text) to anon, authenticated;
