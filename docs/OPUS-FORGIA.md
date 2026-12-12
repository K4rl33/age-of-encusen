# Consegna a Opus · La Forgia delle Leggende

Carlo affida a Opus l’integrazione completa delle sette missioni locali. Codex ha preparato 42 PNG in `alpha/assets/forgia/` e le indicazioni in [MINIMAX-FORGIA.md](MINIMAX-FORGIA.md). Base alpha 1.6.2 build 28. I video sono da produrre con MiniMax H3 locale. Parti dal commit contenente questa consegna e verifica AGENTS.md e CHANGELOG.md aggiornati prima di intervenire.

## Percorso di gioco

Inizia da Incudine. Nella bacheca riusa ui2_bacheca, ui2_carta e i pulsanti del gioco. Mostra ritratto e storia anche prima dello sblocco. Nascondi lo sprite fino alla vittoria. Usa il sigillo sullo spazio dello sprite e il comando «Vivi la leggenda». Presenta gli obiettivi su pergamena. Il giocatore parte dal paese dell’eroe e sceglie un cittadino qualsiasi. Contrassegnalo con anello e indicatore prescelto. Se muore, offri un nuovo tentativo. Prevedi salvataggio, ripresa e missioni rigiocabili.

Alla vittoria registra lo sblocco una sola volta prima del filmato. Gestisci video assente, salto, riproduzione offline e replay dalla carta. Sovrapponi nome e titolo in gioco. Al ritorno anima il passaggio da forgiare a forgiato con scintille e rivela lo sprite originale. Mantieni i progressi esistenti, le 10 vittorie per usare gli eroi e l’eccezione del profilo alpha. Concorda con Carlo come gestire il costo di 10 gloria, lo scambio, la cattura e l’eventuale sincronizzazione online. Evita premi duplicati nei replay.

## Scenari proposti

Usa il terreno generato dal motore e sovrapponi gli elementi assonometrici. Le copertine servono per la scheda narrativa. Realizza in gioco gli effetti dinamici e le condizioni di missione.

| Paese e file in storie/ | Sequenza |
|---|---|
| Incudine · fabbro.png | Recupera il ferro alla miniera, torna alla forgia e libera i prigionieri dalla gabbia prima dei rinforzi. |
| Edolo · bettinzone.png | Porta lo stendardo alla Rocca di Mu, resisti a tre ondate e fai evacuare il villaggio. |
| Monno · duca.png | Raduna tre gruppi, attraversa la nebbia del Mortirolo e mantieni il presidio. |
| Vezza d’Oglio · stria.png | Salva gli abitanti e attiva tre rune al Sass prima che la piena chiuda i percorsi. |
| Vione · astario.png | Scorta i superstiti, evita le pattuglie, spegni i bracieri e raggiungi il Blés prima dell’alba. |
| Temù · custode.png | Trasporta tre casse, nascondi il vitello e lascia la miniera prima del crollo. |
| Ponte di Legno · ecia.png | Mantieni accesi tre fuochi, recupera il bastone e supera la bufera del Tonale. |

## Risorse disponibili

Ogni nome corrisponde a un PNG singolo. Mantieni le proporzioni originali. Centra le icone e ancora i luoghi alla base. Usa valle.png per la selezione generale.

- **luoghi/** — rocca, forgia, presidio, sass, rifugio, miniera, falo, gabbia, crollo
- **oggetti/** — aquila, ferro, catene, incudine, corno, vessillo, runa, barca, acceso, spento, cassa, vitello, gelo, legna, carrello, chiave
- **interfaccia/** — sigillo, forgiare, forgiato, prescelto, anello, obiettivo, aperto, completato, video
- **storie/** — bettinzone, fabbro, duca, stria, astario, custode, ecia, valle

Carica le risorse quando servono. Verifica leggibilità su smartphone orizzontale, vittoria, sconfitta, salvataggi e replay. Segui AGENTS.md per prove Playwright, build, cache, changelog e commit. Sviluppa in alpha. Il passaggio in beta e il push su main richiedono l’ok di Carlo.

## Stato dell'integrazione (Claude, alpha build 29)

- **Fatto**: bacheca della Forgia nella scheda Eroi (valle.png + 7 medaglioni), scheda della leggenda, sigillo al posto dello sprite, missione completa del **Fabbro Spezzacatene** (miniera → forgia → gabbia, allarme e 8 rinforzi dopo 2:30), prescelto con anello e indicatore, traguardi con nuovo tentativo, salvataggio/ripresa, sblocco una sola volta, filmato o finale animato, animazione forgiare → forgiato.
- **Da fare**: le altre sei missioni (Bettinzone, Duca, Stria, Astario, Custode, Ècia), dopo la prova di Carlo sulla prima.
- **Filmati**: metti gli MP4 in `alpha/assets/forgia/video/` con i nomi di MINIMAX-FORGIA.md (`fabbro.mp4`, …). Il gioco li prende da solo; nome e titolo dell'eroe compaiono negli ultimi 4,5 s.

### Immagini in più che servirebbero a Codex (stesso stile e inquadratura dei PNG esistenti)
1. `luoghi/gabbia-aperta.png`: la stessa gabbia con la porta divelta e le catene a terra (ora uso la gabbia semitrasparente).
2. `oggetti/martello.png`: il martello appena forgiato, da mostrare sopra il prescelto dopo la forgia (ora uso `incudine.png`).
3. Facoltativo, per alleggerire il caricamento su telefono: copie WebP dei PNG (stessa dimensione, qualità 85), se vuoi le preparo io con uno script.

## Da rifare: pacchetto grafico della Forgia nello stile del gioco (richiesta di Carlo, 12/12/2026)
Carlo: le immagini in `alpha/assets/forgia/` "non sono assolutamente integrate" con la grafica già presente. Non si cambia lo stile del gioco: è la Forgia che deve adeguarsi. Copia lo stile dei file di riferimento indicati qui sotto, uno per tipo.

### Regole comuni
- Stesso stile, luce, palette e saturazione degli asset già in gioco. Niente oro lucido, niente bagliori, niente contrasto forte o effetto "illustrazione da gioco mobile".
- 2.5D assonometrico nitido (stessa inquadratura di 2:1 delle case), mai vista dall'alto, mai sfocato.
- Sfondo trasparente, nessun terreno sotto l'oggetto (niente "isolette" di prato, neve o sassi alla base): il terreno lo disegna il gioco.
- Stessi nomi e cartelle di adesso, così il codice non cambia.

### 1. Luoghi (`alpha/assets/forgia/luoghi/*.png`: miniera, forgia, gabbia, presidio, rocca, sass, falo, crollo, rifugio)
- **Riferimento**: gli edifici in `alpha/assets/e1_b.webp` (casa 192×240 a x=2,y=306; deposito a x=2,y=610; caserma 280×300 a x=2,y=1218). Le coordinate di tutte le celle sono nella costante `D.b1` in `alpha/index.html`.
- **Cosa non va**: ogni luogo poggia su un'isola rotonda di prato/neve/sassi che stacca dal terreno; sono più dettagliati e contrastati delle case; la cella è 414-420×407-434, fuori scala.
- **Come rifarli**: tela 192×240 (luoghi piccoli: miniera, gabbia, sass, falo, crollo) o 280×300 (luoghi grandi: forgia, presidio, rocca, rifugio), con il punto d'appoggio al centro della base del rombo (96,184 oppure 140,220, come le case). La base occupa un rombo di 2×2 o 3×3 caselle (192×96 o 288×144 px), come gli edifici. Fondamenta di pietra come la casa, niente terreno attorno.
- In più: `luoghi/gabbia-aperta.png` (la stessa gabbia con la porta divelta).

### 2. Oggetti sopra le unità (`alpha/assets/forgia/oggetti/*.png`)
- **Riferimento**: le icone di `alpha/assets/icons.webp` (griglia 4×4 da 72 px: grano, legna, oro, pietra, ecc.) e quelle delle epoche in `alpha/assets/icone-ep.webp`.
- **Cosa non va**: sono grandi (308-319 px), con bagliori arancioni e riflessi; vicino ai villici sembrano di un altro gioco.
- **Come rifarli**: 144×144 (doppio di 72, si rimpiccioliscono bene), sagoma semplice e leggibile a 40 px, stessi marroni/bronzi smorzati di `icons.webp`, contorno scuro sottile come lì, niente luce che "brilla".
- In più: `oggetti/martello.png` (il martello appena forgiato).

### 3. Interfaccia (`alpha/assets/forgia/interfaccia/*.png`: obiettivo, prescelto, anello, sigillo, forgiare, forgiato, completato, aperto, video)
- **Riferimento**: la bacheca di legno e carta: `alpha/assets/ui2_puls.webp`, `ui2_gettone.webp`, `ui2_carta.webp`, `ui2_riquadro.webp`, `ui2_bacheca.webp`, e le frecce/pausa in `icons.webp`. Scritte: Georgia serif, colore carta `#f4e6c8` o oro chiaro `#ffe9b0`, ombra marrone `#3a2410`.
- **Cosa non va**: medaglioni d'oro lucido saturo (saturazione 0,84 contro 0,67 dei pulsanti del gioco), con bordo metallico spesso: stonano col legno e la carta.
- **Come rifarli**: 144×144, legno scuro e ferro battuto opaco come i bottoni `ui2_*`, l'oro solo come dettaglio (il colore delle icone di `icons.webp`). Il sigillo e i medaglioni devono sembrare gettoni di legno inchiodati alla bacheca. L'anello sotto il prescelto: ellisse piatta 2:1 (come la selezione delle unità), sottile, color oro opaco.

### 4. Storie (`alpha/assets/forgia/storie/*.png`)
- **Riferimento**: i ritratti `alpha/assets/hr_fabbro.webp` (e gli altri `hr_*.webp`, 256×320) e lo sfondo `alpha/assets/menu.jpg`.
- **Cosa non va**: poco, ma `valle.png` è più satura e "cartolina" del menu; le scene sono più scure e arancioni dei ritratti.
- **Come rifarle**: stessa pittura e luce dei ritratti `hr_*` e del menu, colori meno saturi, 438×438 va bene.

### 5. Fattorie più grandi, case più piccole (tutte le epoche)
- **File**: `alpha/assets/e1_b.webp` … `e7_b.webp` (sorgente: pack "Dal Bronzo alla Grande Guerra", convertito con `tools/prep_epoche.py`). Celle `fattoria--completo/costruzione/distrutto` (192×240 a y=914) e `casa--…` (y=306).
- **Ora**: la casa è larga circa 160-175 px e riempie la cella; la fattoria solo 96-122 px, più piccola della casa.
- **Voluto**: la fattoria riempie tutto il rombo 2×2 (circa 185 px di larghezza): campi coltivati a righe fino ai bordi, recinto basso, capanno piccolo in un angolo. La casa scende a circa 120-130 px di larghezza (circa 3/4 di adesso), stessa base.
- Non spostare le celle né cambiare la dimensione degli atlanti; tieni la bandierina magenta (`#ff00ff`), che il gioco ricolora col colore del giocatore. Stesso stile di adesso: si cambiano solo le proporzioni.

### Consegna
Commit sul ramo `codex/encusen-alpha` con i file sostituiti negli stessi percorsi, più un'immagine di confronto (vecchio/nuovo accanto a una casa del gioco). Claude poi controlla in partita e aggiorna il codice (dimensioni di disegno dei luoghi, gabbia aperta, martello).

## Correzioni alla consegna di Codex (alpha 31, 12/12/2026) — NON caricata
Carlo ha bocciato i luoghi della consegna db06a7a: sono incollati sopra il gioco. Due errori, da correggere nei PNG di `alpha/assets/forgia/luoghi/`:

1. **Assonometria sbagliata.** Il gioco usa la dimetrica 2:1 della griglia (casella 96×48, lati a 26,6°), con gli edifici girati di sbieco: una facciata più in vista dell'altra (vedi la casa e il deposito in `alpha/assets/e1_b.webp`, timpano verso sinistra). I luoghi nuovi sono visti esattamente dallo spigolo, con le due facce uguali, più schiacciati (circa 22°) e con un po' di prospettiva (la gabbia ha il bordo alto orizzontale). Rifalli con la stessa vista degli edifici di `e1_b.webp`: stessa inclinazione, stesso lato in vista, nessuna prospettiva (le linee parallele restano parallele).
2. **Scala troppo grande.** Porte, finestre, botti e incudine sono circa una volta e mezza quelli della casa e del deposito. La forgia (258 px di larghezza) è più grande della caserma; miniera e gabbia (173-181 px) sono più grandi delle case. Misure volute, nella stessa tela di adesso e con lo stesso punto d'appoggio:
   - forgia: 2×2, larga 150-165 px come il deposito (tela 192×240, appoggio 96,184);
   - miniera: 2×2, larga circa 140 px;
   - gabbia e gabbia aperta: 1 casella, larghe circa 90 px e alte quanto un omino e mezzo (tela 192×240, appoggio 96,184, base sul rombo 96×48 al centro);
   - presidio, rocca, rifugio: 3×3, larghi come la caserma (circa 245 px, tela 280×300, appoggio 140,220);
   - sass, falò, crollo: 1-2 caselle, mai più grandi di una casa (126 px).
   Porte, finestre e oggetti alla stessa grandezza di quelli della casa e del deposito di `e1_b.webp`.

Prima di consegnare: un'immagine con casa, deposito e caserma originali accanto ai luoghi nuovi, sullo stesso prato, con il rombo della base disegnato sopra.
