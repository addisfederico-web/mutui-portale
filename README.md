# mutui-portale-immobiliare

Tassi e importi dei mutui per l'acquisto di abitazioni in Italia e nell'area euro, Euribor ed €STR.

## File

| File | Contenuto |
|---|---|
| `dati/mutui_serie.csv` | Tutte le osservazioni: `serie, area, voce, periodo_tasso, misura, periodo, valore` |
| `dati/mutui_italia_ultimi.csv` | Ultimo valore di ogni serie italiana |
| `dati/serie.json` | Descrizione ufficiale di ogni codice serie |

Serie dei mutui (nuove operazioni, mensili): tasso annuo e TAEG per il totale e per periodo di determinazione iniziale del tasso (variabile o fisso fino a 1 anno, 1-5 anni, 5-10 anni, oltre 10 anni), costo complessivo del credito, importi erogati (milioni di euro). Euribor 1, 3, 6, 12 mesi come medie mensili; €STR giornaliero.

## Aggiornamento

Ogni martedì il workflow riscarica le serie dall'API pubblica della BCE (statistiche MIR, raccolte in Italia dalla Banca d'Italia). Le serie Euribor sono di EMMI: per mostrarle in un servizio commerciale verificare le condizioni d'uso di EMMI.
