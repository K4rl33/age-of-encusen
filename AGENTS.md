# Encüsen: Anvil of Heroes — istruzioni per gli agenti

Questo file vale per **tutti** gli agenti che lavorano sul progetto (Codex, Claude e altri). `CLAUDE.md` rimanda qui.
Il gioco si chiama **Encüsen: Anvil of Heroes** (con la **ü**, in maiuscolo ENCÜSEN: deciso da Carlo il 25/12/2026. Senza dieresi restano solo le cose tecniche, da non toccare: indirizzi, `it.encusen.game`, `encusen://auth`, `EncusenApp`, chiavi, cache, nomi dei file. Prima si chiamava "Age of Encusen": il vecchio nome resta solo nel nome del repository, nei percorsi del sito e nel file APK `Age-of-Encusen.apk`, da non rinominare). Gioco di strategia in tempo reale 2.5D ambientato nell'alta Val Camonica (Edolo, Incudine, Monno, Vezza d'Oglio, Vione, Temù, Ponte di Legno).

Carlo sviluppa alternando Claude e Codex: l'**unica fonte di verità è il repository GitHub `K4rl33/age-of-encusen`** (ramo `main`). Niente lavoro importante che resti solo in locale o in una chat.

Rispondi a Carlo **in italiano, in modo breve e semplice**.

## Regole di sessione (sempre)
1. **All'inizio**: `git pull` su `main`. Leggi questo file e la cima di `CHANGELOG.md` per sapere dove si è arrivati.
2. **Durante**: lavora prima sull'**alpha** (vedi canali). Non toccare beta o stabile senza l'ok di Carlo.
3. **Alla fine**: aggiorna `CHANGELOG.md` (voce nuova in cima), fai commit con un messaggio chiaro in italiano.
4. **Push su `main` solo con l'ok esplicito di Carlo** (il sito pubblico si aggiorna da solo dal ramo `main`). Chiedi l'ok prima di spingere, poi spingi a fine sessione: così l'altro agente trova tutto.
5. Se `git pull` dà conflitti o trovi modifiche non tue a metà, fermati e chiedi a Carlo.

## Regole fisse del gioco (non cambiarle senza che Carlo lo chieda)
- **Eroi**: si usano solo dopo **10 vittorie**. Eccezione: il profilo alpha di Carlo (livello `alpha` nella tabella `access`), che ha tutto sbloccato.
- **"Crea il tuo eroe"**: si vede in **tutti i canali, stabile compresa**, come scheda «In arrivo» (`CREA_EROE_ON=false`: toccandola dice solo «presto disponibile"). Non si attiva finché Carlo non lo chiede.
- **Un eroe bloccato non si vede mai**, in nessun punto del gioco (solo sagoma/segnaposto); si mostra solo dopo lo sblocco, cioè **solo vincendo la sua leggenda** (`FG.unl(n)`), **anche se il giocatore ha già la sua carta**. Vale anche per il profilo alpha. In partita gli eroi delle leggende bloccati (IA, multiplayer) usano lo sprite generico della loro arma (`hSpr`).
- **Eroi delle leggende** (Carlo 13/12): si sbloccano **solo** vincendo la loro missione nella Forgia; si usano solo con **sblocco + 10 vittorie**. Non si comprano con la gloria, non escono dagli scrigni, una carta catturata o vecchia non li sblocca.
- **Niente pubblicità e niente acquisti** (tolti dalla 1.3.2).
- **Interfaccia pensata per lo smartphone** (tocco, schermo piccolo, orizzontale), stile **bacheca di legno** e carta.
- **In partita i comandi stanno in basso** (Carlo, 26/12/2026). In verticale in alto stanno solo risorse, x1, pausa, paese ed epoca (testo) e minimappa; in basso una griglia di 8 colonne uguali: guerrieri e inattivi sempre nelle prime due caselle, poi i comandi, edifici o schieramenti in seconda riga, informazioni della selezione sopra la barra. In orizzontale minimappa e simboli sono in basso a destra. Niente altri pulsanti in alto. Variabili: `--tb` fine delle risorse, `--pl`/`--pb` altezza della barra. Codice: `tools/basso.css` + `tools/patch_basso.py`, dopo `patch_rapidi.py`.
- **Tasti della barra per colore** (Carlo, 28/12/2026): costruzione = mattone, ricerca delle risorse = verde bosco, tutto il resto = legno. È legno riverniciato, senza oro né bagliori; il mattone è anche più chiaro del verde, così i gruppi si distinguono pure senza i colori. Un tasto spento ha il disegno sbiadito e la scritta ancora leggibile. Un edificio nuovo (`b:…`) prende il colore da solo. Codice: `tools/colori.css` + `tools/patch_colori.py`, dopo `patch_basso.py`.
- **Truppe** (Carlo, 26/12/2026): atteggiamento Offensivo o Difensivo, Proteggi un edificio, schieramenti ripresi dalla guerra antica vera (fonti in testa a `tools/schieramenti.js`), mai disposizioni inventate. Codice: `tools/schieramenti.js` + `tools/patch_schieramenti.py`, dopo `patch_basso.py`.
- **Grafica 2.5D (assonometria) nitida**. **Mai** immagini dipinte viste dall'alto o sfocate.
- **Mappe generate da terreno vergine** (si parte dal terreno, non da immagini dipinte).
- **Valcamonica bilanciata**: i paesi/giocatori devono partire alla pari (risorse, distanze, accessi).
- **Ogni elemento importante della mappa si seleziona** come un edificio: un tocco lo evidenzia (contorno verde) e apre la sua scheda con nome, a cosa serve e stato (es. obiettivo fatto/attuale/più avanti). Mai elementi importanti solo decorativi.
- **Video sempre in verticale (9:16)**: filmati e trailer, anche le riprese del gioco (deciso da Carlo il 22/12/2026).
- **Ogni grafica nuova segue le "Regole grafiche"** qui sotto.

## Regole grafiche (per ogni grafica nuova, di chiunque)
- **Metodo Mattonella → Volume → Edificio**. Regola fissa per gli edifici e i luoghi sulla mappa. Parti dalle mattonelle reali dell'impronta. Componi un volume 3D di controllo a blocchi per ogni corpo della struttura e ricava da quello l'edificio con proiezione ortografica. Mantieni i lati paralleli ai blocchi, con verticali diritte e scarto massimo di 2° dai 26,565° per basi, gronde e colmi. Mostra a Carlo ogni asset dentro la sua cella, dalla mattonella al volume fino all'edificio con gli spigoli sovrapposti. Segui la [procedura completa](.agents/skills/encusen-mattonella-3d/SKILL.md).
- **Stile identico all'esistente**: non si ridisegna né si reinterpreta ciò che c'è. Stessa palette, saturazione, tratto e dettaglio.
- **Assonometria**: dimetrica 2:1 della griglia (casella 96×48, lati a circa 26,6°), con l'oggetto girato di sbieco come gli edifici (una facciata più in vista dell'altra). Nessuna prospettiva: le linee parallele restano parallele. Mai vista dall'alto, mai sfocato.
- **Scala**: coerente con casa e deposito di `alpha/assets/e1_b.webp` (porte, finestre, botti della stessa grandezza). Tela 192×240 con appoggio (96,184) per 1-2 caselle, 280×300 con appoggio (140,220) per 3 caselle; base sul rombo della sua impronta.
- **Ombre**: disegnate nel PNG, luce da in alto a sinistra, ombra verso destra-basso, marrone quasi nero trasparente al 35-45%, bordi morbidi ma non sfocati, dentro la tela. Le unità no: l'ombra la disegna il gioco. Valori di riferimento dall'alpha 37: colore `rgb(31,19,11)`, 45% al centro (alfa 115), stessa direzione per edifici, luoghi, alberi, rocce e cespugli. Le caselle di `res.webp` e `vres.webp` sono 176×204 (28 px sotto per l'ombra). `tools/prep_ombre.py` è lo script usato (da non rilanciare sugli atlanti già convertiti). Dall'alpha 38 edifici e luoghi hanno anche un'**ombra di contatto** (striscia scura di circa 13 px sotto il bordo inferiore del disegno) e un'**ombra diffusa** (alone largo circa 40 px e leggero, sotto la base) (`tools/prep_contatto.py`, una sola volta per atlante). Su atlanti nuovi degli edifici vanno rifatte tutte e due: 45% e contatto.
- **Niente** oro lucido, bagliori, aloni, "isolette" di terreno sotto gli oggetti, effetto cartolina. Eccezione decisa da Carlo il 13/12/2026: **edifici e luoghi** hanno attorno la loro terra battuta, piatta e sfumata nel trasparente con bordo irregolare (mai un rombo netto o un basamento); regole in `docs/CODEX-TERRENO.md`. Il magenta `#ff00ff` resta puro (colore del giocatore).
- **Interfacce**: legno scuro, ferro opaco e carta, come `ui2_*.webp`; scritte Georgia/serif color carta `#f4e6c8` o oro chiaro `#ffe9b0` con ombra `#3a2410`.
- **File di riferimento**: `alpha/assets/e1_b.webp` (edifici), `e1_u_uomo.webp` (unità), `res.webp`/`vres.webp` (alberi e rocce), `icons.webp` (icone), `ui2_*.webp` (interfacce), `hr_*.webp` (ritratti). Dettagli in `docs/CODEX-GRAFICA.md`.
- **Prima un campione**: un'immagine di confronto in una scena di gioco, accanto a casa e deposito originali, con il rombo della base disegnato sopra. Il lavoro completo solo dopo l'ok di Carlo.

## Canali: ALPHA → BETA → STABILE
Ogni novità va **prima in alpha**. Quando Carlo dice ok passa in **beta** (pochi amici scelti da lui). Quando dice ok di nuovo passa in **stabile** (tutti).

| Canale | Cartella | Indirizzo | Chi | Salvataggi / cache |
|---|---|---|---|---|
| Alpha | `alpha/` | https://k4rl33.github.io/age-of-encusen/alpha/ | solo Carlo | `enca-` / `encusen-alpha-` — app "Encüsen α" |
| Beta | `beta/` | https://k4rl33.github.io/age-of-encusen/beta/ | amici scelti | `encb-` / `encusen-beta-` — app "Encüsen β" |
| Stabile | radice | https://k4rl33.github.io/age-of-encusen/ + APK | tutti | `enc-` / `encusen-v` |

- **Alpha = beta + cose solo-alpha** (profilo online Supabase con `online.js`, multiplayer misto, ecc.). Quando una cosa passa in beta, l'alpha deve restare allineata alla beta più le sue aggiunte.
- La pagina capisce da sola il canale: `CH` = `'alpha'`, `'beta'` o `''`; `BETA` è vero su alpha e beta.
- Solo sull'alpha `online.js` mostra un cancello finché il server non conferma l'account (funzione `channel_ok`, tabella `access`). È solo un cancello lato client: il sito è pubblico. In beta l'accesso è facoltativo e non blocca nessuno (`RIS` in `online.js`); l'accesso con email è spento fuori dall'alpha finché manca un servizio di posta (`MAIL`).

### Stato attuale (14/12/2026, da `version.json`)
- Stabile: **1.8.1** nei file della radice (cache `encusen-v63`) = beta 1.7.3 build 27 generata con `tools/a_stabile.py`, grafica nuova e disegno leggero compresi. Differenze: account spenti (scelta di Carlo, 27/12/2026) e niente riga dettagliata di ogni partita nelle statistiche, finché la Play Console non dichiara «Altre azioni». L'app del Play Store (guscio) la carica dal sito. L'APK di GitHub e `version.json` della radice sono ancora alla **1.7.3** (Android versionCode 17): chi ha quell'APK resta alla 1.7.3 finché non ne esce uno nuovo.
- Beta: **1.7.3 build 27** (`BETA_N=27`), cache sw `encusen-beta-98` = alpha 103 **intera** (Carlo, 27/12/2026: «uguale all'alpha anche la beta»): grafica nuova sempre accesa, chiesa e fede, Resistenza e Bettinzone, con gli account online facoltativi. Si genera con `python tools/alpha_a_beta.py <build> <cache> "<nota>"`: non modificare `beta/index.html` a mano, cambia l'alpha e rilancia.
- Alpha: **1.7.3 build 103** (`BETA_N=103` in `alpha/index.html`), cache sw `encusen-alpha-97`. Chiesa, fede e prete (`tools/fede.js`, `python tools/patch_fede.py`). **Laboratorio della grafica nuova** (Carlo, 27/12/2026): aspetto da foto di un modellino, sempre accesa in alpha e, dalla beta 19, in beta (`NGC`), **senza tasto per tornare a quella di prima** (Carlo, 27/12/2026: «non voglio che ci sia questa cosa»). Il carattere del gioco è Rubik (Google Fonts): nelle prove va lasciato caricare, altrimenti le misure dei testi sono sbagliate. Codice in `tools/grafica/` + `python tools/patch_grafica.py alpha`, dopo gli altri `patch_*.py`, poi `python tools/patch_truppe.py alpha` e **per ultimissimo** `python tools/patch_leggero.py alpha` (vedi sotto, «Disegno leggero»). In `alpha/assets/ng/`: edifici e1..e7, mura m1..m7, ponti p1..p7, strade s1..s7, mezzi dei mercanti c2..c7, persone om-/fa-<nome><epoca> (i Romani e gli eroi senza numero); misure in `tools/grafica/ng.json` e `omini*.json`. I fogli si caricano al primo uso: non aggiungerli tutti alla copia offline. Per questa grafica valgono le regole di Carlo del 26/12 (realismo da foto, 2:1, nitida, leggera, tutto composto dal gioco, mai un'immagine stesa sulla mappa), non lo «stile identico all'esistente» delle Regole grafiche, che resta per la stabile. La partita classica in singolo usa solo la mappa «Alta Valcamonica» (`mapk` `'vg'`, prima «Valle grande»); la vecchia `'vc'` resta per multiplayer, Resistenza, Forgia, salvataggi vecchi e dispositivi senza WebGL2. Tocchi e cantieri in sospeso (`tools/tocchi.js`, `python tools/patch_tocchi.py alpha`). Ponti e guadi casuali (`tools/ponti.js`, `tools/guadi.js`). Mercato, carretto e scambi tra alleati o con i Centri conquistati, modalità «Con un alleato» (`tools/mercato.js`, `python tools/patch_mercato.py alpha`, grafica in `alpha/assets/mercato/`). Trailer della Resistenza solo dal pulsante in Gioca > Resistenza (`alpha/assets/promo/resistenza.mp4`, `RZ.trailer`): all'avvio non parte più (Carlo, 26/12). Barra di scorrimento sottile su PC (`tools/patch_barra_pc.py`). Guscio Android 1.9 (versionCode 19): dopo l'accesso il browser riapre l'app con `encusen://auth`. Usa le funzioni di `server/schema5.sql` (applicato su Supabase il 22/12). Dal 22/12 menu riordinato su telefono (`tools/patch_menu_telefono.py`, stile `<style id="menuTel">` in fondo al file) e targhetta del profilo (`tools/patch_targhetta.py`), solo alpha. Dal 22/12 modalità Resistenza e leggenda di Bettinzone (solo alpha). Dal 14/12 la casella della Forgia è dorata quando l'eroe è usabile (`tools/patch_oro.py`, dal 16/12 anche in beta e stabile). Riparazione: massimo 2 villici col tasto Ripara, poi tornano al lavoro (`tools/patch_riparazione.py`). Barra dei comandi compatta, trascinabile col mouse e con la rotella (`tools/patch_barra.py`, stile `<style id="barra">` in fondo al body). **Mura e porte** (anche in beta): grafica di Codex in `assets/mura/e1/` del canale, codice in `tools/mura.js` (`python tools/patch_mura.py alpha|beta`). Si tracciano trascinando o toccando inizio e fine; la porta si mette toccando un tratto dritto. **Missione del Fabbro molto più difficile**: avamposti cintati con porta cittadina e torri, caserme, ondate che cacciano il prescelto. Il prescelto si ferma se viene colpito. Luoghi della missione che si illuminano. Villico che diventa eroe in partita prima del filmato (`tools/patch_luoghi.py`). Tasto Esplora per le unità (`tools/patch_esplora.py`). Eroe animato delle schede con i piedi sull'ombra. Eroi delle leggende non sbloccati mostrati solo come sagoma. «Crea il tuo eroe» mostrato come «In arrivo» (`CREA_EROE_ON=false`). Grafica della Forgia di Codex (commit 49a0ddb). Filmati del Fabbro facoltativi in `assets/forgia/video/` (`fabbro-intro.mp4` e `fabbro.mp4`).
- Il nome **"Encüsen: Anvil of Heroes"** è già nei testi di alpha e beta; dalla 1.7 anche la stabile (web app «Encüsen: Anvil of Heroes», app Android «Encüsen» dal prossimo guscio).
Aggiorna questa sezione quando cambi una build.

## Struttura del progetto
- `index.html`: tutto il gioco stabile (HTML, CSS, JS in un file). `alpha/index.html` e `beta/index.html` sono le copie dei canali.
- `assets/` (e `alpha/assets/`, `beta/assets/`): atlanti WebP. `b{età}_{giocatore}.webp` edifici, `u_{tipo}_{giocatore}.webp` unità, già ricolorati per 7 giocatori. Coordinate degli sprite nella costante `D` dentro `index.html`.
- `sw.js`, `manifest.webmanifest`, icone, `splash.jpg`: web app installabile (iPhone). Ogni canale ha i suoi.
- `version.json` (uno per canale): letto dall'app per l'avviso di aggiornamento.
- `online.js` (alpha e beta, file uguale): profilo online Supabase (`window.ONL`).
- `peerjs.min.js`: multiplayer peer-to-peer.
- `server/schema*.sql`: tabelle e funzioni Supabase, da applicare in ordine dall'editor SQL. Il gioco non scrive mai nelle tabelle: chiama solo funzioni RPC.
- `android/`: app Android "guscio" (dalla 1.8): WebView che carica il gioco dal sito con copia offline e file interni di riserva; ponte JS `EncusenApp.openUrl/share/version/guscio`. Si compila con `tools/build-play.sh` (target API 36, APK + AAB per il Play Store). Le correzioni al gioco vanno solo sul sito: serve un nuovo APK/AAB solo per cambi all'app Android stessa.
- `privacy/`: informativa privacy (link nella scheda del Play Store). Se cambiano i dati che il gioco manda (es. `STAT`, account), aggiornala.
- `gioca/`: pagina con link unico che riconosce il dispositivo.
- `statistiche/`: numeri anonimi di giocatori e partite (Supabase `stat_cruscotto` e `stat_dispositivi`, in `server/schema6.sql`; chiave di Carlo nel link `#k=`): chi torna dopo 1 e 7 giorni, durata delle partite, minuto ed epoca in cui si lasciano. I dispositivi che hanno aperto l'alpha sono esclusi da soli, gli altri si escludono dalla pagina con «È mio».
- `tools/statistiche.js` + `python tools/patch_statistiche.py <cartella>` (blocco `STATISTICHE`, rilanciabile; prima di `patch_grafica.py`): il gioco manda i dati con `STAT(evento,info)`. Eventi: `avvio`, `inizio`, `ripresa`, `rientro`, `esci`, `fine`. Ogni partita ha una riga sola, aggiornata mentre si gioca: se l'app viene chiusa resta il punto in cui si è smesso. **Ogni modo nuovo di iniziare, lasciare o finire una partita deve chiamare `STAT`**, altrimenti non viene contato (Forgia e Resistenza non contavano mai la fine fino all'alpha 88). Il collegamento caduto con un amico (`rete`) non è un abbandono. Un dato nuovo va scritto anche in `privacy/`.
- `tools/`: `build-apk.sh` (compila e firma l'APK), `prep_*.py` (preparazione grafica), `patch_*.py` (modifiche ripetibili a `index.html`, es. `patch_online.py <cartella> <build> [cache]`).
- `docs/MULTIPLAYER.md`: piano del multiplayer.
- `docs/CODEX-TERRENO.md`: consegna a Codex per rifare gli edifici con la loro terra attorno (campione prima, poi i 7 atlanti e i luoghi della Forgia).
- `docs/CODEX-GRAFICA.md`: consegna a Codex per rifare tutta la grafica nello stile attuale, con le ombre degli edifici disegnate nei PNG (luce da in alto a sinistra).
- `docs/OPUS-FORGIA.md` e `docs/MINIMAX-FORGIA.md`: consegne della Forgia delle Leggende (stato, richieste di grafica a Codex, filmati).

### La Forgia delle Leggende (alpha e beta)
- Missioni in singolo che sbloccano i 7 eroi. Codice in `tools/forgia.js` (blocco `/* FORGIA inizio */…/* FORGIA fine */` dentro `alpha/index.html`). Per modificarlo cambia `tools/forgia.js` e lancia `python tools/patch_forgia.py alpha`: se il blocco esiste lo sostituisce, altrimenti lo inserisce e collega i ganci.
- Il blocco è uguale in `alpha/` e `beta/` (`python tools/patch_forgia.py beta`); la grafica va copiata anche in `beta/assets/forgia/`.
- **Storie a fumetti** (alpha 80, Bettinzone e Fabbro): `fumetto()` e tabella `FUM` in `tools/forgia.js`, tavole e musica in `alpha/assets/forgia/fumetti/`. Hanno la precedenza sui filmati. Regole di Carlo: circa 30 secondi, narratore nei riquadri e battute solo se si capiscono da sole, stile delle schermate del gioco, volto dell'eroe mai prima della vittoria.
- Grafica in `alpha/assets/forgia/` (Codex), caricata solo quando serve, non nell'elenco del sw. Filmati facoltativi in `alpha/assets/forgia/video/<eroe>.mp4` (nomi di `docs/MINIMAX-FORGIA.md`): se mancano parte un finale animato.
- Progressi in `PROF.fg[n]={done,at,best,runs}`. Vincere dà la carta (`PROF.cards[n]`) una sola volta; rigiocare non dà premi, salvo ridare la carta persa per cattura. Per usare l'eroe servono sempre 10 vittorie (tranne il profilo alpha).
- Prove: `__dbg.fg()` espone `dbg.st()` (stato), `dbg.pr()` (luoghi), `dbg.reach()` (luoghi raggiungibili da Incudine), `dbg.reachW()` (raggiungibili abbattendo le porte degli sgherri), `dbg.win()`. Dopo `patch_forgia.py` lancia anche `python tools/patch_luoghi.py <canale>` (luoghi che si illuminano, trasformazione in eroe).
- Mura: blocco `/* MURA inizio */…/* MURA fine */` da `tools/mura.js` (`python tools/patch_mura.py alpha|beta`). Tratto = edificio `wall` di una casella; `b.gate=1` porticina, `2` porta cittadina di 3 caselle. Le porte lasciano passare proprietario e alleati: lo decide `pas()` con `PO`, il giocatore che cerca la strada. Grafica di Astra, una per epoca (Carlo, 26/12: niente mura, porte, strade o ponti disegnati dal codice): foglio `assets/mura/e{N}.webp` (mura, porte, ponti) e materiale `assets/strade/m{N}.webp`, fatti con `python3 tools/prep_astra.py <epoca> <foglio.png|-> <materiale.png|->`; le epoche disegnate stanno in `MURA` (`tools/mura.js`) e `RDA` (`tools/strade.js`). Muro basso e snello, torre integrata nel muro (`twArm`), passaggio delle porticine alto almeno 37 px perché un omino (30-32 px) ci stia intero.
- Da non committare: `out/`, `*.jks`, `*.apk`, `*.keystore`, `_backup-*/` (vedi `.gitignore`).

### Resistenza (alpha e beta)
- Orde dall'Aprica e dal Tonale: missione di Bettinzone (10 ondate) e modalità libera (scheda Gioca). Codice in `tools/resistenza.js` (blocco `/* RESISTENZA inizio */…/* RESISTENZA fine */`, oggetto `RZ`); si applica con `python tools/patch_resistenza.py alpha`, **dopo** `patch_forgia.py`.
- Il nemico è il giocatore 1 senza IA, mosso da `RZ.tick`. Record in `PROF.rz={w,k,t,c}`. Prove: `__dbg.rz().dbg` (`st()`, `launch()`, `horde()`, `rocca()`).

### Strade e piazze (alpha e beta)
- `tools/strade.js` + `python tools/patch_strade.py alpha` (blocco `STRADE`). La strada è uno stato della casella (`rdO` proprietario+1, `rdP` lavoro fatto), non un edificio: si cambia solo con `rdSet`. `rdPlan` traccia il percorso e propone i ponti; `rdOk` dice dove si può. Regola di Carlo (26/12): sul fiume la strada diventa da sola un ponte, mai strade o piazze su acqua e rive.

### Pagina che non si ingrandisce (alpha e beta)
- `tools/schermo.js` + `python tools/patch_schermo.py alpha` (blocco `SCHERMO`). Alcuni telefoni ignorano `user-scalable=no`: lo zoom della PAGINA portava numeri e tasti fuori dallo schermo. Non togliere la regola `*{touch-action:pan-x pan-y}`: su iPhone un riquadro che scorre (`overflow:auto`) non guarda il `touch-action` di `html`, quindi serve su ogni elemento. Non mettere `touch-action:auto` o `pinch-zoom` su elementi nuovi. Lo zoom del gioco sta negli eventi pointer della mappa.
- Con la pagina ingrandita `html` ha la classe `ingr`, le due dita tornano libere e compare `#ingr` («Torna alla misura normale»). Un ricaricamento NON rimette a posto la pagina: l'iPhone ripristina l'ingrandimento. `innerWidth` e `innerHeight` su iPhone si stringono con la pagina ingrandita: il blocco li corregge, usarli pure come sempre.

### Un tocco, un segno solo (alpha e beta)
- `tools/tocchi.js` (`tcFx`, `selRing`) + `python tools/patch_cerchio.py alpha`, dopo `patch_leggero.py`. Regola di Carlo (27/12/2026: «come mai quando clicco un villico fa un doppio cerchio?», «devi lasciare quello verde»): chi è selezionato ha UN cerchio verde, che al tocco parte largo e si stringe. Il lampo a terra è solo per il bersaglio di un ordine, il cerchietto chiaro solo dove non c'è nessun altro segno. Ogni tocco deve comunque vedersi. Un comando nuovo non deve aggiungere cerchi: basta `FL` sul bersaglio o `marker` sul terreno.

### Tracciare e cancellare (alpha e beta)
- `tools/linea.js` + `python tools/patch_linea.py alpha` (blocco `LINEA`, già applicato: rilanciarlo aggiorna solo il blocco). Mura e strade si disegnano a mano libera: `TR` è la linea in attesa, `trOut` dice caselle, ponti e costo, `trBuild` la costruisce. **Niente si paga prima della conferma.** Regola di Carlo (26/12): un tracciato per volta, poi si esce.
- `tools/fili.js` + `python tools/patch_fili.py alpha` (blocco `FILI`, già applicato). Regola di Carlo (27/12): un muro appena ordinato è **solo paletti e fili tesi**, mai un muro a metà (`filiOn`, sotto `FILIF` di lavoro fatto).
- Regola di Carlo (27/12): quello che non è finito si cancella **riprendendo tutto**, con un tocco (`demKind`, `demBack`, `demol`). Un nuovo tipo di cantiere deve rispettarla.

### Ponti (alpha e beta)
- `tools/ponti.js` + `python tools/patch_ponti.py alpha` (blocco `PONTI`). Ponte = edificio `bridge` largo 1 e lungo quanto il fiume: usare sempre `b.w`/`b.h`. `pas()` lascia passare sull'acqua solo dove `brOn(k)`; le unità sul ponte si disegnano con `brXY(u)`.
- **Guadi**: `tools/guadi.js` + `python tools/patch_guadi.py alpha` (blocco `GUADI`; rilanciarlo dopo `patch_vg.py`). Regola di Carlo (24/12): pochi e diversi a ogni partita, così i ponti sono una scelta strategica. Li decide `gFords()` dal seme se `cfg.gv` è 1; ogni nuovo `cfg` di partita normale deve averlo. Senza `gv` (Forgia, Resistenza, salvataggi vecchi) restano quelli fissi. `aiBridge()` = ponti del computer.

### Chiesa, fede e prete (solo alpha)
- `tools/fede.js` + `python tools/patch_fede.py alpha` (blocco `FEDE`, rilanciabile; dopo `patch_statistiche.py`, prima di `patch_grafica.py`). Numeri tutti in cima al blocco: chi prega, velocità, massimo, raggio e costi dei poteri.
- Fede = `p.res.faith`: non è tra le risorse che si raccolgono o si scambiano, quindi i cicli su cibo, legno, oro e pietra non vanno allargati. Stato `pray` degli abitanti (`tgt` = chiesa, `ps` = posto in fila); `u.bless` = fine della benedizione. `fedeOff()` la spegne in Forgia e Resistenza.
- Disegni in `alpha/assets/chiesa/`: `e1..e7.webp` = tre riquadri uguali (finita, cantiere, rovina), misura in `disegni.json`; `icone.webp` = 7 icone da 48 px; `fede.webp` = medaglione. Preti: `om-/fa-prete<epoca>.webp` in `alpha/assets/ng/`, posizioni in `omini-e<epoca>.json` (il romano, `prete`, in `omini.json`). Chi prega: fogli a parte `om-/fa-<uomo|donna><epoca>p.webp`, movimento `prega`.

### Nomi dei villici e dei preti (alpha e beta)
- `tools/nomi.js` + `python tools/patch_nomi.py alpha` (blocco `NOMI`, rilanciabile: aggiorna il blocco e i ganci; dopo `patch_conquista.py` e `patch_rete.py`). Si leggono selezionando la persona. Regole di Carlo (27/12): **tutti nomi in dialetto, nessuno in italiano**, gli stessi in tutte le epoche; niente nomi del sud, inventati o di popoli antichi; mai nomi di eroi. I nomi che ha scritto lui restano come li ha scritti (elenco in cima a `nomi.js`). Una forma in dialetto che non si conosce non si inventa. La lista la decide lui.
- **Preti**: nome della lista degli uomini, con «Don» davanti dal Medioevo in poi (epoca 4); sciamano, sacerdote e flamine hanno solo il nome.
- **Figli**: chi nasce in partita (`spawnFrom`, `nmPadre`) porta anche il nome del padre, un villico uomo vivo del paese: «Maria del Gioanì», «Magartì del Stefen», «dell'» davanti a vocale. Mai più di due nomi. Chi c'è dall'inizio ha un nome solo. Costante, Fausto, Gino e Lino, uguali all'italiano, non vanno mai dopo «del» né dopo «Don» (`NMI`).
- `u.nm` = 1001 + posto nella lista, dato in `addU` e mai cambiato; `u.pd` = nome del padre, stessa numerazione. Viaggiano in fondo a `snapU` (`a[14]`, `a[15]`). Sotto 1000 sono i numeri dell'alpha 98: valgono come «senza nome» e se ne dà uno nuovo. Le liste si allungano **solo in fondo**, altrimenti nelle partite salvate i nomi cambiano. Uomo o donna lo decide `uSet`.
- Scritta della selezione: nome, mestiere (`.rl`), vita e attacco. In verticale, se manca posto, `nmFit` accorcia o toglie il mestiere, poi l'attacco, poi il nome del padre; mai nome e vita.

### Volume di musica ed effetti (alpha e beta)
- `tools/volume.js` + `python tools/patch_volume.py alpha` (blocco `VOLUME`, rilanciabile: poi aggiorna solo il blocco; dopo `patch_voci.py`, `patch_forgia.py` e `patch_resistenza.py`). Cursori in `#volP` (pausa) e `#volM` (Profilo).
- `tools/chiudi.js` + `python tools/patch_chiudi.py alpha` (blocco `CHIUDI`, rilanciabile; dopo `patch_volume.py`, `patch_forgia.py` e `patch_resistenza.py`; modifica anche `tools/forgia.js` e `tools/resistenza.js`). Regola di Carlo (27/12/2026): tutto ciò che compare sopra la mappa durante una missione si chiude con una X facile da toccare (`XCH`, almeno 44 px) e, chiuso, non torna da solo. Un riquadro nuovo si crea con `riq(id,rifai,tocco)`: il testo va in `h.lastChild`, mai in `h.innerHTML` (cancellerebbe la X); da chiuso mostra una targhetta con ciò che serve per giocare.
- Il livello sta in `window.SND`: `vol(k)` / `vol(k,v)` con `k` = `m` (musica) o `e` (effetti) e `v` da 0 a 1, `set(k,sì/no)` spegne e riaccende. `VN` = .7 è il volume di sempre. Salvato in `<prefisso>snd` = `{m,e,vm,ve}`.
- **Ogni file audio o video nuovo** deve passare da `SND.media(el,'m'|'f',base)`, mai da `el.volume`: su iPhone e iPad `el.volume` vale sempre 1 e non si può cambiare. Per chiuderlo piano, `sfuma()` sull'oggetto che rende.

### Voci in dialetto (solo alpha)
- `tools/voci.js` + `python tools/patch_voci.py alpha` (blocco `VOCI`, rilanciabile). Frasi registrate da Carlo il 27/12/2026; le assegnazioni le ha approvate lui: villico toccato, villico che riceve un ordine, soldati che attaccano, prete. Stanno in `tools/voci-elenco.txt` (lettere spiegate in cima a `tools/voci.js`): non cambiarle e non aggiungere voci sintetiche senza chiederglielo.
- `voDi(sel)` va chiamata in ogni punto nuovo dove il giocatore seleziona gente; gli ordini passano già tutti da `issue()` (`voOrd`), gli attacchi spontanei da `setAttack` (`voGrida`). Decidono loro quando tacere (`VOP`, `VOS`, `VOO`, `VOG`). Seguono «Effetti». Solo su questo dispositivo: niente passa nel multiplayer.
- Audio in `alpha/assets/voci/`: `<persona>-<n>.mp3`, dieci persone (`u1`-`u5` uomini, `d1`-`d5` donne; Carlo, 27/12/2026: «cambia solo un po' le intonazioni delle voci e variale», «anche di più se puoi»), `voci.json` elenco, circa 1 MB in tutto. Ogni abitante tiene sempre la sua persona (`voChi`), con la velocità che cambia un poco a ogni frase. Tutte ricavate dalla voce di Carlo: tono, timbro e cadenza stanno in `VOCI` in cima a `tools/prep_voci.py`, che rifà tutto (`taglia`, `voci`, `campione`). La registrazione originale non va nel repository, che è pubblico.
- `patch_voci.py` su un index che ha già il blocco aggiorna **solo il blocco**: se cambiano i ganci o `SND.voce`, ripartire da un index senza `VOCI`.

### Conquista e multiplayer che continua (alpha e beta)
- `tools/conquista.js` (Centro che passa al vincitore, scheda di unità ed edifici altrui, pressione lunga) e `tools/recupero.js` (uscita di un giocatore, cambio di host). Per modificarli cambia quei file e lancia `python tools/patch_conquista.py alpha`: aggiorna i blocchi `CONQUISTA` e `RECUPERO`. I ganci del rientro stanno in `tools/patch_rientro.py`, quelli dell'attesa di chi esce in `tools/patch_aspetta.py`.  L'ingresso a partita iniziata è in `tools/patch_unisciti.py`.  I messaggi grandi vanno sempre spediti con `csend` (mai `c.send`): PeerJS chiude il collegamento oltre 16300 byte. Aumentare `NV` in `recupero.js` quando cambiano istantanea, comandi o regole del multiplayer: a partita iniziata si rientra anche con build diverse se `NV` è uguale.
- **Rilievi** (`tools/grafica/ng.json` + `NGJ` in `alpha/index.html`, disegni in `alpha/assets/vg/ng-atlas.webp`, 2048 di larghezza e mai oltre 4096 di altezza). `vesti()` (in `tools/patch_grafica.py`) sceglie tra i pezzi della stessa famiglia quello usato più lontano (`vario()`); un nome che non c'è nell'atlante viene saltato. Per aggiungerne: nuovo nome nel gruppo e atlante ricomposto intero.
- **Nebbia** (`tools/vg.js`, `ordina()`): i vertici sono (W+1)x(H+1), non W*H. Le file di bordo si allungano verso l'esterno, così il margine resta coperto: provare sempre i quattro lati a mappa coperta.
- **Fumetti delle leggende** (`alpha/assets/forgia/fumetti/`): misure e riquadri sono nella tabella `FUM` di `tools/forgia.js`. Se cambia solo l'immagine, tenere le stesse misure e i riquadri nello stesso posto.
- **Disegno leggero** (`tools/grafica/leggero.js`, `ritmo.js` e `subito.js`, `python tools/patch_leggero.py alpha`, rilanciabile, **l'ultimo di tutti**, dopo `patch_grafica.py`). Sul telefono il terreno nuovo rifatto intero a ogni quadro era il 90% del lavoro. Ora:
  - il terreno con l'erba si disegna una volta in piastrelle da 128 px e a ogni quadro si copia; si muove solo l'acqua. Chi cambia il paesaggio (strada, edificio, albero tagliato, nebbia) deve chiamare `sporca`/`sporcaC` per rifare le piastrelle toccate: `F.gone`, le strade e `ripiedi` lo fanno già.
  - **I personaggi non diventano mai trasparenti** (Carlo, 27/12/2026: «sono le cose che se mai devono diventare trasparenti, non i villici»): si apre piano ciò che hanno davanti, albero, roccia o edificio (`coperti`, `F.apri`, `buca`). Non rimettere il ridisegno trasparente a fine `render()`.
  - Gli appunti del disegno su personaggi ed edifici stanno in `di(e)`, **mai come campi dell'entità**: i salvataggi copiano tutti i campi e un'immagine dentro un'unità li rompe.
  - All'avvio si caricano solo i disegni nuovi (Carlo, 27/12/2026: «quando lancio il gioco è come se la nuova grafica si costruisse su quella vecchia»): la partita si apre quando `quota()` è 1, con un velo «Preparo la partita…» se serve. I disegni di prima restano nella cartella solo per chi non ha WebGL2, si chiedono uno a uno e non stanno nella copia offline.
  - Con `NGON` spenta tutto funziona coi disegni di prima. Dalla 1.8 è accesa anche nella stabile (`tools/a_stabile.py`).
  - **Mentre si disegna `#g` non si scrive su altre tele e non si usa `imageSmoothingQuality` `medium` o `high`** (alpha 102): ogni volta la scheda grafica lascia la tela grande e poi ci torna, e decine di giri per quadro erano quasi tutto il peso del gioco, su telefono e su PC. Una figura molto rimpicciolita si prende da `ridotta(im,r)`; una figura con i buchi passa da `buca`, che la trova già pronta nella tela unica `FO.c` (la compone `fori()`, una volta per quadro, prima di cominciare `#g`).
  - `ritmo.js` (blocco `RITMO`): sugli schermi veloci si disegnano sempre 60-100 quadri al secondo a passo fisso; sui telefoni lenti `QR` abbassa i punti della mappa. Per i punti dello schermo usare sempre `dpr`, mai `devicePixelRatio`. Nelle prove con `?nostat` la risoluzione resta piena (`?nostat&adatta` la libera).
  - **Mai `ctx.filter` sulla mappa** (alpha 103): la sfumatura si rifà a ogni quadro in una tela a parte. Per illuminare qualcosa c'è `illumina`, con l'alone già pronto.
  - **Acqua a strisce** (alpha 103): l'acqua sta in due tele (`QA`) e si rifà una striscia di 128 px per volta; il quadro mescola le due. La calma della corrente è `CALMA` in `tools/grafica/fiume.glsl`: dopo averlo cambiato si rilancia `patch_leggero.py`. `F.leg().acquaDiretta(true)` torna al disegno diretto, solo per le prove.
  - **Persone da un foglio solo** (alpha 103, «FOGLI COMPLETI» in `tools/grafica/omini.js`): un foglio per tipo e squadra con fascia, ombra e cerchi. Una cosa nuova addosso alle persone va composta lì, non aggiunta come disegno in più.
  - Le prove senza scheda grafica (Playwright nel cloud) non mostrano questo peso, perché lì la tela 2D la disegna il processore: per misurare serve un browser con la scheda vera.
- **Strade delle unità un po' per quadro** (`tools/percorsi.js`, blocco `PERCORSI`, `python tools/patch_truppe.py alpha`, rilanciabile, dopo `patch_grafica.py` e `patch_schieramenti.py`, prima di `patch_leggero.py`): al massimo `PCMAX` caselle per quadro. Un ordine a più unità insieme usa `moveG`, che le mette in coda, mai `moveU` in un ciclo; `pcGiro(true)` svuota la coda prima di un salvataggio.
- **Si passa tra le case** (Carlo, 28/12/2026; `tools/passa.js`, blocco `PASSA`, `python tools/patch_passa.py alpha`, rilanciabile, dopo `patch_truppe.py` e prima di `patch_leggero.py`): solo mura, porte e torri chiudono. Il bordo dello spazio di ogni altro edificio lascia passare tutti, un passo dritto alla volta, ma non ci si può fermare: `pas()` dice dove si sta, `psVa(i,j,a,b)` se si passa da una casella a quella accanto (usarla in ogni nuova ricerca a piedi), `psOk` se un'unità può stare dov'è. Un edificio che tocca una difesa, anche d'angolo, lì non fa passare: una casa in un giro di mura lo chiude ancora. Un tipo di edificio nuovo lascia passare da solo; se deve chiudere va aggiunto a `psDif`. Regola cambiata, quindi `NV` 6.
- `tools/vicino.js` + `python tools/patch_vicino.py alpha`, poi `tools/fila.js` + `python tools/patch_fila.py alpha`: chi lavora sta accanto a quello che fa; edifici piazzati di seguito costruiti in fila. Dopo `patch_tocchi.py`, prima di `patch_grafica.py`.
- `tools/rete.js` + `python tools/patch_rete.py <cartella>` (blocco `RETE`, dopo `patch_conquista.py`, prima di `patch_grafica.py`): istantanee a differenze. Un campo nuovo di unità o edificio va aggiunto in fondo a `snapU`/`snapB` e letto in `applySnap`: le differenze si calcolano da sole. Se cresce di continuo (tempi, quantità) va arrotondato, altrimenti parte a ogni giro. Le istantanee si spediscono solo con `snapSend`; effetti, colpi e resti si mandano una volta per ospite.
- Dopo un cambio di host `ME` dell'host **non è più 0**: usare sempre `ME`, mai 0, nel codice del multiplayer. Ogni dato nuovo che serve all'host per simulare va aggiunto all'istantanea (`netSnap`) o al promemoria (`netBack`).

### Come è fatto index.html (ordine nel file)
Costanti e dati (`CIVS`, `UT`, `BT`, `DIFF`, `HERO`, generatore eroi, profilo `PROF` in localStorage) → mappa (`genMap`, `computeTiles`) → entità (`addU`, `addB`) → percorsi (`astar`) → logica (`updU`, `updB`, `useAbility`) → IA (`aiTick`) → disegno (`render`, `drawU`, `drawB`) → minimappa → interfaccia e comandi → partita (`start`, `checkWin`, `loop`) → menu, carte eroe, scambi, aggiornamenti.
Giocatore locale = `ME`. I comandi passano da `issue(cmd)` → `applyCmd(cmd,giocatore)`. `foe(a,b)` decide chi è nemico (squadre).

## Prove (obbligatorie prima del commit)
`window.__dbg` espone: `step(n)` (n tick da 0,05 s), `info()`, `reveal()`, `hero()`, `ab()`, `killAI()`.
Prova sempre con **Playwright headless** sul canale toccato: avvio, una partita simulata, **nessun `pageerror`**.

## Flusso di rilascio
### Nuova build alpha (lavoro normale)
1. Modifica `alpha/index.html` (e `alpha/assets/` se cambia la grafica).
2. Aumenta `BETA_N` in `alpha/index.html` e `build` in `alpha/version.json` (stesso numero), e il numero della cache in `alpha/sw.js`.
3. Prova con Playwright, aggiorna `CHANGELOG.md`, commit. Push solo con ok di Carlo. Avvisa Carlo con il link /alpha/.

### Da alpha a beta (solo con ok di Carlo)
Copia in `beta/` le parti approvate (di solito `index.html`, `sw.js`, assets cambiati). **Non** copiare `manifest.webmanifest` né `version.json`: aggiornali a mano. Lo fa `tools/alpha_a_beta.py`, che copia l'alpha intera: oggi non c'è niente di solo-alpha nel gioco. Aumenta `BETA_N`/`build`/cache della beta.

### Da beta a stabile (solo con ok di Carlo)
1. `python tools/a_stabile.py <versione> <cache>`: genera i file della radice dalla beta e controlla che ci sia ogni file della copia offline. Non tocca `manifest.webmanifest`, icone e `version.json` della radice. La stabile è la beta **completa** (Carlo, 27/12/2026: «La release è la beta che passa in release»), anche con «Crea il tuo eroe – In arrivo». Restano spenti gli account (`--account` per accenderli) e la riga di ogni partita nelle statistiche (`--partite`): prima vanno dichiarati in Play Console, «Sicurezza dei dati».
2. Versione in 4 punti: `APP_VERSION` in `index.html` (radice, beta e alpha), `version.json` della radice (con `apk`), cache `encusen-vN` in `sw.js` (ed elenco file se cambiano gli assets), `versionCode`/`versionName` in `android/AndroidManifest.xml`. Poi beta e alpha ripartono con la versione successiva (beta da `BETA_N=1`).
3. `ENC_KS=... ENC_KS_PASS=... tools/build-apk.sh` → `out/Age-of-Encusen.apk` (usa i file della radice).
4. Commit e push su `main`.
5. Release GitHub `vX.Y` con allegato `Age-of-Encusen.apk` (sempre stesso nome: l'app scarica da `releases/latest/download/Age-of-Encusen.apk`).
6. **Solo dopo** che la release con l'APK esiste, porta `version.json` della radice alla nuova versione (commit separato), altrimenti l'app Android riscarica l'APK vecchio.

**Checklist obbligatoria per ogni release stabile** (Carlo 13/12: «devi ricordarle anche per le prossime release»):
- [ ] La stabile è la beta completa, con «Crea il tuo eroe – In arrivo» visibile (schede Eroi e Forgia).
- [ ] Eroi delle leggende bloccati: sagoma + lucchetto ovunque (Forgia, schede, ritratti, sprite, partita) **anche con un profilo che ha già le carte**; niente «Forgia (10 gloria)»; si usano solo con missione vinta + 10 vittorie.
- [ ] Video delle leggende (intro e vittoria) provati **dentro l'APK** (indirizzo `file://`): il gioco non deve usare solo `fetch` né saltare i video fuori dal sito.
- [ ] APK provato **come app** (installato sopra la versione precedente, stessa firma), non solo il sito.
- [ ] Niente «Genera un eroe tuo»; gli eroi a caso già nel profilo restano nascosti e non si perdono.
- [ ] Contatore statistiche presente nella stabile (`STAT`, canale «stabile»).
- [ ] Un salvataggio della versione precedente si riapre.
- [ ] Dopo la pubblicazione: `/gioca/` scarica la nuova APK e `version.json` della radice è aggiornato.

APK: si compila sul PC di Carlo in WSL (Ubuntu-22.04, strumenti già installati), vedi `tools/build-apk.sh`.

La chiave di firma `key.jks` **non va mai nel repository** (è pubblico). Senza la stessa chiave gli aggiornamenti non si installano sopra le versioni esistenti.

## Profilo online (Supabase)
- Progetto `age-of-encusen` (ref `utbttuexxugelfqkjfjo`). Nel repo c'è solo la chiave pubblica (in `online.js`). **Nessun segreto nel repo.**
- Senza accesso il gioco funziona in locale. Con l'accesso vittorie, gloria, carte ed eroi li decide il server; i codici di scambio diventano `ENC2-…` usa e getta (in locale `ENC1-…`).
- Chi ha livello `alpha` nella tabella `access` ha il profilo speciale (tutto sbloccato, costi saltati).

## Decisioni prese
- Carte eroe: 7 eroi delle leggende (si sbloccano solo vincendo la loro missione). Gli eroi a caso per 25 gloria **non si generano più** (Carlo, 27/12/2026; tolti dall'alpha 95 e dalla beta 19 con `tools/patch_eroi.py`, da portare nella stabile): chi ne ha li conserva nel profilo, ma nascosti (vedi `tools/miei.js`). «Crea il tuo eroe» resta spento, solo «In arrivo».
- Nome del gioco: "Encüsen: Anvil of Heroes" (sostituisce "Age of Encusen", che richiamava un marchio altrui). Per il Play Store servono: account sviluppatore, target API recente, formato AAB, test chiuso.
- Prossimi obiettivi: multiplayer (vedi `docs/MULTIPLAYER.md`), terreno da OpenStreetMap con quote reali.
