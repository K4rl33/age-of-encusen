-- Encusen: Anvil of Heroes: aggiornamento 5 (unione dei progressi di un altro dispositivo, eliminazione dell'account)
-- Da applicare dopo schema4.sql. Si può rilanciare.

-- chiavi delle unioni già fatte: la stessa richiesta mandata due volte (rete caduta) conta una volta sola
alter table public.profiles add column if not exists merges text[] not null default '{}';

-- ---------- progressi fatti su un altro dispositivo prima di collegarlo all'account ----------
-- Si sommano a quelli online. Al massimo 5 dispositivi per account.
create or replace function public.merge_local(p_key text, p_prof jsonb, p_extra jsonb default '{}', p_soft jsonb default null)
returns jsonb language plpgsql security definer set search_path = public as $$
declare p profiles; h jsonb; hid text; k text; leg int[];
begin
  p := _me();
  if p_key is null or p_key !~ '^[A-Za-z0-9_-]{8,40}$' then raise exception 'non_valido'; end if;
  if p_key = any(p.merges) then return get_state(); end if;
  if not p.migrated then raise exception 'non_valido'; end if;
  if cardinality(p.merges) >= 5 then raise exception 'troppe_unioni'; end if;
  if p_soft is not null and pg_column_size(p_soft) > 20000 then raise exception 'troppo_grande'; end if;
  leg := p.legends;
  for k in select jsonb_object_keys(coalesce(p_prof->'cards','{}'::jsonb)) loop
    if k ~ '^[0-6]$' and (p_prof->'cards'->>k) = 'true' and not (k::int = any(leg)) then leg := leg || k::int; end if;
  end loop;
  update profiles set
    wins  = least(wins  + least(greatest(coalesce((p_prof->>'wins')::int,0),0), 5000), 5000),
    glory = least(glory + least(greatest(coalesce((p_prof->>'glory')::int,0),0), 8000), 8000),
    spent = least(spent + least(greatest(coalesce((p_prof->>'spent')::int,0),0), 8000), 8000),
    legends = leg,
    -- i premi dei livelli già raggiunti su quel dispositivo sono già nella sua gloria
    lvl_paid = greatest(lvl_paid, least(greatest(coalesce((p_prof->>'lvl')::int,1),1), 500)),
    soft = coalesce(p_soft, soft),
    merges = merges || p_key, updated_at = now()
  where id = p.id;
  for h in select * from jsonb_array_elements(coalesce(p_prof->'heroes','[]'::jsonb)) limit 200 loop
    hid := h->>'id';
    if hid ~ '^[A-Za-z0-9_-]{1,40}$' and _hero_ok(h, true) then
      insert into heroes(id, owner, data, extra, origin)
      values (hid, p.id, _hero_pick(h), coalesce(p_extra->hid,'{}'::jsonb), 'migrated')
      on conflict do nothing;   -- se la carta è già di qualcuno, resta sua
      if found then insert into hero_log(hero,to_uid,reason) values (hid,p.id,'migrated'); end if;
    end if;
  end loop;
  return get_state();
end $$;

-- ---------- elimina l'account e tutti i suoi dati (subito, non si torna indietro) ----------
create or replace function public.delete_account() returns void
language plpgsql security definer set search_path = public as $$
declare u uuid := auth.uid(); em text;
begin
  if u is null then raise exception 'non_autenticato'; end if;
  select lower(email) into em from auth.users where id = u;
  -- tabelle senza collegamento diretto all'utente
  delete from mp_players where uid = u;
  delete from mp_matches where host = u;
  delete from trades where from_uid = u;
  update hero_log set from_uid = null where from_uid = u;
  update hero_log set to_uid = null where to_uid = u;
  delete from access where email = em and level = 'beta';   -- l'elenco alpha lo gestisce Carlo a mano
  -- profilo ed eroi si cancellano a cascata
  delete from auth.users where id = u;
end $$;

revoke all on function public.merge_local(text,jsonb,jsonb,jsonb), public.delete_account() from public, anon;
grant execute on function public.merge_local(text,jsonb,jsonb,jsonb), public.delete_account() to authenticated;
