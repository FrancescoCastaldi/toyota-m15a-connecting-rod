# Relazione Tecnica: Progettazione, Dimensionamento Analitico e Verifica Strutturale a Fatica della Biella per Motore Toyota Yaris Mk4 (M15A-FKS)

**Corso**: Costruzione di Macchine / Progettazione di Motori a Combustione Interna  
**Applicazione**: Motore Toyota 1.5L Dynamic Force Inline-3 (Toyota Yaris Mk4 - XP210)  
**Autori**: Progetto Accademico di Ingegneria Meccanica  
**Data**: Anno Accademico 2025/2026  

---

## Sommario Esecutivo

Il presente documento descrive il dimensionamento analitico e la verifica di integrità strutturale della biella per il motore 3 cilindri 1.5L ad alta efficienza termica **Toyota M15A-FKS / M15A-FXE Dynamic Force** montato su **Toyota Yaris Mk4**.  
L'analisi comprende:
1. Studio cinematico e dinamico del manovellismo a $6600\text{ rpm}$ con picco di pressione combustione di $9.0\text{ MPa}$ ($90\text{ bar}$).
2. Dimensionamento del fusto a sezione ad "I" ottimizzata in acciaio **42CrMo4** bonificato e pallinato.
3. Verifica della stabilità all'instabilità elastica (carico di punta) nei piani di flessione $xy$ e $xz$ secondo le formulazioni di Eulero e Rankine-Gordon ($n_{cr,x} = 3.58$, $n_{cr,y} = 3.11$).
4. Verifica di resistenza a fatica ad alto numero di cicli ($N > 10^7$) mediante il **Diagramma di Haigh** e il criterio di **Goodman modificato** ($n_{Haigh} = 1.84$).
5. Verifica delle pressioni di contatto idrodinamiche e del fattore $p \cdot v$ su boccola di piede e bronzina di testa.
6. Calcolo e verifica delle viti di biella M8x1.0 cl. 12.9 secondo standard **VDI 2230** ($n_{sep} = 3.69$, $n_{fat} = 3.59$).

---

## 1. Dati Geometrici e Termomeccanici del Propulsore

| Parametro Motore | Simbolo | Valore Nominale | Unità |
|---|---|---|---|
| **Alesaggio** | $D$ | $80.5$ | mm |
| **Corsa** | $S$ | $97.6$ | mm |
| **Raggio di manovella** | $r = S/2$ | $48.8$ | mm |
| **Interasse biella** | $L$ | $145.0$ | mm |
| **Rapporto di obliquità** | $\lambda = r/L$ | $0.3366$ | - |
| **Cilindrata unitaria** | $V_h$ | $496.7$ | cm³ |
| **Rapporto di compressione** | $\varepsilon$ | $14.0 : 1$ | - |
| **Regime massimo** | $n_{max}$ | $6600$ | rpm |
| **Velocità angolare massima** | $\omega_{max}$ | $691.15$ | rad/s |
| **Pressione di picco ciclo gas** | $p_{max}$ | $9.0$ ($90.0$) | MPa (bar) |
| **Massa gruppo pistone** | $m_{pist}$ | $0.360$ | kg |
| **Massa totale biella stimata** | $m_{rod}$ | $0.420$ | kg |
| **Massa alterna totale** | $m_{rec}$ | $0.500$ | kg |
| **Diametro spinotto (piede)** | $d_{se}$ | $22.0$ | mm |
| **Diametro perno manovella (testa)** | $d_{be}$ | $44.0$ | mm |

---

## 2. Cinematica e Forze Dinamiche del Manovellismo

### 2.1 Leggi di Moto
$$\ddot{x}(\theta) \approx r \omega^2 \left( \cos\theta + \lambda \cos 2\theta \right)$$
Al regime massimo $n_{max} = 6600\text{ rpm}$, l'accelerazione massima al PMS vale $\ddot{x}_{max} = 31168\text{ m/s}^2 \approx 3177\,g$.

### 2.2 Carichi Assiali Risultanti
- **Carico massimo di compressione** (alla combustione, $\theta = 375^\circ$):
  $$F_{c,max} = 30714.8\text{ N} \quad (30.71\text{ kN})$$
- **Carico massimo di trazione** (al PMS incrocio valvole per inerzia pura, $\theta = 0^\circ$):
  $$F_{t,max} = 15584.3\text{ N} \quad (15.58\text{ kN})$$
- **Spinta laterale massima sulla parete del cilindro**:
  $$F_{N,max} = 3175.1\text{ N} \quad (3.18\text{ kN})$$

---

## 3. Geometria del Fusto a "I" e Proprietà Meccaniche

### 3.1 Materiale: Acciaio 42CrMo4 Bonificato e Pallinato
- Modulo di Young: $E = 210\text{ GPa}$
- Tensione di snervamento: $R_{p0.2} = 750\text{ MPa}$
- Tensione di rottura: $R_m = 1000\text{ MPa}$
- Limite di fatica su provino liscio: $\sigma_{-1} = 450\text{ MPa}$
- Limite di fatica corretto: $\sigma_D = \sigma_{-1} \cdot \frac{k_s \cdot k_b}{K_f} = 450 \cdot \frac{0.92 \cdot 0.88}{1.21} = 300.5\text{ MPa}$

### 3.2 Quote della Sezione a "I"
- Altezza $H = 24.5\text{ mm}$
- Larghezza ali $B = 13.5\text{ mm}$
- Spessore anima $s = 3.2\text{ mm}$
- Spessore ali $t = 4.0\text{ mm}$
- Area trasversale: $A = 160.80\text{ mm}^2$
- Momento d'inerzia flessione $xy$: $I_{xx} = 12688.7\text{ mm}^4$ ($i_x = 8.88\text{ mm}$)
- Momento d'inerzia flessione $xz$: $I_{yy} = 1685.3\text{ mm}^4$ ($i_y = 3.24\text{ mm}$)
- Rapporto d'inerzia: $I_{xx} / I_{yy} = 7.53$

### 3.3 Tensioni Nominali
- Tensione di compressione: $\sigma_c = 191.0\text{ MPa}$
- Tensione di trazione: $\sigma_t = 96.9\text{ MPa}$
- Tensione di flessione per inerzia laterale: $\sigma_b = 38.3\text{ MPa}$
- Tensione combinata di picco: $\sigma_{comb} = 229.3\text{ MPa}$
- Coefficiente di sicurezza a snervamento: $n_y = \frac{750}{229.3} = \mathbf{3.27} \ge 1.50$ (**SUPERATO**)

---

## 4. Verifica a Instabilità per Carico di Punta (Buckling)

| Piano di Flessione | Vincolo & Lunghezza Libera | Snellezza $\lambda$ | Carico Critico Rankine | Coeff. Sicurezza $n_{cr}$ | Esito |
|---|---|---|---|---|:---:|
| **Piano $xy$ (Oscillazione)** | Cerniera-cerniera ($l_0 = 145.0\text{ mm}$) | $16.3$ | $109.99\text{ kN}$ | **$3.58$** | **SICURO** ($\ge 2.50$) |
| **Piano $xz$ (Trasversale)** | Guidato/incastrato ($l_0 = 87.0\text{ mm}$) | $26.9$ | $95.61\text{ kN}$ | **$3.11$** | **SICURO** ($\ge 2.50$) |

---

## 5. Verifica a Fatica ad Alto Numero di Cicli (Haigh)

- Tensione minima: $\sigma_{min} = -229.3\text{ MPa}$
- Tensione massima: $\sigma_{max} = +96.9\text{ MPa}$
- Tensione media: $\sigma_m = \frac{96.9 - 229.3}{2} = -66.2\text{ MPa}$ (compressione media benefica)
- Tensione alternata: $\sigma_a = \frac{96.9 - (-229.3)}{2} = 163.1\text{ MPa}$
- Limite di fatica corretto: $\sigma_D = 300.5\text{ MPa}$
- Coefficiente di sicurezza di Haigh:
  $$n_{Haigh} = \frac{\sigma_D}{\sigma_a} = \frac{300.5}{163.1} = \mathbf{1.84} \ge 1.60 \quad (\textbf{VITA INFINITA VERIFICATA})$$

---

## 6. Verifica Pressioni di Contatto Idrodinamiche

- **Piede di biella (spinotto $22\times 22\text{ mm}$)**:
  $$p_{pin} = \frac{30714.8}{22 \cdot 22} = 63.5\text{ MPa} \le 70.0\text{ MPa} \quad (n = 1.10) \implies \textbf{SUPERATO}$$
- **Testa di biella (manovella $44\times 20\text{ mm}$)**:
  $$p_{crank} = \frac{30714.8}{44 \cdot 20} = 34.9\text{ MPa} \le 38.0\text{ MPa} \quad (n = 1.09) \implies \textbf{SUPERATO}$$

---

## 7. Dimensionamento Viti di Serraggio Cappello (VDI 2230)

- Viti adottate: **2 viti M8x1.0 Classe 12.9** ($R_{p0.2} = 1080\text{ MPa}$, $A_s = 39.2\text{ mm}^2$)
- Forza d'inerzia di distacco a $6600\text{ rpm}$: $F_e = 9098.2\text{ N}$ per vite
- Forza di precarico: $F_0 = 27518.4\text{ N} = 27.52\text{ kN}$
- Coppia di serraggio raccomandata: $M_t = 35.2\text{ Nm}$
- Sicurezza contro il distacco: $n_{sep} = \mathbf{3.69} \ge 1.50$ (**SUPERATO**)
- Sicurezza a snervamento: $n_{y,vite} = \mathbf{1.45} \ge 1.25$ (**SUPERATO**)
- Sicurezza a fatica della vite: $n_{fat,vite} = \mathbf{3.59} \ge 1.50$ (**SUPERATO**)

---

## 8. Conclusioni

Il progetto analitico e la verifica strutturale hanno confermato che la biella per il motore Toyota Yaris Mk4 M15A soddisfa pienamente tutti i criteri di resistenza statica, dinamica a fatica e stabilità elastica. I file CAD generati sono immediatamente pronti per la validazione numerica FEM e la fabbricazione industriale.
