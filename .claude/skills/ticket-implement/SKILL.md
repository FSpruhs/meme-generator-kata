---
name: ticket-implement
description: "Workflow-Schritt 6 (Teil 2): Implementiert ein freigegebenes Ticket in einem eigenen Worktree, setzt es in progress. Erstes Mal: main updaten + Worktree anlegen. Danach weiter an den Unit-Tester (stage/7-unit)."
---

# ticket-implement

Erste Rolle von Teil 2. **Argument: die Issue-Nummer** (z. B. `/ticket-implement 1`).
Implementiert den Plan im Code — in einem eigenen Worktree.

Lies zuerst `docs/agents/ticket-workflow.md` (besonders „Teil 2: Implementierung").

## Ablauf

### 1. Kontext + strikte Label-Vorbedingung

- Ticket lesen: `gh issue view <nr> --json number,title,body,labels`.
- Die aktuelle Stufe muss **exakt `stage/5-ready`** sein. Sonst **tu nichts**: melde erwartetes
  (`stage/5-ready`) und aktuelles Label, weise auf manuelles Setzen hin, stoppe.
- Eingabe: fachlicher Plan, technischer Plan, Tasks aus dem Body.

### 2. Worktree bestimmen

- **Erster Lauf** (kein `## Umsetzung` im Body):
  ```sh
  git -C <repo> checkout main && git -C <repo> pull --ff-only
  git -C <repo> worktree add -b ticket-<nr>-<slug> \
    ../meme-generator-kata-fabi-worktrees/ticket-<nr> main
  ```
  `<slug>` aus dem Titel (klein, bindestrich-getrennt). Danach den Abschnitt `## Umsetzung` an den
  Body anhängen (Branch + Worktree-Pfad + leeres `### Verlauf`), siehe Config.
- **Nacharbeit** (`## Umsetzung` existiert): Branch/Worktree von dort übernehmen. **Kein**
  main-Update, **kein** neuer Worktree.

### 3. In progress setzen

```sh
gh issue edit <nr> --remove-label "stage/5-ready" --add-label "stage/6-in-arbeit"
```

**Board-Spalte:** Das Label geht **immer** `5-ready` → `6-in-arbeit`, die Spalte also **immer**
Ready → **In progress** — auch bei Nacharbeit (die kam gerade von Ready zurück). Spalte auf
In progress setzen (siehe Doc-Abschnitt „Board-Spalte mitziehen"). Die „erster Lauf vs.
Nacharbeit"-Unterscheidung oben betrifft nur den **Worktree**, nicht Label/Spalte. Fehlt der
`project`-Scope: melden, Spalte unverändert lassen, Workflow fortsetzen.

### 4. Implementieren (Subagent, im Worktree)

Starte einen Subagenten (Task-Tool, `general-purpose`), dessen Arbeitsverzeichnis der **Worktree**
ist. Pointer: Issue-Nummer, Worktree-Pfad, die Tasks. Auftrag:

> Implementiere den Plan dieses Tickets im Code (nur im Worktree). Arbeite die Tasks in
> Reihenfolge ab, Verhalten gemäß Akzeptanzkriterien. **Schreibe Produktionscode, keine Tests**
> (Tests kommen aus eigenen Rollen). Bei Nacharbeit: lies die jüngsten Handback-Kommentare am
> Ticket und behebe genau diese Punkte. Halte dich an den Stil des Repos (`AGENTS.md`). Committe
> deine Arbeit auf dem Branch mit aussagekräftiger Nachricht. Gib eine knappe Zusammenfassung des
> Umgesetzten zurück.

### 5. Abschließen

- Verlauf-Zeile anhängen: `- Implementer: <was umgesetzt wurde>`.
- Optional Kurz-Kommentar ans Ticket (mit Disclaimer), was implementiert wurde.
- Stufe weiter:
  ```sh
  gh issue edit <nr> --remove-label "stage/6-in-arbeit" --add-label "stage/7-unit"
  ```
- Melden: implementiert, nächster Schritt `/ticket-unittest <nr>`.

## Hinweise

- Keine Tests schreiben — das ist Aufgabe von `ticket-unittest` / `ticket-e2e`.
- Nie direkt auf `main` arbeiten; alles im Worktree/Branch.
- Bricht der Lauf ab, bleibt das Ticket auf `stage/6-in-arbeit` (sichtbar: unfertig).
