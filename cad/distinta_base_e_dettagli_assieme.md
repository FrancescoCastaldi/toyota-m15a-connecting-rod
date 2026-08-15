# DISTINTA BASE COMPONENTI E DETTAGLI TECNICI DELL'ASSIEME BIELLA

**Applicazione**: Motore Toyota 1.5L Dynamic Force Inline-3 (Toyota Yaris Mk4 - XP210)  
**Codice Assieme**: `TY-M15A-ASSY-001-REV0`  
**Disegno di Assieme 2D CAD**: [`cad/assieme_biella_con_distinta.dxf`](cad/assieme_biella_con_distinta.dxf)  
**Modello 3D Solido Multi-Corpo**: [`cad/assieme_biella_completo.stl`](cad/assieme_biella_completo.stl)  
**Viewer 3D Interattivo con Vista Esplosa**: [`cad/biella_3d_viewer.html`](cad/biella_3d_viewer.html)  

---

## 1. DISTINTA BASE COMPLETA (BILL OF MATERIALS - BOM)

| Pos. (Pallino) | Denominazione Componente | Codice Parte | Q.tà | Materiale | Processo Produttivo | Massa |
|:---:|---|---|:---:|---|---|:---:|
| **1** | **Corpo Biella** (*Connecting Rod Body*) | `TY-M15A-ROD-001` | 1 | 42CrMo4 Bonificato | Stampaggio a caldo + Shot Peening + CNC | $282.0\text{ g}$ |
| **2** | **Cappello Biella** (*Connecting Rod Cap*) | `TY-M15A-ROD-002` | 1 | 42CrMo4 (Cracked) | Fratturazione guidata (*Fracture-Splitting*) | $102.0\text{ g}$ |
| **3** | **Viti di Biella M8x1.0** (*Cap Bolts*) | `TY-M15A-BLT-003` | 2 | 34CrNiMo6 cl. 12.9 | Formatura a freddo + Rullatura filetti | $18.0\text{ g}$ (tot) |
| **4** | **Semibronzine Testa Biella** (*Bearing Shells*) | `TY-M15A-BRG-004` | 2 | Trimateriale AlSn20 / C10 | Tranciatura da nastro + Calandratura CNC | $24.0\text{ g}$ (tot) |
| **5** | **Boccola Piede Biella** (*Small End Bushing*) | `TY-M15A-BSH-005` | 1 | Bronzo CuSn8P Sinterizzato | Sinterizzazione + Piantaggio criogenico | $14.0\text{ g}$ |
| **TOT** | **MASSA COMPLESSIVA ASSIEME** | - | **7 pz** | - | - | **$440.0 \pm 1.0\text{ g}$** |

---

## 2. DETTAGLIO COSTRUTTIVO DEI SINGOLI COMPONENTI

### Pos. 1: Corpo Biella (`TY-M15A-ROD-001`)
- **Fusto a doppio T ("I-beam")**: Ottimizzato con $H = 24.5\text{ mm}$, $B = 13.5\text{ mm}$, $s = 3.2\text{ mm}$, $t = 4.0\text{ mm}$, raccordi interni $r = 1.5\text{ mm}$.
- **Sede Occhio di Piede**: Diametro interno $\varnothing 25.000^{+0.015}_{0}\text{ mm}$ per piantaggio con interferenza della boccola in bronzo sinterizzato.
- **Risalto di Bilanciamento Superiore**: Spessore $+4.5\text{ mm}$ sul colmo del piede di biella per consentire la calibrazione dinamica delle masse alterne mediante fresatura di asportazione in fase di bilanciamento finale.
- **Foro di Lubrificazione**: Foro a gocciolamento $\varnothing 3.0\text{ mm}$ con svasatura ad imbuto a $90^\circ$ sul colmo del piede per raccogliere l'olio nebulizzato dal cielo del pistone.
- **Semi-sede Occhio di Testa**: Diametro $\varnothing 47.000^{+0.016}_{0}\text{ mm}$ (sede per bronzine con spessore $1.50\text{ mm}$).
- **Fori Filettati Viti**: 2 fori ciechi maschiati M8x1.0-6H su interasse $62.00 \pm 0.03\text{ mm}$.

### Pos. 2: Cappello di Biella (`TY-M15A-ROD-002`)
- **Tecnologia di Separazione**: Ottenuto direttamente dal pezzo forgiato mediante **fratturazione idraulica controllata (Fracture-Splitting / Cracking)** dopo intaglio laser a V profondo $0.4\text{ mm}$. La superficie di frattura micro-rugosa 3D garantisce l'assoluta indeformabilità e l'azzeramento dei giochi di scorrimento laterale senza necessità di spine di centraggio aggiuntive.
- **Sedi Lamate Viti**: Svasature cilindriche $\varnothing 14.0\text{ mm}$ con planarità della superficie di battuta della testa vite $\le 0.01\text{ mm}$.
- **Risalto di Bilanciamento Inferiore**: Risalto rettangolare $24 \times 4.5\text{ mm}$ sul fondello inferiore per la calibrazione della massa rotante.

### Pos. 3: Viti di Biella ad Alta Resistenza M8x1.0 (`TY-M15A-BLT-003`)
- **Testa**: Poligonale flangiata a 12 punte (o Torx maschio E10/E12) per garantire l'applicazione di coppie elevate con ridotto ingombro radiale.
- **Gambo Scaricato (Waisted Stretch Shank)**: Diametro ridotto $\varnothing 6.8\text{ mm}$ (inferiore al nocciolo del filetto) lungo la zona libera tra testa e madrevite per incrementare la cedevolezza elastica $\lambda_v$, riducendo del $40\%$ l'escursione di tensione alternata a fatica indotta dai carichi d'inerzia a $6600\text{ rpm}$.
- **Precarico di Progetto**: $F_0 = 27.52\text{ kN}$ con coppia nominale $M_t = 35.2\text{ Nm}$.

### Pos. 4: Semibronzine di Testa (`TY-M15A-BRG-004`)
- **Struttura Multistrato**:
  1. Guscio portante in acciaio $C10$ (spessore $1.0\text{ mm}$).
  2. Strato intermedio antifrizione in bronzo sinterizzato (CuPb24Sn / AlSn20, spessore $0.45\text{ mm}$).
  3. Riporto superficiale elettrodepositato di rodaggio a basso attrito (Flash layer, spessore $0.05\text{ mm}$).
- **Diametri**: Diametro esterno $\varnothing 47.0\text{ mm}$, diametro interno finito $\varnothing 44.0\text{ mm}$ (gioco diametrale sul perno manovella $0.030 \div 0.055\text{ mm}$).
- **Tacca di Posizionamento (Locating Tang)**: Intaglio ricavato sul bordo per evitare rotazioni e scorrimenti assiali.

### Pos. 5: Boccola Piede di Biella (`TY-M15A-BSH-005`)
- **Materiale**: Bronzo CuSn8P ad elevata resistenza all'usura e al grippaggio.
- **Accoppiamento**: Diametro esterno $\varnothing 25.0\text{ mm}$ piantato con interferenza p6/H7; diametro interno finito per alesatura $\varnothing 22.000^{+0.013}_{0}\text{ mm}$ (accoppiamento con spinotto flottante).
- **Canalizzazioni Olio**: 2 fori radiali $\varnothing 3.0\text{ mm}$ allineati con i condotti del corpo biella e scanalatura elicoidale interna per distribuzione uniforme del film d'olio.

---

## 3. FILE CAD 3D E 2D AGGIORNATI

1. 📐 **Disegno CAD 2D di Assieme con Distinta e Pallinatura**:
   👉 [`cad/assieme_biella_con_distinta.dxf`](cad/assieme_biella_con_distinta.dxf)
2. 🧊 **Assieme Completo 3D Solido**:
   👉 [`cad/assieme_biella_completo.stl`](cad/assieme_biella_completo.stl)
   👉 [`cad/assieme_biella_completo.obj`](cad/assieme_biella_completo.obj)
3. 📦 **Singoli Componenti 3D (Cartella `cad/parts/`)**:
   - [`cad/parts/corpo_biella.stl`](cad/parts/corpo_biella.stl)
   - [`cad/parts/cappello_biella.stl`](cad/parts/cappello_biella.stl)
   - [`cad/parts/viti_biella_m8.stl`](cad/parts/viti_biella_m8.stl)
   - [`cad/parts/semibronzine_testa.stl`](cad/parts/semibronzine_testa.stl)
   - [`cad/parts/boccola_piede.stl`](cad/parts/boccola_piede.stl)
4. 🕹️ **Visualizzatore WebGL 3D Interattivo con Cursore Vista Esplosa (0% ÷ 100%)**:
   👉 [`cad/biella_3d_viewer.html`](cad/biella_3d_viewer.html) (*apribile con doppio clic nel browser*)
