# CAD & FEM Parametric Modeling Guide: Toyota Yaris Mk4 Connecting Rod

Questa cartella contiene le specifiche geometriche, i parametri quotati e gli script per generare il modello CAD 3D e preparare le mesh per l'analisi agli elementi finiti (FEA / FEM).

---

## 1. File Disponibili

- **`parameters.json`**: File JSON contenente tutte le quote geometriche nominali calcolate dalla pipeline analitica.
- **`parameters.csv`**: Tabella CSV con le quote in formato tabellare per importazione automatica (es. SolidWorks Equations, Inventor Parameters, Fusion 360).
- **`freecad_biella_parametric.py`**: Macro Python per l'ambiente open-source FreeCAD.

---

## 2. Quote Geometriche Principali (Toyota M15A 1.5L Dynamic Force)

| Quota | Simbolo | Valore Nominale | Unità |
|---|---|---|---|
| **Interasse biella** | $L$ | $145.0$ | mm |
| **Diametro perno spinotto (piede)** | $d_{se}$ | $20.0$ | mm |
| **Diametro esterno occhio di piede** | $D_{se}$ | $30.0$ | mm |
| **Larghezza boccola piede** | $B_{se}$ | $20.0$ | mm |
| **Diametro perno manovella (testa)** | $d_{be}$ | $44.0$ | mm |
| **Diametro esterno testa biella** | $D_{be}$ | $62.0$ | mm |
| **Larghezza bronzina testa** | $B_{be}$ | $20.0$ | mm |
| **Interasse fori viti cappello** | $i_{viti}$ | $62.0$ | mm |
| **Diametro nominale viti** | $d_{vite}$ | $8.0$ (M8x1.0) | mm |
| **Altezza fusto (sezione a I)** | $H$ | $22.5$ | mm |
| **Larghezza ali fusto** | $B$ | $12.0$ | mm |
| **Spessore anima (web)** | $s$ | $3.0$ | mm |
| **Spessore ali (flange)** | $t$ | $3.8$ | mm |
| **Raggi di raccordo fusto-occhi** | $R_1, R_2$ | $12.0 \div 16.0$ | mm |

---

## 3. Generazione Modello 3D con FreeCAD

Per eseguire lo script in FreeCAD:
1. Avvia **FreeCAD** (versione >= 0.20 o 1.0).
2. Nel menu in alto seleziona `Macro -> Macros...`.
3. Seleziona il file `freecad_biella_parametric.py` e clicca **Execute** (Esegui).
4. Il solido 3D parametrico della biella verrà generato e mostrato nell'albero delle feature.
5. È possibile esportare il solido in formato standard **STEP (.stp)** o **IGES (.igs)** tramite `File -> Export`.

---

## 4. Linee Guida per l'Analisi FEM (Ansys / CalculiX)

1. **Condizione di Carico 1: Massima Combustione (Compressione)**
   - **Forza applicata**: $F_{c,max} = 38.3\text{ kN}$ applicata con distribuzione cosinusoidale sui $120^\circ$ dell'occhio di piede.
   - **Vincolo**: Supporto cilindrico (radial fixed, axial free) sull'occhio di testa (manovella).
   - **Obiettivo**: Valutare le tensioni equivalenti di Von Mises sul fusto ($\sigma_{VM} \le R_{p0.2} / 1.5$) e verificare l'assenza di svergolamento (eigenvalue buckling analysis).

2. **Condizione di Carico 2: Massima Trazione a $n_{max} = 6600\text{ rpm}$ (Inerzia al PMS incrocio)**
   - **Forza applicata**: $F_{t,max} = 15.6\text{ kN}$ di trazione verso il PMS applicata sull'occhio di testa / cappello.
   - **Vincolo**: Supporto fisso sull'occhio di piede (spinotto).
   - **Obiettivo**: Valutare le concentrazioni di sforzo nei raccordi di transizione $K_t$ e la sicurezza a fatica nel punto di minima sezione.
