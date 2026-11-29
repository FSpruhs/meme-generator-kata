---
name: ticket-pull
description: "Workflow-Schritt 1: Das offene Upstream-Ticket mit der höchsten Prio wählen und als neues Prozess-Ticket auf unserem Board anlegen (Stufe stage/1-intake)."
---

# ticket-pull

Erster Schritt des Ticket-Workflows. Wählt aus der **Ticket-Quelle** das wichtigste noch nicht
begonnene Ticket und spiegelt es auf **unser Board**. Kein Argument nötig.

Lies zuerst `docs/agents/ticket-workflow.md` (die zwei Repos, Labels, Body-Aufbau, Dedup-Marker).

## Ablauf

### 1. Kandidaten aus dem Upstream holen

```sh
gh issue list -R BoP-haeger/meme-generator-kata --state open --limit 50 \
  --json number,title,labels
```

Prio je Issue aus dem Label `Prio N` lesen (1 = höchste).

### 2. Schon gespiegelte ausschließen

Auf unserem Board alle vorhandenen Marker einsammeln und diese Upstream-Nummern überspringen:

```sh
gh issue list --state all --limit 100 --search "Upstream in:body" --json number,body
```

Eine Upstream-Nummer `n` gilt als gespiegelt, wenn irgendein Body die Zeile
`Upstream: BoP-haeger/meme-generator-kata#n` (bzw. `#n ·`) enthält.

### 3. Auswählen

Aus den **nicht gespiegelten** Kandidaten das mit der **kleinsten Prio-Zahl** nehmen.
Gleichstand → **kleinste Issue-Nummer** (= kleinste F-Nummer). Gibt es keinen Kandidaten mehr,
dem Nutzer melden „alle offenen Upstream-Tickets sind bereits gespiegelt" und stoppen.

Die Wahl dem Nutzer kurz nennen (F-Nummer, Titel, Prio), bevor du anlegst.

### 4. Vollständigen Upstream-Text lesen

```sh
gh issue view <n> -R BoP-haeger/meme-generator-kata
```

### 5. Ticket auf unserem Board anlegen

- **Titel:** `F<n> <Upstream-Titel ohne führendes "F<n>">` — also den Upstream-Titel 1:1
  übernehmen (der trägt die F-Nummer bereits).
- **Body:** exakt die Vorlage aus `docs/agents/ticket-workflow.md`, mit `<n>` und `<x>` ersetzt.
  Alle vier Abschnitte (Fachlicher Plan, Technischer Plan, Tasks, Review) bleiben auf ihren
  Platzhaltern.
- **Labels:** `stage/1-intake` und `prio/<x>`.

```sh
gh issue create --title "<titel>" --body-file <tmp.md> \
  --label "stage/1-intake" --label "prio/<x>"
```

### 5b. Auf das Board setzen (Spalte Backlog)

Das neue Issue dem Projekt hinzufügen und auf **Backlog** setzen (siehe Doc-Abschnitt
„Board-Spalte mitziehen"):

```sh
gh project item-add 5 --owner FSpruhs --url <issue-url>
```

Dann die Item-ID holen und die Spalte auf Backlog (`f75ad846`) setzen. Fehlt der `project`-Scope:
melden, Schritt überspringen — das Label `stage/1-intake` bleibt Quelle der Wahrheit.

### 6. Melden

Dem Nutzer die neue Issue-URL und -Nummer nennen und sagen, dass als Nächstes
`/ticket-fachplan <nr>` kommt.

## Hinweise

- Nur **ein** Ticket pro Aufruf.
- Diese Stufe ist rein mechanisch (keine fachliche Bewertung) — kein Subagent nötig.
- Den Upstream nie verändern; dort nur lesen.
