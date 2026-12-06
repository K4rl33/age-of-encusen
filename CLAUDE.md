# Age of Encusen

Gioco di strategia in tempo reale 2D in assonometria, ambientato nell'alta Val Camonica (Edolo, Incudine, Monno, Vezza d'Oglio, Vione, Temù, Ponte di Legno). Rispondi all'autore in italiano, in modo sintetico.

## Struttura
- `index.html`: tutto il gioco (HTML, CSS, JS in un solo file). È anche il sito pubblicato da GitHub Pages (ramo `main`, cartella radice) su https://k4rl33.github.io/age-of-encusen/
- `assets/`: grafica (atlanti WebP). `b{età}_{giocatore}.webp` edifici, `u_{tipo}_{giocatore}.webp` unità, già ricolorati per 7 giocatori. Le coordinate degli sprite sono nella costante `D` dentro `index.html`.
- `sw.js`, `manifest.webmanifest`, icone: web app installabile (iPhone).
- `version.json`: letto dall'app per l'avviso di aggiornamento.
- `android/`: wrapper Android (WebView + ponte JS `EncusenApp.openUrl/share/version`).
- `tools/build-apk.sh`: compila e firma l'APK. `tools/prep_assets.py`: script usato per generare gli atlanti dal pacchetto grafico originale (percorsi da adattare).
- `docs/MULTIPLAYER.md`: piano del multiplayer, prossimo lavoro.

## Come è fatto index.html (ordine nel file)
Costanti e dati (`CIVS`, `UT`, `BT`, `DIFF`, `HERO`, generatore eroi, profilo `PROF` in localStorage `enc-prof`) → mappa (`genMap`, `computeTiles`) → entità (`addU`, `addB`) → percorsi (`astar`) → logica (`updU`, `updB`, `useAbility`) → IA (`aiTick`) → disegno (`render`, `drawU`, `drawB`) → minimappa → interfaccia e comandi → partita (`start`, `checkWin`, `loop`) → menu, carte eroe, scambi, aggiornamenti.
Giocatore 0 = umano; gli altri sono IA. `foe(a,b)` decide chi è nemico (squadre).

## Prove
`window.__dbg` espone: `step(n)` (n tick da 0,05 s), `info()`, `reveal()`, `hero()`, `ab()`, `killAI()`. Provare sempre con Playwright headless: avvio, una partita simulata, nessun `pageerror`.

## Rilascio di una versione
1. Aggiorna la versione in 4 punti: `APP_VERSION` in `index.html`, `version.json`, nome cache `encusen-vN` in `sw.js` (e l'elenco file se cambiano gli assets), `versionCode`/`versionName` in `android/AndroidManifest.xml`.
2. `ENC_KS=... ENC_KS_PASS=... tools/build-apk.sh` → `out/Age-of-Encusen.apk`.
3. Commit e push su `main` (il sito si aggiorna da solo).
4. Release GitHub `vX.Y` con allegato `Age-of-Encusen.apk` (stesso nome sempre: l'app scarica da `releases/latest/download/Age-of-Encusen.apk`).
La chiave di firma `key.jks` NON va nel repository (è pubblico). Senza la stessa chiave gli aggiornamenti non si installano sopra le versioni esistenti.

## Decisioni prese
- Niente acquisti per ora (rimossi nella 1.3.2). Carte eroe: 7 eroi delle leggende (10 gloria, dopo 10 vittorie) ed eroi generati (25 gloria, dopo 20 vittorie), scambiabili con codice `ENC1-…`.
- Per il Play Store il nome pensato è "Camunorum: conquista la valle" ("Age of" richiama un marchio altrui). Servono: account sviluppatore, target API recente, formato AAB, test chiuso.
- Mappa attuale ricostruita a mano; obiettivo futuro: terreno da OpenStreetMap e quote reali.
