# Consegna a Codex · Rifare la grafica di tutto il gioco con le ombre giuste

Richiesta di Carlo (12/12/2026): rifare **esattamente tutta** la grafica del gioco, **interfacce dei menu comprese**, **nello stile di adesso** (non cambiarlo; le interfacce con texture più belle), con l'**ombra sotto ogni edificio disegnata dentro il PNG** quando nasce l'immagine, non aggiunta dal codice. Nello stesso giro: la Forgia (vedi `docs/OPUS-FORGIA.md`, sezione "Da rifare") e fattorie più grandi / case più piccole.

Lavora su `alpha/assets/` (solo alpha). Sorgente originale: pack "Dal Bronzo alla Grande Guerra", convertito con `tools/prep_epoche.py` (gli atlanti del pack sono al doppio della dimensione, lo script li dimezza).

## Regole per tutto
1. **Stile**: lo stesso di adesso. Riferimenti: `alpha/assets/e1_b.webp` (edifici), `e1_u_uomo.webp` (unità), `res.webp` e `vres.webp` (alberi, rocce), `terrain.webp` (terreno), `icons.webp` (icone), `ui2_*.webp` (bacheca in legno e carta). Stessa palette, saturazione, tratto e dettaglio. Niente oro lucido, niente bagliori, niente effetto "illustrazione da gioco mobile".
2. **2.5D assonometrico nitido**, rombo 2:1 (una casella = 96×48 px). Mai visto dall'alto, mai sfocato.
3. **Non spostare nessuna cella e non cambiare la dimensione degli atlanti**: le coordinate sono nella costante `D` in `alpha/index.html` (`D.tiles`, `D.trans`, `D.res`, `D.b1`, `D.u`, `D.icons`, `D.stemmi`). Stesso punto d'appoggio (per gli edifici le ultime due cifre di `D.b1`, es. casa 96,184).
4. **Magenta `#ff00ff`**: dove c'è (bandiere degli edifici, colori delle unità) resta magenta puro, il gioco lo ricolora col colore del giocatore. L'ombra non deve mai essere magenta né mescolarsi col magenta.
5. Sfondo trasparente; niente terreno disegnato sotto gli oggetti (niente isolette di prato o neve).

## Ombre (la novità)
- **Luce unica per tutto il gioco: da in alto a sinistra.** Ombra verso **destra-basso** (è già la direzione delle ombre che disegna il codice per unità e alberi).
- **Edifici (tutte le 7 epoche, tutti gli stati: completo, costruzione, distrutto)**: ombra disegnata nel PNG, appoggiata a terra sul rombo della base e allungata verso destra-basso per circa metà dell'altezza dell'edificio. Colore marrone quasi nero (circa `#0c0904`), trasparenza 35-45 %, bordi morbidi ma non sfocati, nessun alone attorno all'edificio.
- L'ombra **deve stare dentro la cella** (192×240 o 280×300). Se non c'è spazio, rimpicciolisci un po' l'edificio, non la cella.
- **Alberi, rocce, cespugli, miniere d'oro e pietra** (`res.webp`, `vres.webp`, `vmont.webp`): stessa ombra disegnata nel PNG, stessa direzione e trasparenza.
- **Unità ed eroi** (`e*_u_*.webp`, `h_*.webp`): **niente ombra nel PNG**. Il gioco disegna già sotto ogni unità una piccola ombra di contatto che segue l'omino.
- **Terreno** (`terrain.webp`, `vterr.webp`): niente ombre.

## Elenco dei file da rifare
| File | Cosa contiene | Dimensione (non cambiarla) |
|---|---|---|
| `e1_b.webp` … `e7_b.webp` | edifici per epoca: centro villaggio, casa, deposito, fattoria, caserma, torre × completo/costruzione/distrutto | 853×1824 |
| `e1_u_{uomo,donna,guerriero,arciere}.webp` … `e7_…` | unità che camminano e lavorano | 960×624 (uomo, donna), 960×312 (guerriero, arciere) |
| `e1_u_*_i.webp` … `e7_u_*_i.webp` | unità ferme (respiro) | 672×192 |
| `h_<eroe>.webp`, `h_<eroe>_i.webp` | 14 eroi, in movimento e fermi | 1008×192, 672×192 |
| `res.webp` | risorse (alberi, bacche, oro, pietra, piene e quasi finite) | 920×1104 |
| `vres.webp`, `vmont.webp` | alberi e rocce della mappa Valcamonica, montagne | 1108×740, 1536×986 |
| `terrain.webp`, `vterr.webp` | caselle di terreno e transizioni | 1600×1248, 800×524 |
| `icons.webp`, `icone-ep.webp`, `stemmi.webp` | icone e stemmi | 288×288, 360×1296, 528×264 |
| `alpha/assets/forgia/**` | grafica della Forgia: vedi `docs/OPUS-FORGIA.md`, "Da rifare" | come scritto lì |

| `ui2_*.webp` | bacheca in legno e carta dei menu: bacheca, carta, schede, pulsanti, gettoni, tendina, riquadro, separatore (anche le versioni `-on`/`-no`) | come adesso |
| `ui_*.webp` | barra delle risorse, pannello comandi, cornice della minimappa, pulsanti in partita | come adesso |
| `hr_*.webp` | ritratti dei 14 eroi | 256×320 |

**Da non toccare (vanno già bene):** le schermate `menu.jpg`, `splash.jpg` (radice di ogni canale), `splash-v.jpg`, `vittoria*.jpg`, `sconfitta*.jpg`.

### Interfacce dei menu e della partita
- Stesso disegno, stessi colori e stessa disposizione di adesso (legno scuro, carta chiara, chiodi e ferro), ma **texture più belle**: venatura del legno più ricca e nitida, carta con fibra e bordi consumati, ferro battuto opaco. Niente oro lucido, niente plastica, niente bagliori.
- Gli elementi che si allungano (`ui2_carta`, `ui2_puls`, `ui2_scheda`, `ui2_tendina`, `ui2_princ`, `ui2_riquadro`) sono usati come cornici a 9 parti: **i bordi devono restare dello stesso spessore e nella stessa posizione** di adesso, e il centro deve potersi allungare senza che si veda la ripetizione.
- Le versioni `-on` (premuto o scelto) e `-no` (spento) restano riconoscibili come adesso.
- Ombra: gli elementi dell'interfaccia hanno già la loro, non aggiungerne altre.
- Ritratti `hr_*`: stessi personaggi, stessa posa e inquadratura, solo più puliti e coerenti tra loro.

## Fattorie più grandi, case più piccole
In `e1_b.webp` … `e7_b.webp`: la **fattoria** (celle `fattoria--…`, 192×240 a y=914) deve riempire tutto il rombo 2×2, larga circa 185 px (ora 96-122), con campi a righe fino ai bordi, recinto basso e un piccolo capanno. La **casa** (celle `casa--…`, y=306) scende a circa 120-130 px di larghezza (ora 160-175), sulla stessa base.

## Ordine di lavoro consigliato
1. Prima un campione: `e1_b.webp` (epoca 1), `res.webp`, `ui2_carta.webp` e `ui2_puls.webp`, con un'immagine di confronto vecchio/nuovo in una scena di gioco e nel menu. Carlo approva.
2. Poi le altre epoche, unità, risorse, interfacce, ritratti e la Forgia.
3. Consegna sul ramo `codex/encusen-alpha`, stessi percorsi e nomi.

## Dopo la consegna (lo fa Claude, nel codice)
- In `drawShadows` (`alpha/index.html`) l'ombra finta di alberi e risorse va tolta, altrimenti diventa doppia; quella degli edifici è già spenta. Resta solo l'ombra di contatto delle unità.
- Nuove dimensioni dei luoghi della Forgia, gabbia aperta, martello; poi nuova build alpha e prova in partita.
