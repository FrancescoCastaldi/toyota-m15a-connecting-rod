# GUIDA TECNICA: COME REALIZZARE UNA TAVOLA QUOTATA PRECISA E COMPLETA SECONDO GLI STANDARD ISO GPS (ISO 128, ISO 129, ISO 1101, ISO 5459)

La messa in tavola (disegno tecnico 2D esecutivo) di un componente critico ad alta sollecitazione come la **biella di un motore a combustione interna (Toyota Yaris Mk4 M15A)** non consiste in una semplice quotatura geometrica a coordinate ($x, y$), ma richiede l'applicazione rigorosa del sistema normativo internazionale **ISO GPS (Geometrical Product Specifications)** per garantire che il pezzo sia producibile in officina, collaudabile su macchina CMM e funzionale al 100%.

---

## 1. QUADRO NORMATIVO DI RIFERIMENTO

| Norma ISO / UNI | Oggetto della Norma | Applicazione Pratica sulla Biella |
|---|---|---|
| **ISO 128** | Principi generali di rappresentazione (viste, sezioni, tipi di linea) | Linee continue grosse (contorni), fini (quote/tratteggio), tratto-punto (assi), tratteggiate (nascosti). |
| **ISO 129-1** | Principi generali di quotatura | Disposizione quote all'esterno, frecce chiuse e piene, quote funzionali e quote teoricamente esatte (TED). |
| **ISO 1101** | Tolleranze Geometriche (GD&T) | Riquadri di controllo (Feature Control Frames) per parallelismo, perpendicolarità, cilindricità e posizione. |
| **ISO 5459** | Sistemi di Riferimento (*Datums*) | Definizione gerarchica della terna di riferimento Datum **[A]**, **[B]**, **[C]**. |
| **ISO 1302 / ISO 21920** | Indicazione dello stato delle superfici (Rugosità $Ra$) | Simboli con triangolo aperto/chiuso per asportazione truciolo ($Ra = 0.4\,\mu\text{m}$, $0.8\,\mu\text{m}$, $1.6\,\mu\text{m}$). |
| **ISO 286-1 / 286-2** | Sistema ISO di tolleranze e accoppiamenti | Scelta campi di tolleranza **H6** per sedi cuscinetti, **h7** per spallamenti, **p6** per piantaggio boccola. |
| **ISO 2768-mK** | Tolleranze generali dimensionali e geometriche | Copertura di tutte le quote libere (m = classe media, K = geometrica). |
| **ISO 7200** | Cartiglio e blocchi d'informazione | Layout riquadro intestazione, materiale, trattamento termico, scala, firma e approvazione. |

---

## 2. LA STRUTTURA DELLA TAVOLA QUOTATA COMPLETA

Una tavola tecnica esecutiva professionale per produzione deve contenere 6 sezioni fondamentali:

```
+-----------------------------------------------------------------------------------------------+
| [ZONA 1] VISTE ORTOGONALI PRINCIPALI (ISO 128 - Metodo E Europeo)                             |
| - Vista Frontale (scala 1:1): Interasse L=145 mm TED, quote occhi, fusto a "I", piano spacco  |
| - Vista Laterale (scala 1:1): Spessori h7 (20.00 mm), facce Datum [A], raccordi               |
|                                                                                               |
| [ZONA 2] SEZIONI E DETTAGLI D'INGRANDIMENTO                                                    |
| - Sezione A-A (scala 2:1): Fusto quotato (H=24.5, B=13.5, s=3.2, t=4.0, r=1.5) con tratteggio |
| - Dettaglio B: Sede boccola piede con fori olio e svasatura                                   |
|                                                                                               |
| [ZONA 3] SISTEMA DEI DATUM (ISO 5459)                                                          |
| - [A] = Faccia piana di spallamento testa (Primary Datum)                                     |
| - [B] = Asse foro testa Ø 44 H6 (Secondary Datum)                                              |
| - [C] = Asse foro piede Ø 22 H6 (Tertiary Datum)                                              |
|                                                                                               |
| [ZONA 4] RIQUADRI GD&T (ISO 1101)                 [ZONA 5] NOTE DI OFFICINA & PROCEDURA CNC  |
| - Parallelismo: // | 0.010 | A | B                - Materiale: 42CrMo4 Bonificato (290-320 HB)|
| - Cilindricità: OO | 0.003                        - Shot Peening: Almen 0.30A, cop. 200%      |
| - Posizione: (X) | Ø 0.02 | A | B                 - Cracking laser + Serraggio Mt=35.2 Nm     |
|                                                                                               |
|                                                   [ZONA 6] CARTIGLIO NORMALIZZATO (ISO 7200)  |
|                                                   - Titolo, Codice, Tolleranze, Firme         |
+-----------------------------------------------------------------------------------------------+
```

---

## 3. REGOLA D'ORO DEL SISTEMA DATUM PER UNA BIELLA (ISO 5459)

Per una biella di motore endotermico, la terna di riferimento funzionale è obbligatoriamente definita come segue:

1. **Datum Primario [A] (Superficie di appoggio laterale rettificata)**:
   - È la faccia laterale della testa di biella.
   - Vincola 3 gradi di libertà (1 traslazione lungo $Z$, 2 rotazioni attorno a $X$ e $Y$).
   - Requisito associato: **Planarità $\le 0.005\text{ mm}$**.
2. **Datum Secondario [B] (Asse del foro di testa $\varnothing 44\text{ mm}$ H6)**:
   - È l'asse della sede del perno di manovella dell'albero a gomiti.
   - Vincola 2 gradi di libertà (traslazioni nel piano $X-Y$).
   - Requisito associato: **Perpendicolarità rispetto ad [A] $\le 0.008\text{ mm}$**.
3. **Datum Terziario [C] (Asse del foro di piede $\varnothing 22\text{ mm}$ H6)**:
   - Vincola l'ultimo grado di libertà rotazionale attorno all'asse $Z$.
   - Requisito associato: **Parallelismo rispetto a [B] entro $0.010\text{ mm}$ su $100\text{ mm}$**.

---

## 4. COME APPLICARE I RIQUADRI DI CONTROLLO GEOMETRICO (GD&T - ISO 1101)

### 4.1 Foro di Testa $\varnothing 44.000^{+0.016}_{0}\text{ mm}$ (Datum [B])
- **Quota con Tolleranza Dimensionale**: `Ø 44.000 H6 (+0.016 / 0)`
- **Rugosità**: $\sqrt{Ra = 0.4\,\mu\text{m}}$
- **Riquadri Geometrici associati**:
  - Cilindricità: `[ Cilindricità | 0.003 ]`
  - Perpendicolarità: `[ ⟂ | Ø 0.008 | A ]`

### 4.2 Foro di Piede $\varnothing 22.000^{+0.013}_{0}\text{ mm}$ (Datum [C])
- **Quota Teoricamente Esatta (TED / Boxed Dimension)** per l'interasse: `[ 145.00 ]` (riquadrata, indica che la posizione teorica nominale è perfetta, e lo scostamento è gestito dal riquadro di posizione).
- **Quota con Tolleranza Dimensionale**: `Ø 22.000 H6 (+0.013 / 0)`
- **Rugosità**: $\sqrt{Ra = 0.4\,\mu\text{m}}$ sul corpo, $\sqrt{Ra = 0.2\,\mu\text{m}}$ sulla boccola in bronzo CuSn8P.
- **Riquadri Geometrici associati**:
  - Tolleranza di Posizione: `[ ⨁ | Ø 0.020 | A | B ]`
  - Parallelismo assi: `[ // | 0.010 | A | B ]`
  - Perpendicolarità: `[ ⟂ | 0.008 | A ]`
  - Cilindricità: `[ Cilindricità | 0.003 ]`

### 4.3 Fori Viti di Biella (2x M8x1.0-6H)
- **Quota Riquadrata Interasse Viti**: `[ 62.00 ]`
- **Riquadro di Posizione combinato**: `[ ⨁ | Ø 0.030 | A | B ]` (applicato ad entrambi i fori).
- **Perpendicolarità sedi lamate delle teste viti**: `[ ⟂ | 0.015 | A ]`.

---

## 5. REGOLE CRITICHE DI QUOTATURA SECONDO ISO 129-1

1. **Evitare quote ridondanti (iperquotatura)**: Una quota deve comparire una sola volta nel disegno. Se una quota deriva dalla somma di altre, deve essere indicata tra parentesi come quota ausiliaria es. `(145.00)`.
2. **Linee di misura e di riferimento**: Devono essere tracciate con linea continua fine (spessore $0.25\text{ mm}$ o $0.18\text{ mm}$) e non devono mai intersecare altre quote o contorni del pezzo se non strettamente inevitabile.
3. **Frecce di terminazione**: Devono essere triangolari, chiuse e annerite, con angolo di apertura di circa $15^\circ \div 30^\circ$.
4. **Quotatura delle sezioni**: La sezione del fusto a doppio T deve sempre riportare il tratteggio inclinato a $45^\circ$ a passo costante (**ANSI31** o ISO tratteggio metalli ferrosi) interrotto in corrispondenza del testo della quota.
