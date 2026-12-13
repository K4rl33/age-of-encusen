---
name: encusen-mattonella-3d
description: Costruisci o verifica edifici, torri e luoghi della Forgia di Encusen sulla griglia dimetrica 2:1, con modelli a blocchi, verifica degli spigoli e confronto in cella. Esclude ritratti, interfacce e filmati.
---

# Metodo Mattonella → Volume → Edificio

## 1. Mattonella

Leggi `AGENTS.md`, `D.b1`, `BT` e, per la Forgia, `F.drawP` in `alpha/index.html`. Registra posizione, tela, appoggio, stato e impronta prima di intervenire. Disegna le mattonelle effettive del gioco a 96 × 48 px. Il perimetro di N × N caselle ha vertici a ±48N in orizzontale e ±24N in verticale rispetto all'appoggio. La tela trasparente può avere dimensioni diverse dal rombo.

## 2. Volume

Stabilisci gli assi prima di applicare le texture. Usa una camera ortografica fissa e cubi modulari. Un esempio con coordinate di mappa u, v espresse in caselle e quota h in pixel proiettati è `x = ax + 48(u − v)`, `y = ay + 24(u + v) − h`. L'origine è il centro dell'impronta. Mantieni la stessa proiezione per tutto il progetto.

Componi i blocchi di controllo sopra le mattonelle. Separa corpo principale, ali, piani sporgenti, portico, cortile e torre. Usa lo stesso spigolo per le facce adiacenti. Per i tetti modella le falde con il colmo parallelo alla gronda. Mostra due facciate, una più visibile. Conserva dimensioni e aspetto di porte e finestre, col riferimento delle case e dei depositi originali.

## 3. Edificio

Ricava lo sprite dal volume. Applica alle facce i materiali dell'asset originale. Rispetta palette, epoca, dettagli distintivi e bandiera in magenta puro `#ff00ff`. Mantieni l'appoggio al cambio di stato. Usa la terra battuta del gioco sfumata su trasparenza e le ombre native con luce da sinistra in alto. Tieni griglia e blocchi esclusivamente nelle prove.

## 4. Controllo e consegna

- Per **ogni asset** mostra nella stessa riga mattonelle, volume composto, edificio nella cella e sovrapposizione degli spigoli. Per il primo campione mostra anche una scena di gioco con casa e deposito di riferimento. Aspetta l'ok di Carlo prima di estendere il campione.
- Controlla entrambe le direzioni sulla grafica esportata. Misura lo scarto di `atan2(abs(dy), abs(dx))` in gradi rispetto a 26,565°. La tolleranza è ±2° su base, gronde e colmi. Controlla a parte le verticali. Escludi falde, rampe e diagonali strutturali dalla misura dei lati. Verifica le linee del disegno anche quando il modello è corretto.
- Nella tavola finale traccia i segmenti misurati sui pixel e indica i gradi per ciascun asse. Se la terra copre il bordo, misura anche lo strato della struttura prima della composizione e dichiaralo. Distingui sempre i valori osservati dagli angoli teorici del modello. Segnala gli scarti dei riferimenti che Carlo ha chiesto di mantenere intatti.
- Conserva le celle escluse pixel per pixel, inclusi i canali RGB dove alpha è zero. Verifica dimensioni, ritagli e colore squadra dopo aver riletto i file esportati. Prova gli asset nel gioco. Lascia le tavole diagnostiche in `out/confronto/`.
