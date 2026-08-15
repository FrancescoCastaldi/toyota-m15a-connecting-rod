# Progettazione e Verifica Strutturale della Biella per Toyota Yaris Mk4 (M15A 1.5L)

### Presentazione di Esame / Progetto di Costruzione di Macchine
**Autori**: Progetto Accademico di Ingegneria Meccanica  
**Anno Accademico**: 2025/2026  

---

## Slide 1: Obiettivi e Contesto Applicativo

- **Veicolo**: Toyota Yaris Mk4 (XP210, TNGA-B Platform)
- **Propulsore**: 1.5L Dynamic Force Inline-3 (M15A-FKS / M15A-FXE)
- **Target di Progetto**:
  - Rapporto corsa/alesaggio lungo ($S/D = 97.6 / 80.5 = 1.21$) per massimizzare il rendimento termico (\SI{40}{\percent}).
  - Resistere a pressioni di combustione elevate ($p_{max} = 9.0\text{ MPa}$).
  - Regime massimo di $6600\text{ rpm}$ con severe forze d'inerzia alterne ($a_{max} \approx 3177\,g$).
  - Ottimizzazione di massa e garanzia di vita infinita a fatica ($N > 10^7$ cicli).

---

## Slide 2: Cinematica e Dinamica del Manovellismo

- **Dati Geometrici**:
  - Alesaggio $D = 80.5\text{ mm}$, Corsa $S = 97.6\text{ mm}$ ($r = 48.8\text{ mm}$)
  - Interasse biella $L = 145.0\text{ mm} \implies \lambda = r/L = 0.3366$
  - Massa alterna complessiva $m_{rec} = 0.500\text{ kg}$
- **Carichi Assiali di Progetto**:
  - **Picco di Compressione** (Combustione, $\theta = 375^\circ$):  
    $$F_{c,max} = 30.71\text{ kN}$$
  - **Picco di Trazione** (Inerzia al PMS incrocio, $\theta = 0^\circ$):  
    $$F_{t,max} = 15.58\text{ kN}$$
  - **Spinta Laterale Massima sul Cilindro**:  
    $$F_{N,max} = 3.18\text{ kN}$$

---

## Slide 3: Dimensionamento della Sezione a "I" (Doppio T)

- **Materiale Scelto**: Acciaio da bonifica **42CrMo4** pallinato
  - $R_{p0.2} = 750\text{ MPa}$, $R_m = 1000\text{ MPa}$, $\sigma_D = 300.5\text{ MPa}$
- **Quote Ottimizzate del Fusto**:
  - Altezza $H = 24.5\text{ mm}$, Larghezza $B = 13.5\text{ mm}$
  - Spessori: anima $s = 3.2\text{ mm}$, ali $t = 4.0\text{ mm}$
  - Area $A = 160.80\text{ mm}^2$, Inerzie: $I_{xx} = 12688.7\text{ mm}^4$, $I_{yy} = 1685.3\text{ mm}^4$
- **Stato Tensionale**:
  - $\sigma_c = 191.0\text{ MPa}$, $\sigma_t = 96.9\text{ MPa}$, $\sigma_b = 38.3\text{ MPa}$
  - $\sigma_{comb} = 229.3\text{ MPa} \implies n_y = 3.27 \ge 1.50$ (**OK**)

---

## Slide 4: Instabilità a Carico di Punta (Buckling)

- **Piano di Oscillazione $xy$** (Cerniera-Cerniera, $l_{0,x} = 145.0\text{ mm}$):
  - Snellezza $\lambda_x = 16.33$
  - Carico Critico Rankine: $P_{cr,x} = 109.99\text{ kN}$
  - Coefficiente di sicurezza: **$n_{cr,x} = 3.58 \ge 2.50$** (**AMPIAMENTE SICURO**)
- **Piano Trasversale $xz$** (Guidato/Incastrato, $l_{0,y} = 87.0\text{ mm}$):
  - Snellezza $\lambda_y = 26.85$
  - Carico Critico Rankine: $P_{cr,y} = 95.61\text{ kN}$
  - Coefficiente di sicurezza: **$n_{cr,y} = 3.11 \ge 2.50$** (**AMPIAMENTE SICURO**)

---

## Slide 5: Verifica a Fatica (Haigh & Goodman)

- **Sollecitazioni Cicliche ($0^\circ \div 720^\circ$)**:
  - $\sigma_{min} = -229.3\text{ MPa}$ (compressione), $\sigma_{max} = +96.9\text{ MPa}$ (trazione)
  - Tensione media: $\sigma_m = -66.2\text{ MPa}$
  - Tensione alternata: $\sigma_a = 163.1\text{ MPa}$
- **Margine di Sicurezza a Fatica**:
  - Limite di fatica corretto: $\sigma_D = 300.5\text{ MPa}$ ($K_f = 1.21$)
  - Coefficiente di sicurezza di Haigh: **$n_{Haigh} = 1.84 \ge 1.60$**
  - **Esito**: Comportamento a **vita infinita** ($N > 10^7$ cicli) pienamente garantito.

---

## Slide 6: Boccole, Cuscinetti e Viti del Cappello

- **Pressioni di Contatto Idrodinamiche**:
  - Boccola Piede (Spinotto $\varnothing 22\times 22\text{ mm}$): $p = 63.5\text{ MPa} \le 70.0\text{ MPa}$ ($n = 1.10$, **OK**)
  - Bronzina Testa (Manovella $\varnothing 44\times 20\text{ mm}$): $p = 34.9\text{ MPa} \le 38.0\text{ MPa}$ ($n = 1.09$, **OK**)
- **Viti di Biella (VDI 2230)**:
  - 2 viti **M8x1.0 Classe 12.9**
  - Precarico $F_0 = 27.52\text{ kN}$, Coppia di serraggio $M_t = 35.2\text{ Nm}$
  - Sicurezza distacco: $n_{sep} = 3.69 \ge 1.50$ (**OK**)
  - Sicurezza fatica vite: $n_{fat,vite} = 3.59 \ge 1.50$ (**OK**)

---

## Slide 7: Conclusioni e Deliverable

- ✅ **Codice modulare e riproducibile**: Architettura Python con suite `pytest` e documentazione conforme a `CITATION.cff`.
- ✅ **Validazione strutturale al 100%**: Tutti i criteri di snervamento, carico di punta, fatica, usura e serraggio sono pienamente soddisfatti.
- ✅ **Modello CAD parametrico**: Script per generazione 3D automatica in FreeCAD e quote esportate in JSON/CSV per analisi FEM.
