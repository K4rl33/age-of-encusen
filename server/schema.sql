-- Age of Encusen: profili online (Supabase / Postgres)
-- Regola generale: il gioco NON scrive mai direttamente nelle tabelle.
-- Legge solo le proprie righe e cambia i dati solo con le funzioni qui sotto,
-- che controllano le regole (costi, limiti, proprietà delle carte).

create table if not exists public.profiles (
  id uuid primary key references auth.users on delete cascade,
  name text not null default '',
  wins int not null default 0,
  losses int not null default 0,
  glory int not null default 0,          -- gloria guadagnata in totale
  spent int not null default 0,          -- gloria spesa
  legends int[] not null default '{}',   -- carte delle 7 leggende possedute (0..6)
  lvl_glory int not null default 0,      -- livelli per cui il premio in gloria è già stato dato (bitmask)
  chest_day date,                        -- ultimo giorno in cui è stato aperto lo scrigno
  last_win timestamptz,
  soft jsonb not null default '{}',      -- dati non critici: xp, livello, missioni, eroe attivo, impostazioni
  migrated boolean not null default false,
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now()
);

create table if not exists public.heroes (
  id text primary key,                   -- una carta esiste una volta sola al mondo
  owner uuid not null references public.profiles on delete cascade,
  data jsonb not null,                   -- {name,civ,rar,wpn,pw,hp,atk,spd,tr,lvl}
  extra jsonb not null default '{}',     -- foto e descrizione (eroi creati); in futuro ritratto IA
  origin text not null default 'forge',  -- forge | custom | migrated | trade | capture
  created_at timestamptz not null default now()
);
create index if not exists heroes_owner on public.heroes(owner);

create table if not exists public.hero_log (
  n bigint generated always as identity primary key,
  hero text not null, from_uid uuid, to_uid uuid, reason text not null,
  at timestamptz not null default now()
);

create table if not exists public.trades (      -- codici di scambio: validi una volta sola
  code text primary key,
  hero text not null references public.heroes on delete cascade,
  from_uid uuid not null,
  created_at timestamptz not null default now()
);

create table if not exists public.mp_matches (  -- partite multiplayer con eroi in palio
  code text primary key,
  host uuid not null,
  created_at timestamptz not null default now(),
  started_at timestamptz,
  closed boolean not null default false
);
create table if not exists public.mp_players (
  code text references public.mp_matches on delete cascade,
  uid uuid not null,
  hero text,                                    -- carta messa in palio (può essere nulla)
  captured boolean not null default false,
  primary key (code, uid)
);

alter table public.profiles   enable row level security;
alter table public.heroes     enable row level security;
alter table public.hero_log   enable row level security;
alter table public.trades     enable row level security;
alter table public.mp_matches enable row level security;
alter table public.mp_players enable row level security;

drop policy if exists own_profile on public.profiles;
create policy own_profile on public.profiles for select using (id = auth.uid());
drop policy if exists own_heroes on public.heroes;
create policy own_heroes on public.heroes for select using (owner = auth.uid());
-- nessuna policy di scrittura: si scrive solo tramite le funzioni (security definer)

-- ---------- utilità ----------
create or replace function public._me() returns public.profiles
language plpgsql security definer set search_path = public as $$
declare p public.profiles;
begin
  if auth.uid() is null then raise exception 'non_autenticato'; end if;
  insert into profiles(id) values (auth.uid()) on conflict do nothing;
  select * into p from profiles where id = auth.uid() for update;
  return p;
end $$;
revoke all on function public._me() from public, anon, authenticated;

create or replace function public._hero_ok(h jsonb, old boolean) returns boolean
language plpgsql immutable as $$
declare t jsonb;
begin
  if jsonb_typeof(h) <> 'object' then return false; end if;
  if coalesce(length(trim(h->>'name')),0) not between 1 and 28 then return false; end if;
  if (h->>'civ')::int not between 0 and 6 or (h->>'rar')::int not between 0 and 3
     or (h->>'wpn')::int not between 0 and 6 or (h->>'pw')::int not between 0 and 6
     or (h->>'lvl')::int not between 1 and 5 then return false; end if;
  if old then
    if (h->>'hp')::numeric not between 1 and 2000 or (h->>'atk')::numeric not between 1 and 100
       or (h->>'spd')::numeric not between 0.5 and 3 then return false; end if;
  else
    if (h->>'hp')::numeric not between 400 and 480 or (h->>'atk')::numeric not between 15 and 20
       or (h->>'spd')::numeric not between 1.6 and 1.9 then return false; end if;
  end if;
  t := h->'tr';
  if jsonb_typeof(t) <> 'array' or jsonb_array_length(t) not between 1 and 2 then return false; end if;
  if (t->>0)::int not between 0 and 5 then return false; end if;
  if jsonb_array_length(t) = 2 and ((t->>1)::int not between 0 and 5 or (t->>1) = (t->>0)) then return false; end if;
  return true;
exception when others then return false;
end $$;

create or replace function public._hero_pick(h jsonb) returns jsonb language sql immutable as $$
  select jsonb_build_object('name', trim(h->>'name'), 'civ', (h->>'civ')::int, 'rar', (h->>'rar')::int,
    'wpn', (h->>'wpn')::int, 'pw', (h->>'pw')::int, 'hp', (h->>'hp')::numeric, 'atk', (h->>'atk')::numeric,
    'spd', (h->>'spd')::numeric, 'tr', h->'tr', 'lvl', (h->>'lvl')::int)
$$;

-- ---------- lettura completa ----------
create or replace function public.get_state() returns jsonb
language plpgsql security definer set search_path = public as $$
declare p profiles;
begin
  p := _me();
  return jsonb_build_object('profile', to_jsonb(p),
    'heroes', coalesce((select jsonb_agg(data || jsonb_build_object('id', id, 'extra', extra) order by created_at)
                        from heroes where owner = p.id), '[]'::jsonb));
end $$;

-- ---------- primo accesso: porta online i progressi del telefono (una volta sola) ----------
create or replace function public.migrate_local(p_prof jsonb, p_extra jsonb default '{}') returns jsonb
language plpgsql security definer set search_path = public as $$
declare p profiles; h jsonb; hid text; k text; leg int[] := '{}';
begin
  p := _me();
  if p.migrated then return get_state(); end if;
  for k in select jsonb_object_keys(coalesce(p_prof->'cards','{}'::jsonb)) loop
    if k ~ '^[0-6]$' and (p_prof->'cards'->>k) = 'true' then leg := leg || k::int; end if;
  end loop;
  update profiles set
    wins   = least(greatest(coalesce((p_prof->>'wins')::int,0),0), 5000),
    glory  = least(greatest(coalesce((p_prof->>'glory')::int,0),0), 8000),
    spent  = least(greatest(coalesce((p_prof->>'spent')::int,0),0), 8000),
    legends = leg,
    lvl_glory = 1023,  -- i premi di livello già presi sul telefono non si riprendono
    soft = coalesce(p_prof,'{}'::jsonb) - 'heroes' - 'cards' - 'wins' - 'glory' - 'spent' - 'gone',
    migrated = true, updated_at = now()
  where id = p.id;
  for h in select * from jsonb_array_elements(coalesce(p_prof->'heroes','[]'::jsonb)) limit 200 loop
    hid := h->>'id';
    if hid ~ '^[A-Za-z0-9_-]{1,40}$' and _hero_ok(h, true) then
      insert into heroes(id, owner, data, extra, origin)
      values (hid, p.id, _hero_pick(h), coalesce(p_extra->hid,'{}'::jsonb), 'migrated')
      on conflict do nothing;   -- se la carta è già di qualcun altro, resta sua
      if found then insert into hero_log(hero,to_uid,reason) values (hid,p.id,'migrated'); end if;
    end if;
  end loop;
  return get_state();
end $$;

-- ---------- dati non critici ----------
create or replace function public.save_soft(p_soft jsonb, p_name text default null) returns void
language plpgsql security definer set search_path = public as $$
declare p profiles;
begin
  p := _me();
  if pg_column_size(p_soft) > 20000 then raise exception 'troppo_grande'; end if;
  update profiles set soft = p_soft, name = coalesce(left(trim(p_name),24), name), updated_at = now() where id = p.id;
end $$;

-- ---------- fine partita ----------
create or replace function public.report_match(p_win boolean) returns jsonb
language plpgsql security definer set search_path = public as $$
declare p profiles;
begin
  p := _me();
  if p_win then
    -- una vittoria vera dura almeno qualche minuto
    if p.last_win is not null and now() - p.last_win < interval '3 minutes' then raise exception 'troppo_presto'; end if;
    update profiles set wins = wins+1, glory = glory+1, last_win = now(), updated_at = now() where id = p.id;
  else
    update profiles set losses = losses+1, updated_at = now() where id = p.id;
  end if;
  return get_state();
end $$;

create or replace function public.open_chest() returns jsonb
language plpgsql security definer set search_path = public as $$
declare p profiles;
begin
  p := _me();
  if p.chest_day = current_date then raise exception 'gia_aperto'; end if;
  update profiles set glory = glory+1, chest_day = current_date, updated_at = now() where id = p.id;
  return get_state();
end $$;

-- premi in gloria dei livelli 5, 8, 10 (una volta sola ciascuno)
create or replace function public.level_reward(p_lvl int) returns jsonb
language plpgsql security definer set search_path = public as $$
declare p profiles; g int;
begin
  p := _me();
  g := case p_lvl when 5 then 1 when 8 then 1 when 10 then 2 else 0 end;
  if g = 0 or (p.lvl_glory & (1 << p_lvl)) <> 0 then return get_state(); end if;
  if p.wins < p_lvl then raise exception 'livello_non_raggiunto'; end if;
  update profiles set glory = glory+g, lvl_glory = lvl_glory | (1 << p_lvl), updated_at = now() where id = p.id;
  return get_state();
end $$;

-- ---------- carte ----------
create or replace function public.forge_legend(p_n int) returns jsonb
language plpgsql security definer set search_path = public as $$
declare p profiles;
begin
  p := _me();
  if p_n not between 0 and 6 or p_n = any(p.legends) then raise exception 'non_valido'; end if;
  if p.wins < 10 or p.glory - p.spent < 10 then raise exception 'non_basta'; end if;
  update profiles set spent = spent+10, legends = legends || p_n, updated_at = now() where id = p.id;
  return get_state();
end $$;

-- eroe generato: la rarità e i valori li tira il server, non il telefono
create or replace function public.forge_hero(p_civ int, p_name text) returns jsonb
language plpgsql security definer set search_path = public as $$
declare p profiles; r float := random(); ri int; tr jsonb; t1 int; t2 int; hid text; d jsonb;
begin
  p := _me();
  if p_civ not between 0 and 6 or coalesce(length(trim(p_name)),0) not between 1 and 28 then raise exception 'non_valido'; end if;
  if p.wins < 20 or p.glory - p.spent < 25 then raise exception 'non_basta'; end if;
  ri := case when r < .55 then 0 when r < .85 then 1 when r < .97 then 2 else 3 end;
  t1 := floor(random()*6)::int; tr := jsonb_build_array(t1);
  if ri = 3 then t2 := (t1 + 1 + floor(random()*5)::int) % 6; tr := tr || to_jsonb(t2); end if;
  hid := 'h' || replace(gen_random_uuid()::text,'-','');
  d := jsonb_build_object('name', trim(p_name), 'civ', p_civ, 'rar', ri, 'wpn', floor(random()*7)::int,
    'pw', floor(random()*7)::int, 'hp', 400 + floor(random()*80)::int, 'atk', 15 + floor(random()*6)::int,
    'spd', round((1.6 + random()*.3)::numeric, 2), 'tr', tr, 'lvl', 1);
  update profiles set spent = spent+25, updated_at = now() where id = p.id;
  insert into heroes(id, owner, data, origin) values (hid, p.id, d, 'forge');
  insert into hero_log(hero,to_uid,reason) values (hid,p.id,'forge');
  return get_state() || jsonb_build_object('new', hid);
end $$;

-- eroe creato dal giocatore (carta "+"): 15 punti, sempre Comune
create or replace function public.create_hero(p_h jsonb, p_extra jsonb default '{}') returns jsonb
language plpgsql security definer set search_path = public as $$
declare p profiles; hid text; pts numeric;
begin
  p := _me();
  if not _hero_ok(p_h, false) or (p_h->>'rar')::int <> 0 or (p_h->>'lvl')::int <> 1 or jsonb_array_length(p_h->'tr') <> 1
    then raise exception 'non_valido'; end if;
  pts := ((p_h->>'hp')::numeric-400)/8 + ((p_h->>'atk')::numeric-15)*2 + ((p_h->>'spd')::numeric-1.6)/.03;
  if pts > 15.6 then raise exception 'troppi_punti'; end if;
  if (select count(*) from heroes where owner = p.id and origin = 'custom') >= 20 then raise exception 'troppi_eroi'; end if;
  if pg_column_size(p_extra) > 120000 then raise exception 'foto_troppo_grande'; end if;
  hid := 'h' || replace(gen_random_uuid()::text,'-','');
  insert into heroes(id, owner, data, extra, origin) values (hid, p.id, _hero_pick(p_h), coalesce(p_extra,'{}'), 'custom');
  insert into hero_log(hero,to_uid,reason) values (hid,p.id,'custom');
  return get_state() || jsonb_build_object('new', hid);
end $$;

-- ---------- scambio: chi cede crea un codice, chi riceve lo usa (una volta sola) ----------
create or replace function public.trade_offer(p_hero text) returns text
language plpgsql security definer set search_path = public as $$
declare p profiles; c text;
begin
  p := _me();
  if not exists (select 1 from heroes where id = p_hero and owner = p.id) then raise exception 'non_tuo'; end if;
  delete from trades where hero = p_hero;
  c := 'ENC2-' || upper(substr(replace(gen_random_uuid()::text,'-',''),1,10));
  insert into trades(code, hero, from_uid) values (c, p_hero, p.id);
  return c;
end $$;

create or replace function public.trade_cancel(p_hero text) returns void
language plpgsql security definer set search_path = public as $$
begin
  delete from trades where hero = p_hero and from_uid = auth.uid();
end $$;

create or replace function public.trade_claim(p_code text) returns jsonb
language plpgsql security definer set search_path = public as $$
declare p profiles; t trades;
begin
  p := _me();
  delete from trades where code = upper(trim(p_code)) returning * into t;
  if t.code is null then raise exception 'codice_non_valido'; end if;
  if t.from_uid = p.id then return get_state(); end if;   -- riprendo la mia carta
  update heroes set owner = p.id, origin = 'trade' where id = t.hero and owner = t.from_uid;
  if not found then raise exception 'codice_non_valido'; end if;
  insert into hero_log(hero,from_uid,to_uid,reason) values (t.hero,t.from_uid,p.id,'trade');
  return get_state() || jsonb_build_object('new', t.hero);
end $$;

-- ---------- multiplayer: eroi in palio e cattura ----------
-- L'host apre la partita, ognuno entra con il proprio accesso e (se vuole) mette in palio una carta.
-- Il vincitore può catturare UNA carta in palio di un altro giocatore della stessa partita.
create or replace function public.mp_open(p_code text) returns void
language plpgsql security definer set search_path = public as $$
declare p profiles;
begin
  p := _me();
  if p_code !~ '^[A-Za-z0-9_-]{4,40}$' then raise exception 'non_valido'; end if;
  delete from mp_matches where created_at < now() - interval '1 day';
  insert into mp_matches(code, host) values (p_code, p.id);
end $$;

create or replace function public.mp_join(p_code text, p_hero text default null) returns void
language plpgsql security definer set search_path = public as $$
declare p profiles; m mp_matches;
begin
  p := _me();
  select * into m from mp_matches where code = p_code for update;
  if m.code is null or m.started_at is not null or m.closed then raise exception 'partita_non_valida'; end if;
  if p_hero is not null and not exists (select 1 from heroes where id = p_hero and owner = p.id) then raise exception 'non_tuo'; end if;
  insert into mp_players(code, uid, hero) values (p_code, p.id, p_hero)
  on conflict (code, uid) do update set hero = excluded.hero;
end $$;

create or replace function public.mp_start(p_code text) returns void
language plpgsql security definer set search_path = public as $$
begin
  update mp_matches set started_at = now() where code = p_code and host = auth.uid() and started_at is null;
  if not found then raise exception 'partita_non_valida'; end if;
end $$;

create or replace function public.mp_capture(p_code text, p_hero text) returns jsonb
language plpgsql security definer set search_path = public as $$
declare p profiles; m mp_matches; v mp_players;
begin
  p := _me();
  select * into m from mp_matches where code = p_code for update;
  if m.code is null or m.closed or m.started_at is null
     or now() - m.started_at < interval '3 minutes' or now() - m.started_at > interval '4 hours'
    then raise exception 'partita_non_valida'; end if;
  if not exists (select 1 from mp_players where code = p_code and uid = p.id) then raise exception 'non_in_partita'; end if;
  select * into v from mp_players where code = p_code and hero = p_hero and uid <> p.id and not captured for update;
  if v.uid is null then raise exception 'carta_non_in_palio'; end if;
  update heroes set owner = p.id, origin = 'capture' where id = p_hero and owner = v.uid;
  if not found then raise exception 'carta_non_in_palio'; end if;
  update mp_players set captured = true where code = p_code and uid = v.uid;
  update mp_matches set closed = true where code = p_code;   -- una sola cattura per partita
  delete from trades where hero = p_hero;
  insert into hero_log(hero,from_uid,to_uid,reason) values (p_hero,v.uid,p.id,'capture:'||p_code);
  return get_state() || jsonb_build_object('new', p_hero);
end $$;

-- permessi: solo utenti con accesso possono chiamare le funzioni
revoke all on all functions in schema public from public, anon;
grant execute on function
  public.get_state(), public.migrate_local(jsonb,jsonb), public.save_soft(jsonb,text),
  public.report_match(boolean), public.open_chest(), public.level_reward(int),
  public.forge_legend(int), public.forge_hero(int,text), public.create_hero(jsonb,jsonb),
  public.trade_offer(text), public.trade_cancel(text), public.trade_claim(text),
  public.mp_open(text), public.mp_join(text,text), public.mp_start(text), public.mp_capture(text,text)
to authenticated;
