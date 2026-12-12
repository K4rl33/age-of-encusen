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
