# Multiplayer: piano e stato

Obiettivo del primo passo: 2 persone collegate nello stesso momento, partita ospitata da uno dei due.

## Architettura: host autorevole
- Chi crea la stanza (host) esegue la simulazione completa, come in singolo.
- L'ospite manda solo comandi (`issue(cmd)` → `NET.send`) e riceve un'istantanea dello stato 10 volte al secondo (`SNAP_DT`), interpolando le posizioni (`guestTick`). L'ospite non esegue `updU`, `updB`, `aiTick`.
- `ME` = indice del giocatore locale (host 0, ospite 1, computer dal 2). `players[o].remote` = umano collegato (solo sull'host).

## Trasporto: PeerJS (scelto da Carlo il 6/12/2026)
- Libreria in `beta/peerjs.min.js` (1.5.4, MIT), caricata solo quando si apre "Con un amico". Broker pubblico gratuito `0.peerjs.com`, nessun account.
- Id della stanza: `encusen-<codice di 6 caratteri>`. Collegamento WebRTC diretto tra i due dispositivi.
- Limite noto: senza un server TURN alcune reti (soprattutto 4G/5G con NAT stretto) possono non collegarsi. Se succede: aggiungere un TURN gratuito (es. Open Relay) in `peerOpts()`, oppure passare a Firebase.
- Prove: `?peer=host:porta` usa un server PeerJS locale (in test: `ExpressPeerServer` del pacchetto `peer` su 127.0.0.1:9000, Chrome con `--disable-features=LocalNetworkAccessChecks`).

## Messaggi
- ospite→host: `hello {ver,civ,hero,bonus,tok}`, `cmd {c}`, `pause {on}`, `bye`, `ping`.
- host→ospite: `no {m}` (rifiuto: versione diversa, paese già preso, partita piena/iniziata), `wait`, `start {cfg,me}`, `s` (istantanea), `msg {m}` (errore di un comando), `pause {on}`, `bye`, `ping`.
- Istantanea `s`: `n` tempo, `P` giocatori (risorse, epoca, vivo, ricarica eroe, ai), `U` unità (array compatti, vedi `snapU`), `B` edifici (`snapB`), `PJ` proiettili, `RA` risorse parziali, `RG` risorse esaurite (incrementale, `resGone`), `DC` resti nuovi, `FX` effetti nuovi, `M` avvisi per quel giocatore (`say(o,m)`), `full` alla prima/rientro. ~1-2 KB.
- `cfg` = `{seed,mapk,dk,civs,ai,teams}`: host e ospite chiamano `setupMatch(cfg)` e generano la stessa mappa.

## Passi
1. ✅ `ME` + `issue(cmd)`/`applyCmd(cmd,o)` (build 1).
2. ✅ Istantanee host→ospite e applicazione lato ospite (build 5).
3. ✅ Stanza: menu "Con un amico" → Crea partita (codice) / Entra con un codice. Paesi diversi; mappa, difficoltà, avversari li sceglie l'host; modalità "Alleati contro il computer" o "Uno contro l'altro" (con o senza computer). Eroe e premi di livello dell'ospite arrivano nel `hello`.
4. ✅ Disconnessioni: ping ogni 2 s, persa dopo 10 s. Se esce l'ospite l'host va in pausa e può aspettarlo (rientra con lo stesso codice: token in `localStorage`) o farlo giocare al computer. Se esce l'host l'ospite può riprovare; se l'host non c'è più la partita finisce. Pausa condivisa; velocità x2 disattivata in multiplayer.
5. Da fare: 3-4 giocatori e squadre; statistiche di fine partita (`M`) dell'ospite (ora a zero); eventuale TURN.

## Prove fatte (build 5)
- Singolo identico alla build 4 (stessa partita simulata con seme fisso).
- Due Chrome collegati via PeerJS: avvio, comandi dell'ospite (raccolta, addestramento, costruzione), pausa, uscita e rientro dell'ospite, computer al posto dell'ospite, uscita dell'host, vittoria in cooperativa, uno contro l'altro. Nessun errore nella pagina.
