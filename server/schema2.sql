-- Age of Encusen: aggiornamento 2 (profilo speciale, premi di livello, migliorie eroi)
alter table public.profiles add column if not exists admin boolean not null default false;
alter table public.profiles add column if not exists lvl_paid int not null default 1;
alter table public.profiles add column if not exists last_match timestamptz;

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
    lvl_paid = least(greatest(coalesce((p_prof->>'lvl')::int,1),1), 500),
    soft = coalesce(p_prof,'{}'::jsonb) - 'heroes' - 'cards' - 'wins' - 'glory' - 'spent' - 'gone' - 'adm',
    migrated = true, updated_at = now()
  where id = p.id;
  for h in select * from jsonb_array_elements(coalesce(p_prof->'heroes','[]'::jsonb)) limit 200 loop
    hid := h->>'id';
    if hid ~ '^[A-Za-z0-9_-]{1,40}$' and _hero_ok(h, true) then
      insert into heroes(id, owner, data, extra, origin)
      values (hid, p.id, _hero_pick(h), coalesce(p_extra->hid,'{}'::jsonb), 'migrated')
      on conflict do nothing;
      if found then insert into hero_log(hero,to_uid,reason) values (hid,p.id,'migrated'); end if;
    end if;
  end loop;
  return get_state();
end $$;

-- fine partita: al massimo una ogni 2 minuti
create or replace function public.report_match(p_win boolean) returns jsonb
language plpgsql security definer set search_path = public as $$
declare p profiles;
begin
  p := _me();
  if p.last_match is not null and now() - p.last_match < interval '2 minutes' then raise exception 'troppo_presto'; end if;
  if p_win then
    update profiles set wins = wins+1, glory = glory+1, last_win = now(), last_match = now(), updated_at = now() where id = p.id;
  else
    update profiles set losses = losses+1, last_match = now(), updated_at = now() where id = p.id;
  end if;
  return get_state();
end $$;

-- premi in gloria dei livelli: 5 e 8 danno 1, 10 dà 2, oltre il 10 ogni livello dà 1
drop function if exists public.level_reward(int);
create or replace function public.level_reward(p_lvl int) returns jsonb
language plpgsql security definer set search_path = public as $$
declare p profiles; g int := 0; l int; top int;
begin
  p := _me();
  top := least(p_lvl, 3 + p.wins + p.losses);   -- non si sale di livello senza giocare
  if top <= p.lvl_paid then return get_state(); end if;
  for l in p.lvl_paid+1 .. top loop
    g := g + case when l in (5,8) then 1 when l = 10 then 2 when l > 10 then 1 else 0 end;
  end loop;
  update profiles set glory = glory+g, lvl_paid = top, updated_at = now() where id = p.id;
  return get_state();
end $$;

create or replace function public.forge_legend(p_n int) returns jsonb
language plpgsql security definer set search_path = public as $$
declare p profiles;
begin
  p := _me();
  if p_n not between 0 and 6 or p_n = any(p.legends) then raise exception 'non_valido'; end if;
  if not p.admin then
    if p.wins < 10 or p.glory - p.spent < 10 then raise exception 'non_basta'; end if;
    update profiles set spent = spent+10 where id = p.id;
  end if;
  update profiles set legends = legends || p_n, updated_at = now() where id = p.id;
  return get_state();
end $$;

create or replace function public.forge_hero(p_civ int, p_name text) returns jsonb
language plpgsql security definer set search_path = public as $$
declare p profiles; r float := random(); ri int; tr jsonb; t1 int; t2 int; hid text; d jsonb;
begin
  p := _me();
  if p_civ not between 0 and 6 or coalesce(length(trim(p_name)),0) not between 1 and 28 then raise exception 'non_valido'; end if;
  if not p.admin then
    if p.wins < 20 or p.glory - p.spent < 25 then raise exception 'non_basta'; end if;
    update profiles set spent = spent+25, updated_at = now() where id = p.id;
  end if;
  ri := case when r < .55 then 0 when r < .85 then 1 when r < .97 then 2 else 3 end;
  t1 := floor(random()*6)::int; tr := jsonb_build_array(t1);
  if ri = 3 then t2 := (t1 + 1 + floor(random()*5)::int) % 6; tr := tr || to_jsonb(t2); end if;
  hid := 'h' || replace(gen_random_uuid()::text,'-','');
  d := jsonb_build_object('name', trim(p_name), 'civ', p_civ, 'rar', ri, 'wpn', floor(random()*7)::int,
    'pw', floor(random()*7)::int, 'hp', 400 + floor(random()*80)::int, 'atk', 15 + floor(random()*6)::int,
    'spd', round((1.6 + random()*.3)::numeric, 2), 'tr', tr, 'lvl', 1);
  insert into heroes(id, owner, data, origin) values (hid, p.id, d, 'forge');
  insert into hero_log(hero,to_uid,reason) values (hid,p.id,'forge');
  return get_state() || jsonb_build_object('new', hid);
end $$;

-- migliora (5 gloria, fino al livello 5), nuovo tratto (4 gloria), rinomina (gratis)
create or replace function public.hero_upgrade(p_hero text) returns jsonb
language plpgsql security definer set search_path = public as $$
declare p profiles; h heroes;
begin
  p := _me();
  select * into h from heroes where id = p_hero and owner = p.id for update;
  if h.id is null or (h.data->>'lvl')::int >= 5 then raise exception 'non_valido'; end if;
  if not p.admin then
    if p.glory - p.spent < 5 then raise exception 'non_basta'; end if;
    update profiles set spent = spent+5, updated_at = now() where id = p.id;
  end if;
  update heroes set data = jsonb_set(data,'{lvl}',to_jsonb((data->>'lvl')::int+1)) where id = h.id;
  return get_state();
end $$;

create or replace function public.hero_trait(p_hero text) returns jsonb
language plpgsql security definer set search_path = public as $$
declare p profiles; h heroes; nt int; i int := 0;
begin
  p := _me();
  select * into h from heroes where id = p_hero and owner = p.id for update;
  if h.id is null then raise exception 'non_valido'; end if;
  if not p.admin then
    if p.glory - p.spent < 4 then raise exception 'non_basta'; end if;
    update profiles set spent = spent+4, updated_at = now() where id = p.id;
  end if;
  loop
    nt := floor(random()*6)::int; i := i+1;
    exit when not (h.data->'tr') @> to_jsonb(nt) or i > 50;
  end loop;
  update heroes set data = jsonb_set(data,'{tr,0}',to_jsonb(nt)) where id = h.id;
  return get_state() || jsonb_build_object('trait', nt);
end $$;

create or replace function public.hero_rename(p_hero text, p_name text) returns jsonb
language plpgsql security definer set search_path = public as $$
declare p profiles; n text := left(trim(regexp_replace(coalesce(p_name,''),'[[:cntrl:]]','','g')),28);
begin
  p := _me();
  if length(n) < 1 then raise exception 'non_valido'; end if;
  update heroes set data = jsonb_set(data,'{name}',to_jsonb(n)) where id = p_hero and owner = p.id;
  if not found then raise exception 'non_valido'; end if;
  return get_state();
end $$;

revoke all on all functions in schema public from public, anon;
grant execute on function public.level_reward(int), public.hero_upgrade(text), public.hero_trait(text),
  public.hero_rename(text,text), public.migrate_local(jsonb,jsonb), public.report_match(boolean),
  public.forge_legend(int), public.forge_hero(int,text) to authenticated;
