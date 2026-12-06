"""Tassi e volumi dei mutui per l'acquisto di abitazioni (BCE - statistiche MIR).

Le statistiche armonizzate sui tassi bancari (MIR) sono raccolte in Italia dalla
Banca d'Italia e pubblicate dalla BCE con un'API pubblica (data-api.ecb.europa.eu).
Si scaricano tutte le serie mensili "prestiti alle famiglie per acquisto di
abitazioni, nuove operazioni" per Italia e area euro, per ogni periodo di
determinazione iniziale del tasso (variabile, 1-5 anni, 5-10 anni, oltre 10 anni)
e per tipo di dato (tasso, costo complessivo, importi erogati), più gli Euribor
(medie mensili) e l'€STR.

Ogni giro riscarica lo storico completo (pochi KB) e riscrive i file solo se cambiano.

Uscita:
  dati/mutui_serie.csv   formato lungo: serie, area, voce, periodo_tasso, misura, mese, valore, unita
  dati/mutui_italia_ultimi.csv  ultimo valore di ogni serie italiana
  dati/serie.json        descrizione di ogni codice serie
"""
from __future__ import annotations

import csv
import io
import json
import sys
import time
from pathlib import Path

import requests

API = "https://data-api.ecb.europa.eu/service/data/{flusso}/{chiave}?format=csvdata"
RICHIESTE = [
    # mutui casa, nuove operazioni, Italia e area euro, tutte le durate e misure
    ("MIR", "M.IT+U2.B.A2C..A+B+C+R.A.2250.EUR.N"),
    # Euribor 1, 3, 6, 12 mesi (medie mensili) ed €STR
    ("FM", "M.U2.EUR.RT.MM.EURIBOR1MD_+EURIBOR3MD_+EURIBOR6MD_+EURIBOR1YD_.HSTA"),
    ("EST", "B.EU000A2X2A25.WT"),
]
PERIODO_TASSO = {
    "A": "totale", "AM": "costo complessivo (tutte le durate)", "F": "variabile o fisso fino a 1 anno",
    "I": "fisso da 1 a 5 anni", "O": "fisso oltre 10 anni", "P": "fisso oltre 1 anno",
    "K": "fisso da 5 a 10 anni", "L": "fisso oltre 5 anni",
}
MISURA = {"R": "tasso annuo (%)", "C": "TAEG (%)", "B": "nuove erogazioni (milioni di euro)",
          "A": "consistenze (milioni di euro)"}
DATI = Path("dati")

S = requests.Session()
S.headers["User-Agent"] = "dati-mutui/1.0"


def get(url: str) -> str:
    for n in range(4):
        try:
            r = S.get(url, timeout=120)
            if r.status_code == 200:
                return r.text
            print(f"  HTTP {r.status_code} {url}")
        except requests.RequestException as e:
            print(f"  errore {e}")
        time.sleep(10 * (n + 1))
    raise RuntimeError(url)


def main() -> int:
    righe, serie = [], {}
    for flusso, chiave in RICHIESTE:
        testo = get(API.format(flusso=flusso, chiave=chiave))
        lette = 0
        for r in csv.DictReader(io.StringIO(testo)):
            if not r.get("OBS_VALUE"):
                continue
            k = r["KEY"]
            if flusso == "MIR":
                area = "Italia" if r["REF_AREA"] == "IT" else "Area euro"
                voce = "mutui casa nuove operazioni"
                periodo = PERIODO_TASSO.get(r["MATURITY_NOT_IRATE"], r["MATURITY_NOT_IRATE"])
                misura = MISURA.get(r["DATA_TYPE_MIR"], r["DATA_TYPE_MIR"])
            elif flusso == "FM":
                area, voce, misura = "Area euro", r["PROVIDER_FM_ID"].replace("D_", "").replace("EURIBOR", "Euribor "), "tasso (%) media mensile"
                periodo = ""
            else:
                area, voce, periodo, misura = "Area euro", "€STR", "", "tasso (%) giornaliero"
            righe.append([k, area, voce, periodo, misura, r["TIME_PERIOD"], r["OBS_VALUE"]])
            serie[k] = r.get("TITLE_COMPL") or r.get("TITLE") or ""
            lette += 1
        print(f"{flusso}: {lette} osservazioni")
        time.sleep(2)
    if len(righe) < 1000:
        print("ERRORE: troppe poche osservazioni, file non sovrascritti")
        return 1
    righe.sort()
    DATI.mkdir(exist_ok=True)
    with (DATI / "mutui_serie.csv").open("w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(["serie", "area", "voce", "periodo_tasso", "misura", "periodo", "valore"])
        w.writerows(righe)
    ultimi = {}
    for r in righe:
        if r[1] == "Italia" and (r[0] not in ultimi or r[5] > ultimi[r[0]][5]):
            ultimi[r[0]] = r
    with (DATI / "mutui_italia_ultimi.csv").open("w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(["serie", "area", "voce", "periodo_tasso", "misura", "periodo", "valore"])
        w.writerows(sorted(ultimi.values()))
    (DATI / "serie.json").write_text(json.dumps(dict(sorted(serie.items())), indent=1, ensure_ascii=False), encoding="utf-8")
    return 0


if __name__ == "__main__":
    sys.exit(main())
