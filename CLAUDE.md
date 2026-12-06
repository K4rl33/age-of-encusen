# Age of Encusen

Gioco di strategia in tempo reale 2D in assonometria, ambientato nell'alta Val Camonica (Edolo, Incudine, Monno, Vezza d'Oglio, Vione, Temù, Ponte di Legno). Rispondi all'autore in italiano, in modo sintetico.

## Struttura
- `index.html`: tutto il gioco (HTML, CSS, JS in un solo file), versione stabile. È anche il sito pubblicato da GitHub Pages (ramo `main`, cartella radice) su https://k4rl33.github.io/age-of-encusen/
- `assets/`: grafica (atlanti WebP). `b{età}_{giocatore}.webp` edifici, `u_{tipo}_{giocatore}.webp` unità, già ricolorati per 7 giocatori. Le coordinate degli sprite sono nella costante `D` dentro `index.html`.
- `sw.js`, `manifest.webmanifest`, icone: web app installabile (iPhone).
- `version.json`: letto dall'app per l'avviso di aggiornamento.
- `android/`: wrapper Android (WebView + ponte JS `EncusenApp.openUrl/share/version`).
- `tools/build-apk.sh`: compila e firma l'APK. `tools/prep_assets.py`: script usato per generare gli atlanti dal pacchetto grafico originale (percorsi da adattare).
- `beta/`: canale beta interno (vedi sotto).
- `docs/MULTIPLAYER.md`: piano del multiplayer, prossimo lavoro.

## Come è fatto index.html (ordine nel file)
Costanti e dati (`CIVS`, `UT`, `BT`, `DIFF`, `HERO`, generatore eroi, profilo `PROF` in localStorage `enc-prof`) → mappa (`genMap`, `computeTiles`) → entità (`addU`, `addB`) → percorsi (`astar`) → logica (`updU`, `updB`, `useAbility`) → IA (`aiTick`) → disegno (`render`, `drawU`, `drawB`) → minimappa → interfaccia e comandi → partita (`start`, `checkWin`, `loop`) → menu, carte eroe, scambi, aggiornamenti.
Giocatore locale = `ME` (oggi sempre 0, l'umano); gli altri sono IA. I comandi del giocatore passano da `issue(cmd)` → `applyCmd(cmd,giocatore)`. `foe(a,b)` decide chi è nemico (squadre).

## Prove
`window.__dbg` espone: `step(n)` (n tick da 0,05 s), `info()`, `reveal()`, `hero()`, `ab()`, `killAI()`. Provare sempre con Playwright headless: avvio, una partita simulata, nessun `pageerror`.

## Due canali: beta interna e versione per gli amici
Regola: ogni modifica va PRIMA nella beta di Carlo; agli amici arriva solo dopo che Carlo l'ha provata e ha detto ok.
- **Stabile (amici)**: file nella radice del repo → https://k4rl33.github.io/age-of-encusen/ + APK in `releases/latest`. Non toccare `index.html`, `sw.js`, `version.json` della radice finché Carlo non approva un rilascio.
- **Beta (Carlo)**: cartella `beta/` → https://k4rl33.github.io/age-of-encusen/beta/ . Copia completa del sito (assets compresi: git non duplica i file identici). Niente APK: si prova nel browser (anche Chrome su Android) o installandola come app dal browser (si chiama "Encusen β").
- Si lavora su `beta/index.html`. La stessa pagina capisce da sola dove gira (`BETA` = percorso contiene `/beta/`):
  - salvataggi con prefisso `encb-` invece di `enc-` (alla prima apertura copia il profilo della stabile, poi restano separati);
  - controllo aggiornamenti su `beta/version.json` (`version` + `build`, confrontato con `APP_VERSION` + `BETA_N`);
  - etichetta rossa "BETA" nel menu e titolo "Encusen BETA".
- `beta/sw.js`: cache con prefisso `encusen-beta-`, cancella solo le proprie cache vecchie (la stabile usa `encusen-v`). La beta ha un suo manifest, quindi un'app installata separata.

### Nuova build beta
1. Modifica `beta/index.html` (e `beta/assets/` se cambia la grafica).
2. Aumenta `BETA_N` in `beta/index.html` e `build` in `beta/version.json` (stesso numero), e il numero della cache in `beta/sw.js`.
3. Prova con Playwright (avvio, partita simulata, nessun `pageerror`), commit e push su `main`. Avvisa Carlo con il link /beta/.

### Rilascio agli amici (solo dopo l'ok di Carlo sulla beta)
1. Copia `beta/index.html`, `beta/sw.js` (ed eventuali assets cambiati) nella radice. NON copiare `beta/manifest.webmanifest` né `beta/version.json`.
2. Versione in 4 punti: `APP_VERSION` in `index.html` (radice e beta), `version.json` della radice (con `apk`), cache `encusen-vN` in `sw.js` (e l'elenco file se cambiano gli assets), `versionCode`/`versionName` in `android/AndroidManifest.xml`. Poi in beta riparti con la versione successiva e `BETA_N=1`.
3. `ENC_KS=... ENC_KS_PASS=... tools/build-apk.sh` → `out/Age-of-Encusen.apk` (usa i file della radice).
4. Commit e push su `main` (il sito si aggiorna da solo).
5. Release GitHub `vX.Y` con allegato `Age-of-Encusen.apk` (stesso nome sempre: l'app scarica da `releases/latest/download/Age-of-Encusen.apk`).
Ordine importante: `version.json` della radice va portato alla nuova versione SOLO dopo che la release con l'APK nuovo esiste, altrimenti l'app Android vede l'aggiornamento e riscarica l'APK vecchio.
La chiave di firma `key.jks` NON va nel repository (è pubblico). Senza la stessa chiave gli aggiornamenti non si installano sopra le versioni esistenti.
Nota: la `sw.js` stabile 1.4 cancella tutte le cache diverse dalla sua quando si aggiorna (anche quella della beta, che si riscarica da sola). Dal prossimo rilascio, copiando `beta/sw.js`, il problema sparisce.

## Decisioni prese
- Niente acquisti per ora (rimossi nella 1.3.2). Carte eroe: 7 eroi delle leggende (10 gloria, dopo 10 vittorie) ed eroi generati (25 gloria, dopo 20 vittorie), scambiabili con codice `ENC1-…`.
- Per il Play Store il nome pensato è "Camunorum: conquista la valle" ("Age of" richiama un marchio altrui). Servono: account sviluppatore, target API recente, formato AAB, test chiuso.
- Mappa attuale ricostruita a mano; obiettivo futuro: terreno da OpenStreetMap e quote reali.
