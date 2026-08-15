"""
Bill of Materials (BOM) and Assembly Specifications for Toyota Yaris Mk4 Connecting Rod.

Defines all components of the complete mechanical connecting rod assembly:
1. Connecting Rod Body (Corpo Biella)
2. Connecting Rod Cap (Cappello di Biella)
3. High-Strength Cap Bolts 2x M8x1.0 (Viti di Biella)
4. Big End Bearing Shells 2x (Bronzine di Testa Biella)
5. Small End Sintered Bushing (Boccola Piede di Biella)
"""

from dataclasses import dataclass, asdict
from typing import List, Dict, Any


@dataclass
class AssemblyComponent:
    item_number: int
    part_name: str
    part_code: str
    quantity: int
    material: str
    manufacturing_process: str
    mass_g: float
    dimensions_description: str
    functional_role: str


class ConnectingRodAssemblyBOM:
    """Manages the complete Bill of Materials for the engine connecting rod assembly."""

    @staticmethod
    def get_components() -> List[AssemblyComponent]:
        return [
            AssemblyComponent(
                item_number=1,
                part_name="Corpo Biella (Connecting Rod Body)",
                part_code="TY-M15A-ROD-001",
                quantity=1,
                material="Acciaio legato 42CrMo4 (UNI EN 10083-3) Bonificato",
                manufacturing_process="Stampaggio a caldo + Bonifica + Shot Peening + Lavorazione CNC 5 assi",
                mass_g=282.0,
                dimensions_description="Interasse L=145.0 mm, Fusto H=24.5 mm, B=13.5 mm, s=3.2 mm, t=4.0 mm, Foro piede Ø 25 mm, Sede testa Ø 47 mm",
                functional_role="Trasmissione principale del carico assiale di compressione e trazione dal pistone all'albero motore con elevata rigidità flessionale."
            ),
            AssemblyComponent(
                item_number=2,
                part_name="Cappello di Biella (Connecting Rod Cap)",
                part_code="TY-M15A-ROD-002",
                quantity=1,
                material="Acciaio legato 42CrMo4 (corpo unico separato per cracking)",
                manufacturing_process="Fratturazione guidata (Fracture-Splitting con intaglio laser a V) + Sedi lamate CNC",
                mass_g=102.0,
                dimensions_description="Semianello inferiore Ø est. 62.0 mm, sede bronzina Ø 47.0 mm, 2x fori di passaggio Ø 8.5 mm, sedi lamate Ø 14 mm",
                functional_role="Chiusura inferiore della testa di biella attorno al perno di manovella con riposizionamento micrometrico anti-scorrimento."
            ),
            AssemblyComponent(
                item_number=3,
                part_name="Viti di Biella ad Alta Resistenza (Connecting Rod Bolts)",
                part_code="TY-M15A-BLT-003",
                quantity=2,
                material="Acciaio speciale da bonifica 34CrNiMo6 (Classe 12.9 / ARP Style)",
                manufacturing_process="Formatura a freddo + Filettatura a rullare dopo trattamento termico + Brunitura",
                mass_g=18.0,  # 9g each
                dimensions_description="M8x1.0 passo fine, lunghezza L=42.0 mm, gambo elastico scaricato Ø 6.8 mm, testa poligonale flangiata a 12 punte / E-Torx",
                functional_role="Fornitura del precarico di serraggio (F0=27.5 kN, Mt=35.2 Nm) per prevenire il distacco del cappello sotto forze d'inerzia a 6600 rpm."
            ),
            AssemblyComponent(
                item_number=4,
                part_name="Semibronzine di Testa (Big End Bearing Shells)",
                part_code="TY-M15A-BRG-004",
                quantity=2,
                material="Trimateriale: Supporto in acciaio C10 + Bronzo CuPb24Sn + Riporto polimerico/alluminio-stagno (AlSn20)",
                manufacturing_process="Tranciatura da nastro bimetallico/trimetallico + Calandratura di precisione + Tranciatura tacca di fermo",
                mass_g=24.0,  # 12g each
                dimensions_description="Diametro esterno Ø 47.0 mm, diametro interno Ø 44.0 mm, spessore parete s=1.50 mm, larghezza b=20.0 mm, con tacca antirotazione",
                functional_role="Garantire il supporto idrodinamico a bassissimo attrito per il perno di manovella con pressione ammissibile fino a 40 MPa."
            ),
            AssemblyComponent(
                item_number=5,
                part_name="Boccola Piede di Biella (Small End Bushing)",
                part_code="TY-M15A-BSH-005",
                quantity=1,
                material="Bronzo sinterizzato ad alta resistenza CuSn8P / CuSn10Bi senza piombo",
                manufacturing_process="Sinterizzazione / Trafilatura + Lavorazione CNC + Rullatura interna + Esecuzione fori lubrificazione",
                mass_g=14.0,
                dimensions_description="Diametro esterno Ø 25.0 mm (tolleranza p6 piantaggio), diametro interno Ø 22.0 mm H6, larghezza b=20.0 mm, 2x fori olio Ø 3 mm",
                functional_role="Accoppiamento oscillante con lo spinotto del pistone con canalizzazione dell'olio gocciolante dal cielo del pistone."
            ),
        ]

    @classmethod
    def get_total_mass_g(cls) -> float:
        return sum(c.mass_g for c in cls.get_components())
