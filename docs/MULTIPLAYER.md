# Multiplayer: piano

Obiettivo del primo passo: 2 persone collegate nello stesso momento, partita ospitata da uno dei due.

## Architettura scelta: host autorevole
- Chi crea la stanza (host) esegue la simulazione completa, come oggi.
- L'ospite manda solo comandi (`move`, `gather`, `build`, `attack`, `train`, `ability`…) e riceve istantanee dello stato (unità, edifici, risorse, proiettili) circa 10 volte al secondo, interpolando le posizioni.
- Oggi il codice assume "giocatore 0 = umano locale" (`ow===0`, `players[0]`, `vis`). Primo lavoro: introdurre `ME` (indice del giocatore locale) e sostituire questi punti; nebbia e selezione devono usare `ME`.
- Le funzioni di comando (`command`, `tryPlace`, pulsanti del pannello) devono passare da un unico punto `issue(cmd)`: in locale lo applica, da ospite lo invia all'host.

## Trasporto (da decidere e provare)
1. WebRTC con PeerJS (broker pubblico gratuito, nessun account): codice stanza = id del peer. Da verificare nel WebView Android e con rete mobile (può servire un server TURN).
2. Firebase Realtime Database o Supabase Realtime: richiede un account dell'autore, più affidabile dietro NAT, abilita anche account e scambi sicuri degli eroi.

## Passi
1. ✅ Refactor `ME` + `issue(cmd)` senza cambiare il gioco in singolo (fatto).
   - `ME` (indice giocatore locale) e `NET={role:'local'|'host'|'guest',send}` dichiarati accanto a `players`.
   - Comandi: `{c:'move'|'stop'|'rally'|'attack'|'gather'|'use'|'place'|'train'|'age'|'unq'|'ability', u:[id unità], b:id edificio, t:bersaglio o tipo, x,y}`. `issue(cmd)` in locale chiama `applyCmd(cmd,ME)`, da ospite usa `NET.send`. L'host eseguirà `applyCmd(cmd,indiceOspite)`: verifica proprietà, costi e coda, e restituisce il messaggio d'errore.
   - Restano legati a `ME` (da gestire nei passi 2-3): avvisi `toast` e statistiche `M` della simulazione, controllo nebbia in `valid` (per l'ospite l'host non lo applica), `heroDefFor` che legge il profilo locale `PROF` (l'ospite dovrà mandare il suo eroe all'avvio).
   - Prova: `__dbg.cmd(cmd[,giocatore])`, `__dbg.ME`.
2. Serializzazione istantanea/applicazione lato ospite.
3. Stanza: crea / entra con codice, scelta paese, avvio.
4. Disconnessioni: pausa e rientro; se cade l'host la partita finisce.
5. Estensione a 3-4 giocatori e squadre.
