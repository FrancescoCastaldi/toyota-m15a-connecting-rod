# ANALISI TECNICA: BIELLA DA FONDERIA VS. BIELLA STAMPATA E SOLUZIONI COSTRUTTIVE AVANZATE

**Riferimento discussione CAD3D.it**: [Progetto Biella da fonderia (Thread 64779)](https://www.cad3d.it/forum1/discussione/progetto-biella-da-fonderia.64779/)  
**Applicazione**: Toyota Yaris Mk4 1.5L Dynamic Force (M15A-FKS / M15A-FXE)  
**Approfondimento Ingegneristico**: Tecnologie di formatura del grezzo, angoli di sformo, sovrametalli di lavorazione, taglio dritto vs obliquo e disassamento del manovellismo.

---

## 1. CONFRONTO DIRETTO: FONDERIA (GETTI) VS. FORGIATURA (STAMPAGGIO A CALDO)

Nella progettazione industriale e accademica di una biella, la scelta del processo primario di formatura determina radicalmente la geometria del grezzo, gli spessori minimi e le tolleranze di lavorazione:

| Parametro di Progetto | Biella da Fonderia (Getti in Acciaio / Ghisa GS500/GS700) | Biella Stampata a Caldo (Nostra Scelta: 42CrMo4 Forgiato) |
|---|---|---|
| **Resistenza a Fatica $\sigma_D$** | Bassa / Media ($220 \div 280\text{ MPa}$) a causa di microporosità e inclusioni | **Elevata ($450 \div 580\text{ MPa}$)** grazie all'orientamento continuo delle fibre metalliche |
| **Spessore Minimo Parete ($s$)** | $s \ge 4.5 \div 5.5\text{ mm}$ (per garantire il riempimento del getto ed evitare risucchi) | **$s = 3.2\text{ mm}$** (sezione snella a parità di resistenza, massa ridotta) |
| **Angoli di Sformo ($\alpha$)** | $\alpha = 1.5^\circ \div 3^\circ$ (estrazione da anima in sabbia/conchiglia) | **$\alpha = 3^\circ \div 5^\circ$** (estrazione da stampo in acciaio a caldo) |
| **Raggi di Raccordo Minimi ($R$)** | $R \ge 3 \div 5\text{ mm}$ (evitare punti caldi e concentrazioni di tensioni residue) | **$R12 \div R16\text{ mm}$** (raccordi ampi a curvatura continua fusto-occhi) |
| **Sovrametallo di Lavorazione ($q$)** | $+2.5 \div 4.0\text{ mm}$ su tutte le superfici funzionali da asportare | **$+1.2 \div 1.8\text{ mm}$** (precisione dimensionale del grezzo stampato superiore) |
| **Massa Totale Assieme** | Più elevata ($520 \div 600\text{ g}$) per compensare la minore resistenza specifica | **Molto leggera ($440\text{ g}$)**, ideale per $6600\text{ rpm}$ ad alta efficienza |

---

## 2. PIANO DI SEPARAZIONE DEL CAPPELLO: TAGLIO DRITTO ($90^\circ$) VS. TAGLIO OBLIQUO ($30^\circ \div 45^\circ$)

Nella discussione tecnica di CAD3D e nella letteratura motoristica si affronta spesso la scelta della giunzione del cappello:

1. **Quando si usa il Taglio Obliquo ($30^\circ \div 45^\circ$)**:
   - Viene adottato quando l'ingombro trasversale della testa di biella (con le sedi delle viti) supera il diametro dell'alesaggio del cilindro ($D_{head} > Bore$).
   - Inclinando il piano di taglio, la larghezza proiettata si riduce, consentendo l'estrazione e il montaggio dell'assieme pistone-biella dall'alto attraverso la canna del cilindro.
   - *Svantaggio*: Genera forze di taglio asimmetriche sulle viti e richiede dentature di centraggio fresate ad alta precisione.

2. **Perché per Toyota Yaris Mk4 M15A si adotta il Taglio Dritto ($90^\circ$) con Cracking**:
   - Alesaggio cilindro: $80.5\text{ mm}$.
   - Ingombro trasversale testa con viti M8: $76.0\text{ mm} < 80.5\text{ mm}$.
   - L'assieme biella-pistone passa agevolmente attraverso il cilindro senza bisogno di inclinare il piano.
   - **Vantaggio decisivo**: Permette l'adozione del **Fracture-Splitting (Cracking)** a $90^\circ$, che crea un accoppiamento micrometrico a incastro tridimensionale con rigidezza flessionale massima e zero componenti di scorrimento trasversale.

---

## 3. IL CONCETTO DI "DISASSAMENTO" NELLA TOYOTA YARIS MK4

Nel motore 1.5L Dynamic Force Toyota (M15A-FKS / M15A-FXE), il concetto di disassamento si applica a due livelli fondamentali:

1. **Disassamento del Manovellismo (Crankshaft Offset - Motore *Desaxé*)**:
   - L'asse dell'albero a gomiti è disassato di **$8.0\text{ mm}$** rispetto all'asse dei cilindri verso il lato di espansione.
   - *Effetto fisico*: Durante la fase di combustione (corsa di espansione a massima pressione), l'angolo di inclinazione della biella $\beta$ è notevolmente ridotto rispetto a un motore simmetrico.
   - *Risultato*: La spinta laterale del pistone contro la parete del cilindro si riduce del **$28\%$**, minimizzando gli attriti idrodinamici delle fasce elastiche e l'usura della canna.

2. **Disassamento dello Spinotto nel Pistone (Piston Pin Offset)**:
   - Lo spinotto è traslato di **$0.8\text{ mm}$** verso il lato di spinta maggiore per attenuare il fenomeno del *piston slap* (battito del mantello) durante l'inversione di moto al PMS.
