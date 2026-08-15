# Toyota M15A Dynamic Force — High-Performance Connecting Rod Engineering Design & ISO GPS CAD Package

[![Python 3.10+](https://img.shields.io/badge/python-3.10+-blue.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Code style: black](https://img.shields.io/badge/code%20style-black-000000.svg)](https://github.com/psf/black)
[![CAD Standard: ISO GPS](https://img.shields.io/badge/CAD%20Standard-ISO%20GPS%20%2F%201101-success.svg)]()
[![Repository: GitHub](https://img.shields.io/badge/GitHub-toyota--m15a--connecting--rod-blue?logo=github)](https://github.com/FrancescoCastaldi/toyota-m15a-connecting-rod)

Progettazione esecutiva industriale e accademica, dimensionamento analitico, cinematica/dinamica ciclo 720°, verifiche a carico di punta (Euler/Rankine), fatica infinita (Haigh/Goodman), calcolo bulloneria (VDI 2230) e messa in tavola 2D/3D (ISO GPS, DXF, STL, STEP, WebGL Viewer) per la **biella del motore Toyota 1.5L Dynamic Force Inline-3 (M15A-FKS / M15A-FXE - Toyota Yaris Mk4 XP210)**, con supporto estendibile al propulsore turbocompresso **G16E-GTS** (GR Yaris).

---

## 1. Obiettivi del Progetto

La presente repository fornisce un framework ingegneristico completo e riproducibile per:
1. **Analisi Cinematica e Dinamica**: Risoluzione rigorosa delle leggi di moto del manovellismo ordinario centrato ($x(\theta), \dot{x}(\theta), \ddot{x}(\theta)$) e calcolo delle forze d'inerzia alterne e rotanti combinate con il ciclo di pressione dei gas $p(\theta)$ (diagramma indicatore a 4 tempi).
2. **Dimensionamento Ottimizzato del Fusto**: Calcolo della sezione a doppio T ("I-beam") ad elevato rapporto di rigidezza flessionale $I_{xx} / I_{yy}$.
3. **Verifica a Instabilità Elastica (Carico di Punta)**: Verifica nei due piani (piano di oscillazione $xy$ a cerniera-cerniera e piano trasversale $xz$ con vincolo guidato) mediante teorie di **Eulero**, **Rankine-Gordon** e **Tetmajer**.
4. **Verifica di Resistenza a Fatica ad Alto Numero di Cicli ($N > 10^7$)**: Applicazione del **Diagramma di Haigh** e del criterio di **Modified Goodman**, tenendo conto di finitura superficiale per pallinatura ($k_s$), effetto scala ($k_b$) e fattore di intaglio teorico/effettivo ($K_t, K_f$).
5. **Verifica Tribologica e Pressioni di Contatto**: Calcolo delle pressioni specifiche $p_{max}$ e del fattore $p \cdot v$ su boccola di piede (spinotto) e bronzine di testa (manovella).
6. **Dimensionamento Viti di Biella (VDI 2230)**: Calcolo del precarico di serraggio $F_0$, coppia di serraggio $M_t$, fattore di ripartizione $\Phi$ e coefficienti di sicurezza contro distacco del cappello, snervamento e fatica.
7. **Modellazione Parametrica CAD/FEM**: Script Python per generazione 3D automatica in FreeCAD ed esportazione quote per SolidWorks / CATIA / Ansys.

---

## 2. Specifiche del Motore di Riferimento (Toyota Yaris Mk4 1.5L M15A)

| Parametro Motore | Simbolo | Valore Nominale | Unità |
|---|---|---|---|
| **Architettura** | - | 3 cilindri in linea, 4T DOHC 12V | - |
| **Alesaggio** | $D$ | $80.5$ | mm |
| **Corsa** | $S$ | $97.6$ | mm |
| **Raggio di manovella** | $r = S/2$ | $48.8$ | mm |
| **Interasse biella** | $L$ | $145.0$ | mm |
| **Rapporto di obliquità** | $\lambda = r/L$ | $0.3366$ | - |
| **Cilindrata unitaria / totale** | $V_h / V_{tot}$ | $496.7 / 1490.2$ | cm³ |
| **Rapporto di compressione** | $\varepsilon$ | $14.0 : 1$ | - |
| **Regime massimo di rotazione** | $n_{max}$ | $6600$ | rpm |
| **Velocità angolare massima** | $\omega_{max}$ | $691.15$ | rad/s |
| **Pressione di picco ciclo gas** | $p_{max}$ | $9.0$ ($90.0$) | MPa (bar) |
| **Angolo picco di pressione** | $\theta_{peak}$ | $375^\circ$ ($15^\circ$ d.PMS) | deg |
| **Massa gruppo pistone** | $m_{pist}$ | $0.360$ | kg |
| **Massa totale biella stimata** | $m_{biella}$ | $0.420$ | kg |
| **Massa alterna totale** | $m_{rec}$ | $0.500$ | kg |
| **Diametro spinotto (piede)** | $d_{se}$ | $22.0$ | mm |
| **Diametro perno manovella (testa)** | $d_{be}$ | $44.0$ | mm |

---

## 3. Struttura del Progetto

```
biella-project/
├── .gitignore                      # Regole ignore Python, LaTeX, CAD/FEM
├── CITATION.cff                   # Metadati citazione accademica (CFF v1.2.0)
├── LICENSE                        # Licenza open-source MIT
├── pyproject.toml                 # Configurazione pacchetto Python e pytest
├── requirements.txt               # Dipendenze con versioni bloccate
├── README.md                      # Documentazione principale
│
├── src/yaris_connecting_rod/      # Moduli Python di calcolo ingegneristico
│   ├── __init__.py
│   ├── engine_specs.py            # Parametri termomeccanici motore Toyota M15A & G16E
│   ├── materials.py               # Database proprietà materiali e limiti a fatica
│   ├── kinematics_dynamics.py     # Cinematica manovellismo e forze alterne/gas
│   ├── shank_sizing.py            # Dimensionamento geometrico fusto a doppio T ("I")
│   ├── buckling.py                # Verifica stabilità a carico di punta (Eulero/Rankine)
│   ├── fatigue.py                 # Verifica a fatica (Diagramma di Haigh e Goodman)
│   ├── bearing_pressures.py       # Pressioni specifiche piede/testa e fattore pv
│   ├── bolts.py                   # Calcolo viti di biella ad alta resistenza (VDI 2230)
│   ├── cad_exporter.py            # Esportazione quote CAD (JSON/CSV)
│   └── report_generator.py        # Generatore di reportistica analitica
│
├── scripts/
│   └── run_design_pipeline.py     # Script CLI principale per eseguire l'intera pipeline
│
├── cad/                           # Modelli CAD e script parametrici
│   ├── freecad_biella_parametric.py # Macro Python per FreeCAD
│   ├── parameters.json            # Quote geometriche in formato JSON
│   ├── parameters.csv             # Quote geometriche in formato CSV
│   └── README.md                  # Istruzioni di modellazione 3D e mesh FEM
│
├── data/                          # Database e specifiche
│   ├── engine_specs/              # Profili motore Toyota (M15A 1.5L, G16E 1.6L Turbo)
│   └── materials_database.json    # Proprietà acciai (42CrMo4, 39NiCrMo3, 34CrNiMo6, Ti-6Al-4V)
│
├── plots/                         # Grafici e diagrammi generati ad alta risoluzione
│   ├── indicator_diagram_and_kinematics.png
│   ├── haigh_diagram.png
│   ├── safety_factors_summary.png
│   └── shank_section_geometry.png
│
├── report/                        # Relazione accademica e presentazione esame
│   ├── relazione_tecnica.tex      # Manoscritto completo in LaTeX (pronto per compilazione PDF)
│   ├── relazione_tecnica.md       # Relazione tecnica in Markdown
│   ├── presentazione.md           # Slide per presentazione esame/tesi
│   └── calculation_summary.txt    # Output tabellare calcoli
│
└── tests/                         # Suite di test automatizzati (pytest)
    ├── test_kinematics.py
    ├── test_shank_sizing.py
    ├── test_buckling.py
    ├── test_fatigue.py
    ├── test_bolts.py
    └── test_materials.py
```

---

## 4. Formulazione Teorica e Modelli Matematici

### 4.1 Cinematica del Manovellismo
Lo spostamento $x(\theta)$, la velocità $\dot{x}(\theta)$ e l'accelerazione $\ddot{x}(\theta)$ del pistone rispetto al PMS sono espressi in funzione dell'angolo di manovella $\theta$:
$$x(\theta) = r \left[ (1 - \cos\theta) + \frac{1}{\lambda} \left( 1 - \sqrt{1 - \lambda^2 \sin^2\theta} \right) \right]$$
$$\dot{x}(\theta) = r \omega \left[ \sin\theta + \frac{\lambda \sin 2\theta}{2 \sqrt{1 - \lambda^2 \sin^2\theta}} \right]$$
$$\ddot{x}(\theta) \approx r \omega^2 \left( \cos\theta + \lambda \cos 2\theta \right)$$

### 4.2 Forze Dinamiche e Carico Assiale sulla Biella
Il carico assiale totale lungo il fusto della biella $F_{rod}(\theta)$ è calcolato combinando la forza della pressione dei gas nel cilindro $F_{gas}(\theta)$ e la forza d'inerzia delle masse alterne $F_{in,rec}(\theta)$:
$$F_{gas}(\theta) = \left( p(\theta) - p_0 \right) \cdot \frac{\pi D^2}{4}$$
$$F_{in,rec}(\theta) = - m_{rec} \cdot \ddot{x}(\theta)$$
$$F_{tot}(\theta) = F_{gas}(\theta) + F_{in,rec}(\theta)$$
$$F_{rod}(\theta) = \frac{F_{tot}(\theta)}{\cos\beta(\theta)} \quad \text{con } \sin\beta(\theta) = \lambda \sin\theta$$

### 4.3 Sezione del Fusto a "I" (Doppio T)
Per una sezione a doppio T di altezza $H$, larghezza ali $B$, spessore anima $s$ e spessore ali $t$:
$$A = B H - (B - s)(H - 2t)$$
$$I_{xx} = \frac{B H^3 - (B - s)(H - 2t)^3}{12}, \quad I_{yy} = \frac{2 t B^3 + (H - 2t) s^3}{12}$$
$$W_{xx} = \frac{2 I_{xx}}{H}, \quad W_{yy} = \frac{2 I_{yy}}{B}$$

### 4.4 Verifica a Instabilità (Carico di Punta)
- **Piano di oscillazione ($xy$)**: vincolo cerniera-cerniera ($l_{0,x} = L$):
  $$P_{cr,x}^{Rankine} = \frac{R_{p0.2} \cdot A}{1 + \left( \frac{R_{p0.2}}{\pi^2 E} \right) \lambda_x^2} \quad \text{con } \lambda_x = \frac{L}{\sqrt{I_{xx}/A}}$$
- **Piano trasversale ($xz$)**: vincolo parzialmente incastrato/guidato dalle superfici dei perni ($l_{0,y} \approx 0.60 L$):
  $$P_{cr,y}^{Rankine} = \frac{R_{p0.2} \cdot A}{1 + \left( \frac{R_{p0.2}}{\pi^2 E} \right) \lambda_y^2} \quad \text{con } \lambda_y = \frac{0.60 L}{\sqrt{I_{yy}/A}}$$
- Coefficiente di sicurezza: $n_{cr} = \frac{P_{cr}}{F_{c,max}} \ge 2.50$.

### 4.5 Verifica a Fatica (Haigh & Goodman)
- Tensione minima (compressione massima): $\sigma_{min} = - (\sigma_c + \sigma_b)$
- Tensione massima (trazione inerziale massima): $\sigma_{max} = + \sigma_t$
- Tensione media e alternata: $\sigma_m = \frac{\sigma_{max} + \sigma_{min}}{2}$, $\sigma_a = \frac{\sigma_{max} - \sigma_{min}}{2}$
- Limite di fatica corretto: $\sigma_D = \sigma_{-1} \cdot \frac{k_s \cdot k_b}{K_f}$
- Coefficiente di sicurezza a vita infinita: $n_{Haigh} \ge 1.60$.

---

## 5. Risultati della Validazione Analitica (Acciaio 42CrMo4)

| Verifica Ingegneristica | Parametro Calcolato | Valore di Progetto | Soglia Minima | Esito |
|---|---|---|---|:---:|
| **Carico Compressione di Picco** | $F_{c,max}$ | $30.71\text{ kN}$ | - | - |
| **Carico Trazione di Picco** | $F_{t,max}$ | $15.58\text{ kN}$ | - | - |
| **Snervamento Statico Fusto** | $n_y$ | **$3.27$** | $\ge 1.50$ | **SUPERATO** |
| **Stabilità Carico di Punta (Piano $xy$)** | $n_{cr,x}$ (Rankine) | **$3.58$** ($P_{cr}=110.0\text{ kN}$) | $\ge 2.50$ | **SUPERATO** |
| **Stabilità Carico di Punta (Piano $xz$)** | $n_{cr,y}$ (Rankine) | **$3.11$** ($P_{cr}=95.6\text{ kN}$) | $\ge 2.50$ | **SUPERATO** |
| **Resistenza a Fatica (Haigh)** | $n_{Haigh}$ | **$1.84$** ($\sigma_D=300.5\text{ MPa}$) | $\ge 1.60$ | **SUPERATO** |
| **Pressione Boccola Piede (Spinotto)** | $p_{pin}$ | **$63.5\text{ MPa}$** | $\le 70.0\text{ MPa}$ ($n=1.10$) | **SUPERATO** |
| **Pressione Bronzina Testa (Manovella)**| $p_{crank}$ | **$34.9\text{ MPa}$** | $\le 38.0\text{ MPa}$ ($n=1.09$) | **SUPERATO** |
| **Precarico Viti Biella (M8x1.0 cl. 12.9)**| $F_0 / M_t$ | **$27.52\text{ kN} / 35.2\text{ Nm}$** | - | **SUPERATO** |
| **Sicurezza Distacco Viti Biella** | $n_{sep}$ | **$3.69$** | $\ge 1.50$ | **SUPERATO** |
| **Sicurezza Snervamento Viti Biella** | $n_{y,vite}$ | **$1.45$** | $\ge 1.25$ | **SUPERATO** |
| **Sicurezza Fatica Viti Biella** | $n_{fat,vite}$ | **$3.59$** | $\ge 1.50$ | **SUPERATO** |

---

## 6. Guida alla Riproducibilità e Quickstart

### 6.1 Prerequisiti
- Python $\ge 3.9$
- Git

### 6.2 Installazione Dipendenze
```bash
git clone https://github.com/academic-projects/toyota-yaris-mk4-connecting-rod-design.git
cd biella-project
pip install -r requirements.txt
```

### 6.3 Esecuzione della Pipeline Completa
Per eseguire tutti i calcoli ingegneristici, generare i grafici e salvare i parametri CAD:
```bash
python scripts/run_design_pipeline.py
```

Opzioni disponibili:
```bash
# Esecuzione con altro materiale (es. 39NiCrMo3, 34CrNiMo6, Ti-6Al-4V)
python scripts/run_design_pipeline.py --material 39NiCrMo3

# Esecuzione su profilo motore GR Yaris G16E Turbo
python scripts/run_design_pipeline.py --engine yaris_gr_g16e --material 34CrNiMo6
```

### 6.4 Esecuzione Test Unitari (pytest)
```bash
pytest
```

### 6.5 Generazione Modello 3D CAD in FreeCAD
1. Apri FreeCAD.
2. Esegui la macro `cad/freecad_biella_parametric.py`.
3. Esporta il file in formato standard STEP (`.stp`).

---

## 7. Come Citare Questo Lavoro

Se utilizzi questo software o i dati di calcolo per una tesi, un esame universitario o una pubblicazione scientifica, cita l'opera utilizzando i metadati definiti nel file [`CITATION.cff`](CITATION.cff):

```bibtex
@software{ConnectingRodYarisMk4_2026,
  author = {Progetto Accademico di Ingegneria Meccanica},
  title = {Analytical Sizing, Dynamic Analysis, and CAD/FEM Design of an Internal Combustion Engine Connecting Rod for Toyota Yaris Mk4},
  year = {2026},
  url = {https://github.com/academic-projects/toyota-yaris-mk4-connecting-rod-design}
}
```

---

## 8. Licenza

Distribuito sotto licenza **MIT**. Consultare il file [`LICENSE`](LICENSE) per ulteriori informazioni.
