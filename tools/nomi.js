/* NOMI inizio — ogni villico nasce con un nome suo, che si legge quando lo si seleziona (Carlo, 27/12/2026). Blocco gestito da tools/patch_nomi.py: modifica tools/nomi.js e rilancia lo script.
   u.nm = numero del nome (epoca di nascita × 100 + posto nella lista + 1): resta lo stesso per tutta la vita, anche cambiando epoca, finisce nei salvataggi e arriva agli ospiti in multiplayer.
   Uomo o donna lo decide uSet, come la figura disegnata. Le liste si allungano solo in fondo (mai oltre 99 nomi), altrimenti nelle partite salvate i nomi cambiano.
   Da dove vengono: Bronzo = nomi inventati sul suono di luoghi e incisioni della valle (di allora non se ne conoscono); Ferro = iscrizioni camune, retiche e leponzie, adattate;
   Romana = lapidi di Cividate, Borno, Bienno e del Bresciano, più nomi latini comuni; dal Medioevo in poi nomi in uso in valle e nel Bresciano. Mai i nomi degli eroi: un eroe bloccato non si deve vedere. */
const NOMI=[
 ['Nadro Cemmo Akar Ambo Arusk Bago Belko Dorko Durno Ennu Esko Garu Ilko Kamu Karno Kemo Krasu Lago Lemno Marku Muno Okro Orsu Palu Rasko Saku Tarno Tello Toruk Tuvo Ulko Urs Vado Vesko Zurlo Brak Taluk Oren',
  'Oglia Luina Zurla Seradina Bedolina Aila Akna Alma Arla Brina Dalla Duria Elva Enna Erna Ila Irda Kaila Kara Leuka Lusna Mela Minka Neva Nira Nola Olla Rasna Runa Sela Silva Suna Tella Tilla Ulma Usna Vela Zaila'],
 ['Sasio Vesuene Vatia Enotima Leimio Penas Selsas Chemalas Alaialas Nemase Velas Velalau Chresio Munta Castrie Esimne Lavise Pitamne Remi Laseke Veltie Felturie Perkusi Reite Klevie Aruse Catiave Enike Catto Caturo Metelo Bitio Esopno Tulano Ketano Siraku Susino Laturo',
  'Kunina Remina Arusna Tarna Felna Caratasna Frima Lasta Cara Lumene Cari Rusia Lasa Esumna Velca Vesuena Essomna Sasia Leima Vatiaua Velauia Tine Velia Keli Pitamna Taurilina Vinutalina Metlaina Enotina Nemasia Castria Lavisa Arusa Munia Klevia Selsina Vinia Sura'],
 ['Ambico Vesbaedo Vesgasso Reburro Samicio Iamuno Sugaso Staio Medilavino Duntro Allecno Secondo Terzio Quarto Quinto Sesto Settimio Primo Celso Rufo Nigellio Zosimo Amaranto Severo Firmo Prisco Valeriano Rufino Marziale Marco Lucio Gaio Tito Montano Massimo Sabino Crescente Silvano',
  'Cobluto Mesavo Ierdia Tertulla Quinziana Quinzia Primula Seconda Terzia Severa Sabina Rufella Restituta Cornelia Valeria Giulia Claudia Marzia Attilia Samicia Ide Igia Flavia Livia Lucilla Priscilla Rustica Saturnina Vitalia Prisca Massima Faustina Aurelia Domizia Procula Urbana Silvana Pompea'],
 ['Bortolo Maffeo Giroldo Lanfranco Oberto Pasino Comincino Zanino Togno Betto Martino Viviano Bonfado Girardo Pagano Ottobono Graziolo Delaido Obizzo Ugone Arrigo Alberico Gherardo Guizzardo Iacopo Tomaso Faustino Giovita Stefano Pecino Tonolo Bonomo Detesalvo Baldovino Rinaldo Ambrogio Simone Guglielmo',
  'Benvegnuda Benvenuta Bona Betta Maffea Pasqua Richelda Imelda Fiordalisa Contessa Flora Agnese Giacoma Caterina Margherita Onesta Bellina Bortola Delaida Ermengarda Gisla Giulitta Guglielma Lucia Marta Oria Palma Pace Allegra Beatrice Berta Donella Orsina Tomasina Viviana Zana Armellina Romana'],
 ['Bortolo Maffeo Ognibene Battista Zuan Marchiò Domenico Menico Martino Giacomo Faustino Giovita Matteo Stefano Gregorio Tomaso Andrea Antonio Togno Cristoforo Baldassarre Gaspare Melchiorre Lorenzo Francesco Pietro Simone Vincenzo Santo Bernardino Girolamo Paolo Filippo Rocco Sebastiano Agostino Carlo Fermo',
  'Menga Domenica Caterina Margherita Orsola Lucia Maddalena Marta Giacomina Bortolomea Maffea Antonia Agnese Apollonia Barbara Cecilia Dorotea Elisabetta Faustina Flaminia Francesca Lucrezia Marietta Marina Monica Paola Pasqua Pierina Polonia Santa Stella Susanna Tomasina Veronica Virginia Zuana Angelica Bona'],
 ['Bortolo Giovanni Battista Martino Giacomo Domenico Antonio Pietro Luigi Giuseppe Angelo Faustino Lorenzo Stefano Andrea Francesco Carlo Cesare Felice Costante Bernardo Vigilio Innocente Gregorio Matteo Tobia Isidoro Clemente Eugenio Paolo Serafino Fedele Modesto Ambrogio Santo Vittorio Geremia Defendente',
  'Maria Caterina Domenica Margherita Lucia Teresa Rosa Angela Giovanna Giuseppa Marta Orsola Antonia Maddalena Annunciata Celeste Carolina Luigia Barbara Bortola Serafina Santina Costanza Apollonia Felicita Filomena Emilia Cecilia Candida Elisabetta Rachele Virginia Paolina Petronilla Marianna Agostina Metilde Brigida'],
 ['Giuseppe Giovanni Luigi Antonio Pietro Angelo Battista Bortolo Martino Giacomo Domenico Francesco Carlo Ernesto Attilio Guido Umberto Vittorio Arturo Achille Cesare Egidio Emilio Enrico Eugenio Felice Fiorino Gino Guglielmo Italo Lino Mario Oreste Primo Silvio Ugo Amedeo Faustino',
  'Maria Rosa Teresa Caterina Angela Giuseppina Lucia Margherita Domenica Ida Emma Elvira Adele Amalia Assunta Bice Clementina Elisa Ersilia Erminia Ester Gemma Giacomina Ines Irene Linda Luigina Marietta Norina Olga Orsolina Pierina Rina Santina Vittoria Zita Adelina Elena']
].map(e=>e.map(l=>l.split(' ')));
const nmLista=(u,e)=>NOMI[Math.max(0,Math.min(NOMI.length-1,e))][uSet(u)==='donna'?1:0];
const nmTesto=u=>{const l=nmLista(u,(u.nm-1)/100|0);return l[(u.nm-1)%100%l.length]||l[0]};
/* dà il nome a chi non ce l'ha: a caso tra quelli dell'epoca di adesso che nessun compaesano vivo porta già. Se sono finiti si usano quelli dei nonni (le epoche prima),
   poi quelli dopo. Chi arriva da un salvataggio di prima lo riceve la prima volta che serve */
function nmDai(u){if(u.type!=='villager')return 0;if(u.nm)return u.nm;
 const p=players[u.ow],q=Math.max(1,Math.min(NOMI.length,p&&p.age||1))-1,usati=new Set();let c=[];
 for(const v of units)if(v!==u&&v.nm&&v.ow===u.ow&&!v.dead)usati.add(nmTesto(v));
 for(const e of NOMI.map((_,n)=>n).sort((a,b)=>(a>q)-(b>q)||Math.abs(a-q)-Math.abs(b-q))){nmLista(u,e).forEach((n,i)=>usati.has(n)||c.push(e*100+i+1));if(c.length)break}
 return u.nm=c[Math.floor(hash(u.id*7+3,u.ow*13+5)*c.length)]||q*100+1}
const nomeV=u=>{nmDai(u);return nmTesto(u)};
/* mestiere nella scritta della selezione. In verticale la scritta sta su una riga e non deve finire sotto la X: se non c'è posto si accorcia il mestiere,
   se ne resta troppo poco si toglie, e per ultimo si toglie l'attacco. Nome e vita restano sempre */
const nmMest=u=>u.type==='villager'?'<small class="rl">'+(u.fgP?'Prescelto':uName(u.type,players[u.ow],uSet(u)))+'</small>':'';
function nmFit(){const r=$('#info .rl');if(!r||innerWidth>innerHeight)return;if(r.scrollWidth>r.clientWidth+1&&r.clientWidth<48)r.style.display='none';
 const v=$('#info').querySelector('small:last-of-type');if(v.getBoundingClientRect().right>$('#info .dx').getBoundingClientRect().left)v.innerHTML=v.innerHTML.split('<br>')[0]}
/* NOMI fine */
