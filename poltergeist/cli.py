"""Kommandozeile `poltergeist` – das Werkzeug, das der Crew-Agent benutzt."""
from __future__ import annotations

import json
import os
import sys
from dataclasses import asdict
from datetime import datetime
from pathlib import Path

import typer

from . import guard
from .journal import Journal
from .models import Event, RepoRecord
from .vitality import state, vitality
from .sandbox import SandboxUnavailable
from .workspace import SummonError, _rmtree, summon as summon_ws

app = typer.Typer(help="Poltergeist – belebt verlassene Python-Repos wieder.", no_args_is_help=True)
ATTEMPT_KINDS = {"commit", "rejected", "no_change"}
UNBANISHABLE_KINDS = {"no_tests"}  # der Agent schreibt keine Tests – das bleibt ein ehrlicher Hinweis


def run_seance(ws: Path):
    from .seance import seance

    return seance(ws)


def home() -> Path:
    return Path(os.environ.get("POLTERGEIST_HOME", Path.home() / ".poltergeist"))


def _now() -> str:
    return datetime.now().isoformat(timespec="seconds")


@app.callback()
def _utf8() -> None:
    if hasattr(sys.stdout, "reconfigure"):
        try:
            sys.stdout.reconfigure(encoding="utf-8")
        except Exception:
            pass


@app.command()
def summon(url: str) -> None:
    """Klont eine Kopie des Repos und hält die erste Séance."""
    h = home()
    try:
        slug = summon_ws(url, h)
    except SummonError as e:
        typer.echo(f"Error: {e}")
        raise typer.Exit(1)
    try:
        health, ghosts = run_seance(h / "workspaces" / slug)
    except SandboxUnavailable as e:
        _rmtree(h / "workspaces" / slug)
        typer.echo(f"Error: {e}")
        raise typer.Exit(1)
    score = vitality(health)
    rec = RepoRecord(slug, url, _now(), ghosts=ghosts, best_score=score, best_tests_collected=health.tests_collected)
    rec.timeline += [Event(_now(), "summoned", score, f"Summoned {url}"), Event(_now(), "seance", score, f"Séance found {len(ghosts)} ghosts")]
    Journal(h).save(rec)
    typer.echo(f"Summoned {slug} – vitality {score}/100 ({state(score)}), {len(ghosts)} ghosts.")


@app.command()
def seance(slug: str) -> None:
    """Zeigt den Séance-Bericht (Geister nach Schwere)."""
    rec = Journal(home()).load(slug)
    typer.echo(f"# Séance: {slug}\n\nVitality: {rec.best_score}/100 ({state(rec.best_score)})\n")
    order = {"haunting": 0, "unbanishable": 1, "banished": 2}
    for g in sorted(rec.ghosts, key=lambda g: (order[g.status], -g.severity)):
        typer.echo(f"- [{g.status}] (severity {g.severity}) `{g.id}`: {g.title}" + (f"\n  Evidence: {g.evidence[:500]}" if g.evidence else ""))


@app.command()
def attempt(slug: str, message: str = typer.Option(..., "-m", "--message"), ghost: str | None = typer.Option(None, "--ghost")) -> None:
    """Prüft die aktuelle Änderung: Commit oder Verwerfen entscheidet der Wächter."""
    try:
        r = guard.attempt(slug, message, ghost, home(), seance_fn=run_seance)
    except SandboxUnavailable as e:
        typer.echo(json.dumps({"outcome": "error", "error": str(e)}, ensure_ascii=False))
        raise typer.Exit(1)
    typer.echo(json.dumps(asdict(r), ensure_ascii=False))


@app.command()
def status(slug: str | None = typer.Argument(None)) -> None:
    """Listet alle Repos im Friedhof."""
    recs = Journal(home()).list() if slug is None else [Journal(home()).load(slug)]
    for r in recs:
        open_ = sum(g.status == "haunting" for g in r.ghosts)
        typer.echo(f"{r.slug}\t{r.best_score}/100\t{state(r.best_score)}\t{open_} ghosts haunting")


@app.command("should-stop")
def should_stop(slug: str, max_attempts: int = typer.Option(25, "--max-attempts")) -> None:
    """Exit 0 = weiterspuken, Exit 1 = aufhören (Grund wird ausgegeben)."""
    j = Journal(home())
    rec = j.load(slug)
    since = rec.timeline
    for i in range(len(rec.timeline) - 1, -1, -1):
        if rec.timeline[i].kind == "stopped":
            since = rec.timeline[i + 1 :]
            break
    attempts = sum(e.kind in ATTEMPT_KINDS for e in since)
    reason = None
    if rec.best_score >= 100:
        reason = "Vitality 100 – the repo is alive."
    elif not any(g.status == "haunting" and g.kind not in UNBANISHABLE_KINDS for g in rec.ghosts):
        reason = "No banishable ghosts left."
    elif attempts >= max_attempts:
        reason = f"{attempts} attempts reached (limit {max_attempts})."
    if reason is None:
        typer.echo(f"Continue: {attempts}/{max_attempts} attempts.")
        return
    rec.timeline.append(Event(_now(), "stopped", rec.best_score, reason))
    j.save(rec)
    typer.echo(f"Stop: {reason}")
    raise typer.Exit(1)


@app.command("export")
def export_cmd(out: Path = typer.Option(..., "--out"), github_user: str | None = typer.Option(None, "--github-user")) -> None:
    """Exportiert echte Läufe als JSON für die Replay-Seite."""
    from .export import export

    export(home(), out, github_user)
    typer.echo(f"Exported to {out}.")


@app.command("install-shim")
def install_shim() -> None:
    """Legt <POLTERGEIST_HOME>/bin/poltergeist.cmd an – fester Aufrufpfad für den Crew-Agenten."""
    bin_dir = home() / "bin"
    bin_dir.mkdir(parents=True, exist_ok=True)
    shim = bin_dir / "poltergeist.cmd"
    shim.write_text(f'@echo off\r\n"{sys.executable}" -m poltergeist %*\r\n', encoding="utf-8")
    typer.echo(f"Shim written: {shim}")
