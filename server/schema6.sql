-- Encüsen: Anvil of Heroes: aggiornamento 6, statistiche che dicono chi torna e dove si lascia una partita (27/12/2026)
-- Da applicare dopo schema5.sql. Si può rilanciare. Non cambia stat_log e stat_summary: le versioni vecchie del gioco e della pagina continuano a funzionare.
-- Nessun dato personale: solo il codice casuale del dispositivo, come in schema4.sql.

-- ---------- una riga per ogni partita ----------
-- Il gioco la aggiorna mentre si gioca: se l'app viene chiusa resta l'ultima cosa saputa, cioè il punto in cui si è smesso.
create table if not exists public.stats_partite (
  dev text not null,                       -- codice casuale del dispositivo
  id text not null,                        -- codice della partita su quel dispositivo
  ini timestamptz not null default now(),
  ult timestamptz not null default now(),  -- ultimo aggiornamento
  ch text, ver text, pl text,              -- come in stats_events
  tipo text not null,                      -- pc | amici | forgia | resistenza
  dk text,                                 -- difficoltà
  sec int not null default 0,              -- secondi giocati davvero (senza pause e senza app in secondo piano)
  ep smallint,                             -- epoca raggiunta (1-7)
  ab smallint,                             -- abitanti all'ultimo aggiornamento
  cad smallint not null default 0,         -- quante volte è caduto il collegamento con gli amici
  es text,                                 -- vittoria | sconfitta | uscita | salvata | rete | attesa; vuoto = app chiusa o ancora in corso
  n int not null default 1,                -- aggiornamenti ricevuti
  primary key (dev, id)
);
create index if not exists stats_partite_ini on public.stats_partite (ini);
alter table public.stats_partite enable row level security;   -- nessuna policy: niente accesso diretto
revoke all on public.stats_partite from anon, authenticated;

-- ---------- dispositivi di Carlo ----------
-- Chi ha aperto l'alpha è escluso da solo (la usa solo Carlo); qui ci sono le scelte fatte a mano dalla pagina, che vincono.
create table if not exists public.stats_miei (
  dev text primary key,
  mio boolean not null,
  at timestamptz not null default now()
);
alter table public.stats_miei enable row level security;
revoke all on public.stats_miei from anon, authenticated;

create or replace function public._stat_chiave(p_key text) returns void
language plpgsql security definer set search_path = public as $$
begin
  if p_key is null or not exists (select 1 from stats_keys where k = encode(sha256(convert_to(p_key, 'UTF8')), 'hex')) then
    raise exception 'chiave_non_valida';
  end if;
end $$;

create or replace function public._stat_esclusi() returns setof text
language sql stable security definer set search_path = public as $$
  (select dev from stats_events where ch = 'alpha' union select dev from stats_partite where ch = 'alpha' union select dev from stats_miei where mio)
  except select dev from stats_miei where not mio
$$;
-- su Supabase le funzioni nuove sono aperte a tutti: queste due servono solo alle altre
revoke all on function public._stat_chiave(text) from public, anon, authenticated;
revoke all on function public._stat_esclusi() from public, anon, authenticated;

-- ---------- il gioco segna a che punto è la partita ----------
create or replace function public.stat_partita(p_dev text, p_id text, p_tipo text, p_sec int, p_es text default null,
  p_ch text default null, p_ver text default null, p_pl text default null, p_dk text default null,
  p_ep int default null, p_ab int default null, p_cad int default null)
returns void language plpgsql security definer set search_path = public as $$
begin
  if p_dev is null or p_dev !~ '^[a-z0-9]{8,40}$' or p_id is null or p_id !~ '^[A-Za-z0-9-]{3,24}$' then return; end if;
  if p_tipo is null or p_tipo not in ('pc','amici','forgia','resistenza') then return; end if;
  if p_es not in ('vittoria','sconfitta','uscita','salvata','rete','attesa') then p_es := null; end if;
  if not exists (select 1 from stats_partite where dev = p_dev and id = p_id) then
    if (select count(*) from stats_partite where dev = p_dev and ini > now() - interval '1 day') >= 80 then return; end if;
    if (select count(*) from stats_partite where ini > now() - interval '1 minute') >= 600 then return; end if;
  end if;
  insert into stats_partite as s (dev, id, tipo, sec, es, ch, ver, pl, dk, ep, ab, cad)
  values (p_dev, p_id, p_tipo, least(greatest(coalesce(p_sec,0),0), 86400), p_es, left(p_ch,10), left(p_ver,20), left(p_pl,10), left(p_dk,12),
    least(greatest(p_ep,1),7), least(greatest(p_ab,0),500), least(greatest(coalesce(p_cad,0),0),99))
  on conflict (dev, id) do update set
    ult = now(), n = s.n + 1, tipo = excluded.tipo, es = excluded.es, ver = excluded.ver,
    sec = greatest(s.sec, excluded.sec), ep = greatest(s.ep, excluded.ep), ab = coalesce(excluded.ab, s.ab),
    dk = coalesce(excluded.dk, s.dk), cad = greatest(s.cad, excluded.cad)
  -- una partita vinta o persa è chiusa: gli aggiornamenti arrivati in ritardo non contano
  where s.n < 500 and (s.es is null or s.es not in ('vittoria','sconfitta'));
end $$;
revoke all on function public.stat_partita(text,text,text,int,text,text,text,text,text,int,int,int) from public;
grant execute on function public.stat_partita(text,text,text,int,text,text,text,text,text,int,int,int) to anon, authenticated;

-- ---------- lettura: tutti i numeri della pagina ----------
-- p_ch: stabile | beta, vuoto = tutti. I dispositivi esclusi non contano in nessun numero.
create or replace function public.stat_cruscotto(p_key text, p_ch text default null)
returns json language plpgsql security definer set search_path = public as $$
declare r json; oggi date := (now() at time zone 'Europe/Rome')::date;
begin
  perform _stat_chiave(p_key);
  with x as materialized (select _stat_esclusi() as dev),
  e as materialized (select s.*, (s.at at time zone 'Europe/Rome')::date as d from stats_events s
    where not exists (select 1 from x where x.dev = s.dev) and (p_ch is null or s.ch = p_ch)),
  g as materialized (select dev, d from e group by dev, d),
  a as materialized (select g.dev, min(d) as d0, max(d) as du, count(*) as giorni from g group by g.dev),
  -- per ogni dispositivo: è tornato il giorno dopo? un altro giorno? dal settimo giorno in poi?
  t as materialized (select a.*, exists (select 1 from g where g.dev = a.dev and g.d = a.d0 + 1) as r1, a.du > a.d0 as rx, a.du >= a.d0 + 7 as r7,
    (select count(*) from e where e.dev = a.dev and ev = 'inizio') as ini,
    (select count(*) from e where e.dev = a.dev and ev = 'fine') as fin from a),
  -- durata delle partite finite anche con le versioni vecchie: dalla fine all'ultimo inizio dello stesso dispositivo
  o as (select dev, ev, at, lag(ev) over w as pev, lag(at) over w as pat from e where ev in ('inizio','fine') window w as (partition by dev order by at, id)),
  p as materialized (select s.*, case when es is not null then es when ult < now() - interval '1 hour' then 'chiusa' else 'corso' end as st
    from stats_partite s where not exists (select 1 from x where x.dev = s.dev) and (p_ch is null or s.ch = p_ch)),
  l as (select p.*, st in ('uscita','chiusa') as lasciata, st in ('vittoria','sconfitta') as finita from p),
  gg as (select generate_series(oggi - 29, oggi, '1 day')::date as d)
  select json_build_object(
    'ora', now(),
    'dal', (select min(d0) from a),
    'esclusi', (select count(*) from x where exists (select 1 from stats_events s where s.dev = x.dev)),
    'dispositivi', (select count(*) from a),
    'attivi_oggi', (select count(*) from g where d = oggi),
    'attivi_7', (select count(distinct dev) from g where d > oggi - 7),
    'attivi_7p', (select count(distinct dev) from g where d > oggi - 14 and d <= oggi - 7),
    'attivi_30', (select count(distinct dev) from g where d > oggi - 30),
    -- si contano solo i dispositivi per cui il periodo è già passato per intero
    'ritorno', (select json_build_object(
      'g1', count(*) filter (where d0 + 1 < oggi and r1), 'g1su', count(*) filter (where d0 + 1 < oggi),
      'g7', count(*) filter (where d0 + 7 < oggi and r7), 'g7su', count(*) filter (where d0 + 7 < oggi)) from t),
    'settimane', (select coalesce(json_agg(q order by q.s), '[]') from (select date_trunc('week', d0)::date as s, count(*) as n,
      count(*) filter (where d0 + 1 < oggi and r1) as g1, count(*) filter (where d0 + 1 < oggi) as g1su,
      count(*) filter (where d0 + 7 < oggi and r7) as g7, count(*) filter (where d0 + 7 < oggi) as g7su
      from t group by 1 order by 1 desc limit 12) q),
    'percorso', (select json_build_array(count(*), count(*) filter (where ini > 0), count(*) filter (where fin > 0), count(*) filter (where rx), count(*) filter (where ini >= 5)) from t),
    'partite', (select json_build_object(
      'iniziate', count(*) filter (where ev = 'inizio'), 'finite', count(*) filter (where ev = 'fine'),
      'vinte', count(*) filter (where ev = 'fine' and info = 'vittoria'),
      'iniziate_7', count(*) filter (where ev = 'inizio' and d > oggi - 7)) from e),
    'durata_finite', (select json_build_object('min', round(percentile_cont(.5) within group (order by extract(epoch from at - pat) / 60)), 'n', count(*))
      from o where ev = 'fine' and pev = 'inizio' and at - pat between interval '1 minute' and interval '5 hours'),
    'giorni', (select json_agg(json_build_object('d', gg.d,
      'attivi', (select count(*) from g where g.d = gg.d), 'nuovi', (select count(*) from a where a.d0 = gg.d),
      'iniziate', (select count(*) from e where e.d = gg.d and ev = 'inizio')) order by gg.d) from gg),
    'piattaforme', (select coalesce(json_object_agg(k, n), '{}') from (select coalesce(pl,'?') as k, count(distinct dev) as n from e group by 1) q),
    'canali', (select coalesce(json_object_agg(k, n), '{}') from (select coalesce(ch,'?') as k, count(distinct dev) as n from e where d > oggi - 30 group by 1) q),
    'versioni', (select coalesce(json_object_agg(k, n), '{}') from (select coalesce(ch,'?')||' '||coalesce(ver,'?') as k, count(distinct dev) as n from e where d > oggi - 7 group by 1) q),
    'tipi', (select coalesce(json_object_agg(k, n), '{}') from (select coalesce(info,'?') as k, count(*) as n from e where ev = 'inizio' group by 1) q),
    -- da qui in poi solo le partite delle versioni nuove del gioco
    'dett', (select json_build_object(
      'dal', (select min((ini at time zone 'Europe/Rome')::date) from l),
      'n', (select count(*) from l), 'corso', (select count(*) from l where st = 'corso'), 'dispositivi', (select count(distinct dev) from l),
      'esiti', (select coalesce(json_object_agg(st, n), '{}') from (select st, count(*) as n from l group by st) q),
      'min_lasciate', (select round((percentile_cont(.5) within group (order by sec) / 60.0)::numeric, 1) from l where lasciata),
      'min_finite', (select round((percentile_cont(.5) within group (order by sec) / 60.0)::numeric, 1) from l where finita),
      -- minuti: fino a 1, 3, 5, 10, 20, 30, 45, oltre
      'minuti', (select coalesce(json_object_agg(b, n), '{}') from (select width_bucket(sec, array[60,180,300,600,1200,1800,2700]) as b, count(*) as n from l where lasciata group by 1) q),
      'epoche', (select coalesce(json_object_agg(ep, n), '{}') from (select coalesce(ep,1) as ep, count(*) as n from l where lasciata group by 1) q),
      'abitanti', (select round(percentile_cont(.5) within group (order by ab)) from l where lasciata),
      'per_dk', (select coalesce(json_agg(q), '[]') from (select coalesce(dk,'?') as k, count(*) as n, count(*) filter (where finita) as fin,
        count(*) filter (where st = 'vittoria') as vin, count(*) filter (where lasciata) as las from l where tipo = 'pc' and st <> 'corso' group by 1) q),
      'per_tipo', (select coalesce(json_agg(q), '[]') from (select tipo as k, count(*) as n, count(*) filter (where finita) as fin,
        count(*) filter (where st = 'vittoria') as vin, count(*) filter (where lasciata) as las from l where st <> 'corso' group by 1) q),
      'amici', (select json_build_object('n', count(*), 'cadute', count(*) filter (where cad > 0), 'riprese', count(*) filter (where cad > 0 and st not in ('rete','attesa')),
        'rete', count(*) filter (where st = 'rete'), 'attesa', count(*) filter (where st = 'attesa')) from l where tipo = 'amici')))
  ) into r;
  return r;
end $$;
revoke all on function public.stat_cruscotto(text,text) from public;
grant execute on function public.stat_cruscotto(text,text) to anon, authenticated;

-- ---------- elenco dei dispositivi, per riconoscere i propri ----------
create or replace function public.stat_dispositivi(p_key text)
returns json language plpgsql security definer set search_path = public as $$
begin
  perform _stat_chiave(p_key);
  return (with x as materialized (select _stat_esclusi() as dev)
    select coalesce(json_agg(q order by q.ult desc), '[]') from (
      select s.dev, min(s.at) as pri, max(s.at) as ult, count(distinct (s.at at time zone 'Europe/Rome')::date) as giorni,
        count(*) filter (where ev = 'inizio') as ini, (array_agg(pl order by s.at desc))[1] as pl,
        (array_agg(coalesce(ch,'?')||' '||coalesce(ver,'?') order by s.at desc))[1] as ver,
        bool_or(ch = 'alpha') as alpha, exists (select 1 from x where x.dev = s.dev) as mio
      from stats_events s group by s.dev order by max(s.at) desc limit 200) q);
end $$;
revoke all on function public.stat_dispositivi(text) from public;
grant execute on function public.stat_dispositivi(text) to anon, authenticated;

create or replace function public.stat_mio(p_key text, p_dev text, p_mio boolean)
returns void language plpgsql security definer set search_path = public as $$
begin
  perform _stat_chiave(p_key);
  if p_dev is null or p_dev !~ '^[a-z0-9]{8,40}$' or p_mio is null then raise exception 'non_valido'; end if;
  insert into stats_miei (dev, mio) values (p_dev, p_mio) on conflict (dev) do update set mio = excluded.mio, at = now();
end $$;
revoke all on function public.stat_mio(text,text,boolean) from public;
grant execute on function public.stat_mio(text,text,boolean) to anon, authenticated;
