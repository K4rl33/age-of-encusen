# Consegna a Codex · Edifici con la loro terra attorno

Richiesta di Carlo (13/12/2026): gli edifici sembrano ancora "staccati" dal terreno. Vanno rivisti **con la loro terra attorno**, così a integrarsi con la mappa non è solo l'edificio ma anche il suo intorno.

Parti dall'ultimo `main` (alpha 38 o successiva). Leggi prima le "Regole grafiche" di `AGENTS.md`: valgono tutte, tranne il divieto di terreno sotto gli oggetti, che per **edifici e luoghi** è sostituito da questa consegna.

## Cosa NON cambia
- Il disegno degli edifici: stessi edifici, stessa assonometria (dimetrica 2:1, casella 96×48), stessa scala, stessa palette. Niente ridisegni.
- Le caselle e le coordinate degli atlanti (`D.b1` in `alpha/index.html`): tela 280×300 con appoggio (140,220) per il centro villaggio e la caserma, 192×240 con appoggio (96,184) per gli altri. Non spostare nulla.
- Il magenta `#ff00ff` puro delle bandiere.
- Unità, alberi, rocce, terreno, icone, interfacce: non si toccano.

## Cosa va aggiunto: la terra attorno
Sotto e attorno a ogni edificio va dipinta una **chiazza di terra battuta**, come quella che il gioco mette sotto il centro del villaggio.

1. **Materiale**: la stessa terra delle caselle `terra-battuta-01…04` di `alpha/assets/terrain.webp` (stesso colore, stessa grana, stessa nitidezza). Si può aggiungere qualche sasso piccolo, un po' di ghiaia, segni di passaggio davanti alle porte. Niente erba, fiori o neve dipinti: l'edificio può finire su prato, sottobosco, roccia o neve.
2. **Forma**: piatta, a terra, nella stessa assonometria. Segue il rombo dell'impronta dell'edificio (N caselle: mezza larghezza N×48 px, mezza altezza N×24 px, centrato sull'appoggio) ma **non è un rombo netto**: bordo irregolare, più largo davanti alle porte e più stretto dietro.
3. **Bordo**: la terra deve **sfumare nel trasparente** su 20-30 px, con un bordo frastagliato (chiazze, sassolini, terra che si dirada), così si fonde con qualunque terreno ci sia sotto. Mai un bordo netto, mai uno spessore o uno scalino: non deve sembrare un'isoletta o un basamento.
4. **Dentro la tela**: gli ultimi 6 px prima del bordo della casella devono essere del tutto trasparenti. Per gli edifici da 2 caselle il rombo tocca i lati della tela: lì la terra finisce prima.
5. **Stati**: vale per tutte e tre le versioni di ogni edificio (`completo`, `costruzione`, `distrutto`) e per tutte e 7 le epoche (`e1_b.webp` … `e7_b.webp`), con la stessa chiazza per lo stesso edificio, così non "salta" quando l'edificio viene finito o distrutto. Nel cantiere si possono aggiungere assi e pietre a terra; nelle rovine macerie sparse.
6. **Fattoria**: il campo è già terreno. Basta un bordo di terra smossa stretto e irregolare attorno al recinto.
7. **Luoghi della Forgia** (`alpha/assets/forgia/luoghi/*.png`): stessa cosa, stessa terra.

## Ombre (sopra la terra)
Le ombre vanno dipinte sopra la terra, con i valori dell'alpha 38:
- **Ombra proiettata**: verso destra-basso (luce da in alto a sinistra), colore `rgb(31,19,11)`, 45% al centro (alfa 115), bordi morbidi ma non sfocati.
- **Ombra di contatto**: striscia scura e stretta (circa 13 px) dove i muri toccano terra.
- **Ombra diffusa**: alone largo e leggero sotto i muri pieni. Non sotto i campi, gli steccati e i pali sottili.

Gli atlanti dell'alpha 38 hanno già queste ombre fatte da Claude con `tools/prep_ombre.py` e `tools/prep_contatto.py`: usale come riferimento di forza e direzione, ma ridipingile sulla terra nuova. Non rilanciare quegli script sugli atlanti consegnati.

## Prima un campione
Prima di rifare tutto, consegna **un'immagine di confronto** con solo la casa e il centro villaggio dell'epoca 1, messi in una scena di gioco accanto agli originali e provati su quattro terreni: prato, terra battuta, roccia e neve. Carlo deve dare l'ok al campione. Solo dopo si fanno i 7 atlanti e i luoghi.

## Consegna
- Ramo `codex/encusen-alpha`, solo i file grafici (`alpha/assets/e?_b.webp`, `alpha/assets/forgia/luoghi/*.png`) e una riga in `CHANGELOG.md`.
- Non cambiare numeri di build, `sw.js`, `version.json` né il codice: li sistema Claude quando unisce, e copia la grafica anche in `beta/assets/`.
- Se hai lavori non ancora consegnati (case più piccole, fattoria senza casetta), consegnali prima o insieme, dicendolo nel `CHANGELOG.md`.
