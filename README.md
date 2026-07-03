# Pokémon Guessing Game mit Agent

Dieses kleine Python-Projekt ist ein exploratives Lernprojekt, das als Einstieg in LLM-Agenten und das Arbeiten mit Funktionstools gedacht ist. Es kombiniert ein einfaches Ratespiel mit einer Agenten-Architektur, die auf der `llama-index`-Bibliothek basiert.

## Was ist das?

Das Projekt enthält mehrere kleine Skripte:

- `main.py` – ein Minimalbeispiel für einen Agenten mit einem simplen Tool, das Texte verarbeitet.
- `poke-suche.py` – das Hauptspiel, in dem der Nutzer entweder Pokémon oder Harry Potter Charaktere errät.
- `pokemon.py` – API-Wrapper und Agenten-Logik für Pokémon- und Harry-Potter-Daten sowie zusätzliche Experimentalskripte.

Das Ziel war nicht nur ein Spiel zu bauen, sondern auch zu verstehen, wie man:

- LLM-gestützte Agenten orchestriert
- Tools als Funktionen einbindet
- Gedächtnis und Konversationen nutzt
- externe APIs anbindet

## Funktionen

- Kategorieauswahl: Spiele ein Pokémon-Rate-Spiel oder ein Harry-Potter-Charakter-Rate-Spiel.
- API-Abfragen: Lädt Poké­mon-Daten von der PokeAPI und Harry-Potter-Daten von einer HP-API.
- Agenten-gestützte Spielsteuerung: Das LLM entscheidet, ob ein Tipp richtig ist, gibt Hinweise und beendet das Spiel.
- Memory / Verlauf: Das Spiel speichert den Verlauf und soll vermeiden, bereits gegebene Hinweise zu wiederholen.
- Neustart-Funktion: Das Spiel kann sich selbst neu starten, wenn der Benutzer weiterspielen möchte.

## Verwendete Technologien

- Python 3.13+
- `llama-index` / `llama-index-llms-openai`
- `OpenAI` LLM-Client (in diesem Projekt als Beispiel für LLM-Integration)
- `FunctionAgent` aus `llama_index.core.agent.workflow`
- `FunctionTool` für Tool-Integration

## Lerneffekt

Dieses Projekt hat mir geholfen, folgende Konzepte praktisch zu verstehen:

- Wie man LLM-basierte Agenten mit Tools aufsetzt
- Wie man externe APIs in ein agentengesteuertes Szenario integriert
- Wie man dem Agenten Regeln und Spielzustand über System-Prompts vermittelt
- Wie man einfache Spiele mit natürlicher Sprache und Agenten-Logik realisiert
- Wie man das Verhalten einer Agenten-gestützten Unterhaltung verbessern kann

## Installation

1. Kopiere dein OpenAI-API-Key in eine `.env`-Datei oder exportiere ihn als Umgebungsvariable:

```bash
export API_KEY="dein_api_key"
```

2. Installiere die Abhängigkeiten:

```bash
pip install llama-index llama-index-llms-openai httpx python-dotenv
```

3. Stelle sicher, dass du Python 3.13 oder neuer verwendest.

## Nutzung

- `main.py` starten, um ein einfaches Agenten-Beispiel zu testen:

```bash
python main.py
```

- `poke-suche.py` starten, um das Ratespiel zu spielen:

```bash
python poke-suche.py
```

## Hinweise

- Das Projekt ist als Lernprojekt gedacht und nicht als vollständige Produktanwendung.
- Die Implementierung ist experimentell und fokussiert auf das Verständnis von Agenten, Memory und Tool-Integration.

## Contributors
Anwendung wurde gemeinsam mit Iris Henkel entwickelt.