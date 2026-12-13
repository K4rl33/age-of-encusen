# Encusen: Anvil of Heroes — cronologia delle modifiche

Voce nuova in cima. Ogni sessione (Claude o Codex) aggiunge una riga con data, canale e cosa è cambiato.
Stato al 13/12/2026: stabile 1.6.2 · beta 1.6.2 build 10 · alpha 1.6.2 build 38.

## 2026-12-13
- Documenti (Claude): `docs/CODEX-TERRENO.md`, consegna a Codex per rifare gli edifici con la loro terra attorno, e relativa eccezione nelle Regole grafiche di `AGENTS.md`.
- Alpha 1.6.2 build 38 (Claude, cache 23) e Beta 1.6.2 build 10 (cache 45): ombra di contatto (stretta e scura) e ombra diffusa (larga e leggera) alla base di edifici (7 epoche) e luoghi della Forgia, perché sembravano staccati dal terreno. Script `tools/prep_contatto.py`. Prove Playwright ok.
- Alpha 1.6.2 build 37 (Claude, cache 22) e Beta 1.6.2 build 9 (cache 44): controllo di tutte le ombre. Edifici delle 7 epoche e luoghi della Forgia: stessa forma, ombra dal 36% al 45% (sull'erba non si vedeva). Alberi, rocce, ceppi di `res.webp` e `vres.webp`: l'ombra piatta verso destra rifatta verso destra-basso come gli edifici; i cespugli di bacche, che non l'avevano, ora ce l'hanno; caselle da 176×176 a 176×204 e coordinate aggiornate in `index.html`. Unità: ombra del gioco al 45% e spostata verso destra-basso. Script `tools/prep_ombre.py`. Le montagne di `vmont.webp` restano senza ombra. Prove Playwright su alpha e beta ok.
- Alpha 1.6.2 build 36 (Claude, cache 21) e Beta 1.6.2 build 8 (cache 43): la scheda Eroi mostra solo i gettoni delle sette leggende più un gettone "+" nascosto che apre Crea il tuo eroe; le carte delle leggende sotto sono nascoste e i loro pulsanti (Forgia con gloria, Usa in partita) passano nella scheda della leggenda. Nella scheda della leggenda lo sprite animato dell'eroe prende il posto del lucchetto e il pulsante Vivi la leggenda è più piccolo e centrato. Mandando un abitante a coltivare, la fattoria si illumina come alberi e rocce. Prove Playwright su alpha e beta ok.

## 2026-12-12
- Beta 1.6.2 build 7 (Claude, ok di Carlo, cache 42): tutto l'alpha 35 tranne il profilo online Supabase. Grafica di Codex (ombre nei PNG, case più piccole, fattorie più grandi, texture dei menu, luoghi della Forgia corretti), luoghi selezionabili, vie d'accesso libere. Prove Playwright sulla beta ok.
- Alpha 1.6.2 build 35 (Claude, cache 20): unione della build 34 di Codex (case 108 px, capanni più piccoli, gabbie 86 px) con la build 34 di Claude (vie d'accesso libere). Prove Playwright ok.
- Alpha 1.6.2 build 34 (Codex, cache 19) — Case da 120 a 108 px e capanni delle fattorie ridotti di circa il 18% nelle sette epoche. Campi e recinto restano larghi 189 px. Gabbia aperta e chiusa da 96 a 86 px.
- Alpha 1.6.2 build 34 (Claude, cache 19): nella missione della Forgia le risorse non chiudono più le vie d'accesso. All'avvio si calcola da Incudine il percorso più breve verso ogni luogo e si tolgono alberi e rocce che lo bloccano (corridoio largo 2); spazio libero più ampio intorno ai luoghi. Controllo `__dbg.fg().dbg.reach()`: 12 avvii su 12 con miniera, forgia e gabbia raggiungibili. Missione completa giocata a piedi: vinta. Nessun errore.
- Alpha 1.6.2 build 33 (Claude, cache 18): nella missione della Forgia i luoghi (forgia, miniera, gabbia) si selezionano con un tocco come gli edifici: contorno verde, scheda con nome, a cosa servono e stato dell'obiettivo (fatto, attuale con avanzamento, più avanti). Con unità selezionate il tocco sul luogo resta un ordine di movimento. Nuovi ganci in `tools/patch_forgia.py` (applicati una volta). Prove Playwright ok, nessun errore.
- Alpha 1.6.2 build 32 (Claude, non caricata): unita la consegna di Codex. Luoghi della Forgia con l'appoggio secondo la tela (192×240 → 96,184; 280×300 → 140,220), forgia su 2×2, gabbia e falò su 1 casella; segnalino della meta sopra il bordo vero del disegno. Tolta dal codice l'ombra finta di alberi e risorse (ora è nei PNG): resta solo quella delle unità. Prove Playwright: missione, allarme/sconfitta, partita normale; nessun errore. Da rivedere con Carlo: la fattoria nuova ha un fienile più grande delle case (disegno diverso dall'originale).
- Alpha 1.6.2 build 32 (Codex, cache 17) — Ombre morbide verso destra e in basso nei sette atlanti degli edifici e nelle risorse di `res.webp` e `vres.webp`. In tutte le epoche fattoria larga 189 px con capanno ingrandito e casa larga 120 px. Texture aggiornate nei 21 file `ui_*` e `ui2_*`. Corretta la proiezione dei dieci luoghi della Forgia. Per Claude, disegnare i PNG a dimensione nativa con ancoraggi (140, 220) e (96, 184) secondo la tela. La forgia misura 164 px e le gabbie circa 96 px. Verificare anche la sovrapposizione con le ombre di contatto delle risorse in `drawShadows`. [Confronto grafico](docs/confronto-alpha-32.png).
- Alpha 1.6.2 build 31 (Claude): codice adattato alla nuova grafica della Forgia. I luoghi si disegnano a grandezza vera come gli edifici (piccoli 2×2, forgia/presidio/rocca/rifugio 3×3 con blocco di terreno 3×3); dopo la liberazione compare `gabbia-aperta.png`; il prescelto porta `martello.png` dopo la forgia. Unite le consegne per Codex (`docs/CODEX-GRAFICA.md`). Prove Playwright: missione completa con salvataggio e ripresa, allarme e sconfitta, partita normale; nessun errore.
- Alpha 1.6.2 build 31 (Codex, cache 16) — Rifatti i 42 PNG della Forgia e aggiunti `luoghi/gabbia-aperta.png` e `oggetti/martello.png`. Nei sette atlanti WebP le case misurano 126 px e le fattorie 185 px nei tre stati. Il pack sorgente era assente, quindi le modifiche sono negli atlanti alpha. [Confronto con la casa originale](docs/forgia-confronto.png). A Claude resta da collegare le due nuove immagini e adattare il disegno dei luoghi agli ancoraggi (96, 184) per 192×240 e (140, 220) per 280×300.
- Beta 1.6.2 build 6 (Claude, ok di Carlo): tutto l'alpha 30 tranne il profilo online Supabase. Quindi Forgia delle Leggende con la missione del Fabbro, computer nella stanza multiplayer, ritocchi dell'interfaccia (UI3) e fix degli abitanti bloccati. Grafica della Forgia copiata in `beta/assets/forgia/`. Cache sw beta 41.
- Alpha 1.6.2 build 30 (Claude): unione della Forgia (sotto, nata come build 29 sul ramo `claude/forgia-alpha`) con il fix degli abitanti bloccati. Cache sw alpha 15.
- Alpha build 29: corretto il bug degli abitanti che si fermavano mentre lavoravano (raccolta, ritorno al deposito, costruzione) senza risultare inattivi. Causa: se l'omino si fermava fuori dal centro della casella giusta, il percorso risultava "già arrivato" ma era troppo lontano per lavorare, e restava fermo per sempre. Ora va al centro della casella; in più, un villico fermo senza lavorare per 8 s torna inattivo. Lo stesso bug c'è anche in beta e stabile (patch ripetibile `tools/patch_omini.py <cartella>`).
- Alpha 1.6.2 build 29 (Claude): **La Forgia delle Leggende**, prima missione giocabile «Il Fabbro Spezzacatene» (Incudine). Bacheca nella scheda Eroi con i 7 medaglioni (immagine `valle.png`), scheda della leggenda con storia, obiettivi e sigillo al posto dello sprite finché non vinci; missione su terreno generato con miniera, forgia e gabbia di Codex, prescelto scelto tra gli abitanti (anello e indicatore), allarme e rinforzi a tempo, traguardi con «Riprova dal traguardo», salvataggio e ripresa, freccia verso la meta. Vittoria: carta regalata una volta (di nuovo solo se persa per cattura), filmato `assets/forgia/video/fabbro.mp4` se c'è, altrimenti finale animato; ritorno con animazione forgiare → forgiato e sprite svelato. Progressi in `PROF.fg` (anche nel profilo online, campo soft). Codice in `tools/forgia.js`, applicato con `tools/patch_forgia.py`. Cache sw alpha 14.
- Alpha 1.6.2 build 29 (Claude): controllo alpha contro beta. La grafica della beta è già tutta in alpha (immagini identiche pixel per pixel, l'alpha ha in più l'interfaccia UI3). Mancava una novità di gioco della beta 1.6.2 build 2: a ogni nuova epoca gli edifici vedono +1 più lontano (anche nei testi dell'epoca e dell'aiuto). Ora c'è anche in alpha.
- Alpha 1.6.2 build 28 (preparazione grafica, nessuna nuova build): 42 PNG per la Forgia delle Leggende in `alpha/assets/forgia/`, consegne in `docs/OPUS-FORGIA.md` e sette prompt da 12 s in `docs/MINIMAX-FORGIA.md`. Missioni da integrare e video da generare.
- Progetto: nome corretto in "Encusen: Anvil of Heroes" in `AGENTS.md`, `CLAUDE.md` e `CHANGELOG.md`.
- Progetto: `AGENTS.md` (istruzioni comuni per Codex e Claude), `CLAUDE.md` rimanda ad `AGENTS.md`, nuovo `CHANGELOG.md`.

## 2026-12-08
- Alpha build 28 + Beta 1.6.2 build 5: nome "Encusen: Anvil of Heroes" in tutti i testi, scritte più in basso, barra di caricamento staccata, bacheche in legno ruvido.
- Alpha build 27 + Beta 1.6.2 build 4: nuova grafica "Anvil of Heroes" con le scritte nello stile di prima, senza ombre degli edifici.
- Ripristino alpha build 25 e beta 1.6.2 build 2 (prima versione della nuova grafica bocciata).
- Beta 1.6.2 build 2: a ogni nuova epoca gli edifici vedono più lontano (+1 per epoca).
- **Stabile 1.6.2**: eroe animato in fondo alla scheda, senza riquadro (anche alpha build 25).
- **Stabile 1.6.1**: eroe animato nella scheda (riposo, cammina, attacco); alpha allineata a tutta la beta 1.6 più profilo online, nuova interfaccia e multiplayer misto.
- **Stabile 1.6**: tutta la beta nella stabile (riparare e spostare edifici, eroi, interfaccia nuova, animazioni da fermi, salvataggi), senza "Crea il tuo eroe"; eroi usabili solo dopo 10 vittorie.
- Beta 1.5.1 build 21: riparare e spostare gli edifici (anche IA, multiplayer e salvataggi).
- **Stabile 1.5.2**: salvataggio della partita in singolo (Salva ed esci, partite salvate con nome).
- Beta build 19–20: salvataggi della partita.
- Pagina `/gioca/`: link unico che riconosce il dispositivo (Android APK, iPhone, PC).
- Alpha build 23: multiplayer misto (giocatori del computer nella stanza, squadre).
- Beta build 17–18: tolte le ombre degli edifici; schermata Eroi dell'alpha.

## 2026-12-07
- Alpha build 17–22: nuovo canale alpha riservato; profilo online (accesso Google o email, progressi e carte sul server); riquadro profilo; schermata di accesso; menu con paesaggio; eroi con volto, nome e descrizione.
- Beta 1.5.1 build 2–16: musica ed effetti; guadi dritti; una sola mappa (Valcamonica); eroi con sprite e ritratti; pausa sopra la mappa sfocata; menu nella bacheca di legno a schede; scheda Multiplayer e Aiuto; interfaccia in legno e carta; "Crea il tuo eroe"; stanza multiplayer con più amici; animazione da fermi; ombre di contatto; cattura degli eroi in multiplayer.
- **Stabile 1.5.1**: le unità ferme respirano e fanno piccoli passi.

## 2026-12-06
- **Stabile 1.5**: 7 epoche dal Bronzo alla Grande Guerra, mappa Valcamonica, multiplayer con un amico (PeerJS).
- Beta 1.5 build 1–5: canale beta `/beta/`, epoche, nuova veste grafica, mappa Valcamonica in assonometria, aggiornamento automatico, multiplayer.
- Progetto completo nel repo: wrapper Android, script di build, documentazione.
- **Stabile 1.4**: eroi generati e scambi.
- **Stabile 1.3.2**: carte eroe in scheda separata, niente acquisti.
- **Stabile 1.3.1**: prima versione nel repository (allora si chiamava "Age of Encusen").
