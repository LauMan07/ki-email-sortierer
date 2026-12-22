# KI-E-Mail-Sortierer

[![CI](https://github.com/LauMan07/ki-email-sortierer/actions/workflows/ci.yml/badge.svg)](https://github.com/LauMan07/ki-email-sortierer/actions/workflows/ci.yml)

Sortiert eingehende E-Mails automatisch mit einer **lokalen KI** und meldet neue Kundenanfragen sofort per Telegram. Gebaut mit n8n, Ollama und Python.

*English: Classifies incoming emails with a local LLM (n8n + Ollama) and sends a Telegram alert for new customer inquiries. Email content is never sent to a cloud AI.*

![Demo: Drei Testmails werden automatisch als Anfrage, Rechnung und Spam sortiert](docs/demo.gif)

## Problem

In einem kleinen Betrieb landet alles im selben Postfach: Anfragen, Rechnungen, Werbung und Spam. Neue Anfragen gehen unter oder werden zu spät beantwortet.

## Lösung

Jede neue Mail bekommt automatisch eine von vier Kategorien:

| Kategorie | Beispiele |
|---|---|
| **Anfrage** | Angebot, Preis, Termin, Auftrag |
| **Rechnung** | Rechnung, Mahnung, Gutschrift |
| **Spam** | Werbung, Gewinnspiel, Phishing |
| **Sonstiges** | Bewerbung, Dankeschön, Terminbestätigung |

Alle Mails landen in einer Tabelle. Bei einer Anfrage kommt zusätzlich eine Telegram-Nachricht.

```mermaid
flowchart LR
    A[Neue E-Mail] --> B[Mail aufbereiten]
    B --> C[Lokale KI<br>gemma3:12b]
    C --> D[Kategorie setzen]
    D --> E[(Tabelle)]
    D --> F{Anfrage?}
    F -- ja --> G[Telegram-Nachricht]
```

- **Lokal:** Die KI läuft auf dem eigenen Rechner. Der Mailtext geht an keinen Cloud-Dienst.
- **Keine KI-Kosten:** Es wird keine kostenpflichtige KI-API benutzt.
- **Fehlermeldung:** Fällt etwas aus, versuchen es der KI-Schritt und die Telegram-Nachricht bis zu dreimal. Danach meldet ein zweiter Workflow den Fehler per Telegram.

## Ergebnisse

Getestet mit 30 erfundenen E-Mails an eine Schreinerei:

| Modell | Richtig sortiert |
|---|---|
| **gemma3:12b** (verwendet) | **29 von 30 (97 %)** |
| gemma3:4b | 16 von 20 (80 %) |
| llama3.2:3b (früherer Aufbau mit Text Classifier) | 11 von 20 (55 %) |

- Alle 8 Kundenanfragen wurden erkannt.
- 10 der 30 Mails wurden beim Abstimmen des Prompts nicht benutzt. Davon waren 10 von 10 richtig.
- Einziger Fehler: Ein Scheckbetrug („Large order inquiry“) wurde als Anfrage statt als Spam eingestuft.
- Tempo: ca. 7 Sekunden pro Mail, nur auf der CPU.

30 erfundene Mails sind eine kleine Stichprobe. Mit echten Mails kann die Trefferquote abweichen.

## Start

Voraussetzungen: Docker, Python 3 und genug Arbeitsspeicher für das Modell (Richtwert: 12 GB für Docker). Der Modell-Download ist ca. 8 GB groß.

```bash
git clone https://github.com/LauMan07/ki-email-sortierer.git && cd ki-email-sortierer
docker compose up -d
docker compose exec ollama ollama pull gemma3:12b
```

Danach läuft n8n unter http://localhost:5678. Ein Test-Mailserver (GreenMail) ist enthalten, es wird also kein echtes Postfach gebraucht.

### Einmalig in n8n einrichten

1. **Tabelle anlegen:** Data Table `emails` mit den Spalten `empfangen`, `absender`, `betreff` und `kategorie` (alle vom Typ String).
2. **Workflows importieren:** zuerst `workflows/fehler-benachrichtigung.json`, dann `workflows/email-sortierer.json`.
3. **Zugangsdaten anlegen** und in den Nodes auswählen:

   | Zugang | Werte |
   |---|---|
   | IMAP | User `demo@localhost`, Passwort beliebig, Host `greenmail`, Port `3143`, SSL aus |
   | Ollama | Base URL `http://ollama:11434` |
   | Telegram | Token des eigenen Bots (von @BotFather) |

4. **Chat-ID eintragen:** In beiden Telegram-Nodes `DEINE_CHAT_ID` ersetzen.
5. **Tabelle auswählen:** Im Node „In Tabelle Speichern“ die Tabelle `emails` wählen.
6. **Fehler-Workflow auswählen:** In den Settings des E-Mail-Sortierers bei „Error workflow“ die „Fehler-Benachrichtigung“ wählen.
7. **Beide Workflows veröffentlichen.**

### Testmails senden

```bash
python scripts/send_samples.py
```

Die 30 Beispielmails werden verschickt und erscheinen nach und nach sortiert in der Tabelle.

## Technische Entscheidung

Die erste Version nutzte den „Text Classifier“ von n8n, der vom Modell eine JSON-Antwort verlangt. Kleine lokale Modelle machten dabei Formatfehler, Mails gingen verloren oder kamen doppelt an. Jetzt antwortet die KI mit nur einem Wort. Ist die Antwort unbekannt, landet die Mail unter „Sonstiges“ und geht nicht verloren.

## Einschränkungen

- **Telegram ist ein externer Dienst.** Er bekommt Absender und Betreff von Anfragen, aber nicht den Mailtext.
- **Bei einem KI-Ausfall** sind betroffene Mails schon als gelesen markiert. Sie lassen sich in n8n unter „Executions“ per Retry nachholen.
- **Reine HTML-Mails** werden nur anhand des Betreffs sortiert.
- **Manipulierte Mails:** Der Prompt weist die KI an, Anweisungen in Mails zu ignorieren. Das ist kein vollständiger Schutz.
- **Demo-Aufbau:** Die Docker-Konfiguration ist für den lokalen Test gedacht, nicht für den Betrieb im offenen Internet.

## Tests

```bash
pip install ruff pytest
ruff check .
ruff format --check .
python -m pytest
```

GitHub Actions führt dieselben Prüfungen bei jedem Push auf `main` aus.

## Lizenz

[MIT](LICENSE)
