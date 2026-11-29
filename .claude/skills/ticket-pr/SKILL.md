---
name: ticket-pr
description: "Workflow-Schritt 10 (Teil 2, Abschluss): Erstellt den finalen Pull Request für das Ticket aus dem Branch nach main. Setzt das Ticket auf stage/11-pr-offen."
---

# ticket-pr

Letzte Rolle von Teil 2. **Argument: die Issue-Nummer** (z. B. `/ticket-pr 1`). Erstellt den
finalen PR.

Lies zuerst `docs/agents/ticket-workflow.md`.

## Ablauf

### 1. Kontext + strikte Label-Vorbedingung

- Ticket lesen: `gh issue view <nr> --json number,title,body,labels`.
- Stufe muss **exakt `stage/10-in-review`** sein. Sonst **tu nichts**: erwartetes/aktuelles Label
  melden, auf manuelles Setzen hinweisen, stoppen.
- Aus `## Umsetzung` Branch/Worktree holen.

### 2. Branch pushen

Im Worktree den Branch nach `origin` pushen (falls noch nicht):

```sh
git -C <worktree> push -u origin ticket-<nr>-<slug>
```

### 3. PR erstellen

PR-Body nach der `pr`-Skill-Konvention schreiben (rufe bei Bedarf die Skill `pr` auf). Inhalt aus
dem Ticket ableiten: was umgesetzt wurde (fachlicher Plan), wie (Tasks), Testabdeckung. Der PR
**schließt das Ticket**:

```sh
gh pr create --base main --head ticket-<nr>-<slug> \
  --title "F<n> <Titel>" --body-file <tmp.md>
```

Im Body `Closes #<nr>` setzen. Beginne den Body mit dem Disclaimer.

### 4. Abschließen

- Verlauf-Zeile: `- PR-Schreiber: PR #<pr> erstellt`.
- Kurz-Kommentar ans Ticket mit dem PR-Link (mit Disclaimer).
- Stufe weiter:
  ```sh
  gh issue edit <nr> --remove-label "stage/10-in-review" --add-label "stage/11-pr-offen"
  ```
- Melden: PR-Link nennen. Damit endet der automatisierte Teil — Merge/Review des PR übernimmt der
  Mensch.

## Hinweise

- Kein Merge durch den Agenten; der PR wartet auf menschliche Freigabe.
- Der Worktree bleibt bis zum Merge bestehen; Aufräumen (`git worktree remove`) erst nach Merge,
  auf Wunsch des Nutzers.
