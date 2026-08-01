#!/usr/bin/env python3
"""Convert the playable Mid-Fight Masses legacy charts to FNF v0.8.x mod data.

The original archive in this repository is a Windows-only 2021 build.  Its charts
use the legacy `song/notes/sectionNotes` schema, whereas current FNF uses separate
metadata and chart files.  This tool ports the core songs, audio, BPM changes and
camera-focus events without modifying the archival files.

Custom stages, cutscenes, crossfades and character code were compiled into the
original executable and cannot be recovered from an asset-only distribution.  The
output deliberately uses vanilla fallbacks so the converted songs are playable;
finish those visual/script ports in the FNF chart/stage editors afterwards.
"""

from __future__ import annotations

import argparse
import json
import shutil
import sys
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_LEGACY = ROOT / "MFM v1.4.30.21" / "bin" / "assets"
# This is deliberately the game's local mods directory: after generation the
# folder can be zipped as-is, or copied directly beside a FNF executable.
DEFAULT_OUTPUT = ROOT / "mods" / "Mid-Fight-Masses"

# These are the songs authored for this distribution.  Vanilla songs are not
# copied: the current FNF asset submodule already provides its own current data.
MFM_SONGS = ("tutorial-remix", "gospel", "parish", "worship", "zavodila", "casanova")
DIFFICULTIES = ("easy", "normal", "hard")


def load_json(path: Path) -> dict[str, Any] | None:
    """Load a legacy chart, returning None with a useful warning when malformed."""
    try:
        with path.open(encoding="utf-8") as handle:
            value = json.load(handle)
    except (OSError, UnicodeDecodeError, json.JSONDecodeError) as error:
        print(f"warning: skipped {path.name}: {error}", file=sys.stderr)
        return None
    if not isinstance(value, dict) or not isinstance(value.get("song"), dict):
        print(f"warning: skipped {path.name}: missing legacy 'song' object", file=sys.stderr)
        return None
    return value["song"]


def legacy_difficulty(path: Path, song_id: str) -> str | None:
    """Return the FNF difficulty represented by an old chart filename."""
    if path.name == f"{song_id}.json":
        return "normal"
    prefix = f"{song_id}-"
    suffix = path.stem[len(prefix) :] if path.stem.startswith(prefix) else ""
    return suffix if suffix in DIFFICULTIES else None


def note_data(sections: Any) -> list[dict[str, Any]]:
    """Apply FNF's official legacy note migration rules."""
    if not isinstance(sections, list):
        return []
    result: list[dict[str, Any]] = []
    for section in sections:
        if not isinstance(section, dict):
            continue
        must_hit = bool(section.get("mustHitSection", False))
        for note in section.get("sectionNotes", []):
            if not isinstance(note, list) or len(note) < 2:
                continue
            try:
                timestamp = float(note[0])
                data = int(note[1])
                length = float(note[2]) if len(note) > 2 and note[2] is not None else 0.0
            except (TypeError, ValueError):
                continue
            # Event notes are not standard playable notes.  The official importer
            # ignores negative IDs and normalizes IDs from engines with extra lanes.
            if data < 0:
                continue
            if data > 8:
                data %= 8
            # Legacy charts encode lanes relative to `mustHitSection`; current FNF
            # uses lanes 0-3 for player and 4-7 for opponent.
            if not must_hit:
                data = data - 4 if data >= 4 else data + 4
            converted: dict[str, Any] = {"t": timestamp, "d": data}
            if length > 0:
                converted["l"] = length
            # `true` was the old shorthand for an alt animation. There is no
            # compatible custom kind in this asset-only port, so it is deliberately
            # omitted rather than emitting an unsupported field in a current chart.
            result.append(converted)
    return sorted(result, key=lambda value: (value["t"], value["d"]))


def select_sections(song: dict[str, Any]) -> list[dict[str, Any]]:
    notes = song.get("notes")
    if isinstance(notes, list):
        return notes
    if isinstance(notes, dict):
        for difficulty in ("normal", "hard", "easy"):
            if isinstance(notes.get(difficulty), list):
                return notes[difficulty]
    return []


def build_events(song: dict[str, Any]) -> list[dict[str, Any]]:
    events: list[dict[str, Any]] = []
    previous: bool | None = None
    for section in select_sections(song):
        section_notes = section.get("sectionNotes", []) if isinstance(section, dict) else []
        if not section_notes or not isinstance(section_notes[0], list) or not section_notes[0]:
            continue
        must_hit = bool(section.get("mustHitSection", False))
        if must_hit == previous:
            continue
        previous = must_hit
        try:
            timestamp = float(section_notes[0][0])
        except (TypeError, ValueError, IndexError):
            continue
        events.append({"t": timestamp, "e": "FocusCamera", "v": {"char": 0 if must_hit else 1}})
    return events


def build_time_changes(song: dict[str, Any]) -> list[dict[str, Any]]:
    try:
        initial_bpm = float(song.get("bpm", 100))
    except (TypeError, ValueError):
        initial_bpm = 100.0
    changes: list[dict[str, Any]] = [{"t": 0, "b": 0, "bpm": initial_bpm, "bt": [4, 4, 4, 4]}]
    for section in select_sections(song):
        if not isinstance(section, dict) or not section.get("changeBPM"):
            continue
        entries = section.get("sectionNotes", [])
        if not entries or not isinstance(entries[0], list):
            continue
        try:
            changes.append({"t": float(entries[0][0]), "bpm": float(section.get("bpm", initial_bpm))})
        except (TypeError, ValueError, IndexError):
            continue
    return sorted(changes, key=lambda value: value["t"])


def scroll_speeds(song: dict[str, Any], difficulties: list[str]) -> dict[str, float]:
    speed = song.get("speed", 1.0)
    if isinstance(speed, dict):
        return {difficulty: float(speed.get(difficulty, 1.0)) for difficulty in difficulties}
    try:
        return {difficulty: float(speed) for difficulty in difficulties}
    except (TypeError, ValueError):
        return {difficulty: 1.0 for difficulty in difficulties}


def copy_audio(legacy_music: Path, song_id: str, output_song: Path) -> bool:
    """Copy the old mixed vocals into a supported single-vocal FNF layout."""
    title = "".join(part.capitalize() for part in song_id.split("-"))
    # The legacy download uses Title_Inst.ogg, except Tutorial-Remix which uses
    # Tutorial-Remix_Inst.ogg.  Probe rather than rely on a fragile hard-coded map.
    instrumentals = sorted(legacy_music.glob(f"{title}_Inst.ogg")) + sorted(legacy_music.glob(f"{song_id}_Inst.ogg"))
    if not instrumentals:
        candidates = list(legacy_music.glob("*_Inst.ogg"))
        instrumentals = [path for path in candidates if path.stem.lower() == f"{song_id}_inst"]
    if not instrumentals:
        print(f"warning: no instrumental found for {song_id}", file=sys.stderr)
        return False
    output_song.mkdir(parents=True, exist_ok=True)
    shutil.copy2(instrumentals[0], output_song / "Inst.ogg")

    vocal_candidates = sorted(legacy_music.glob(f"{title}_Voices.ogg"))
    if vocal_candidates:
        # Legacy vocals are a single mixed track.  Attach it to BF once so it is
        # audible but not played twice; it can be split in an audio editor later.
        shutil.copy2(vocal_candidates[0], output_song / "Voices-bf.ogg")
    return True


def convert_song(song_id: str, legacy_root: Path, output: Path) -> bool:
    legacy_data = legacy_root / "data" / song_id
    candidates = sorted(legacy_data.glob(f"{song_id}*.json"))
    charts: dict[str, dict[str, Any]] = {}
    for path in candidates:
        difficulty = legacy_difficulty(path, song_id)
        if difficulty is None:
            continue
        parsed = load_json(path)
        if parsed is not None:
            charts[difficulty] = parsed
    if not charts:
        print(f"warning: no readable easy/normal/hard charts for {song_id}", file=sys.stderr)
        return False

    primary = charts.get("normal") or charts.get("hard") or charts.get("easy")
    assert primary is not None
    available = [difficulty for difficulty in DIFFICULTIES if difficulty in charts]
    display_name = str(primary.get("song") or song_id.replace("-", " ").title())
    song_output = output / "data" / "songs" / song_id
    song_output.mkdir(parents=True, exist_ok=True)

    metadata = {
        "version": "2.2.4",
        "songName": display_name,
        "artist": "Mike Geno / Mid-Fight Masses Team",
        "charter": "Original MFM team; converted by migration tool",
        "offsets": {},
        "playData": {
            "songVariations": [],
            "difficulties": available,
            # The executable contains no portable character definitions. Vanilla
            # fallbacks keep every converted song launchable on current FNF.
            "characters": {"player": "bf", "girlfriend": "gf", "opponent": "dad", "playerVocals": ["bf"], "opponentVocals": []},
            "stage": "mainStage",
            "noteStyle": "funkin",
            "ratings": {difficulty: index + 1 for index, difficulty in enumerate(available)},
            "album": "volume1",
        },
        "generatedBy": "tools/migrate_mfm_legacy.py (FNF v0.8.4)",
        "timeChanges": build_time_changes(primary),
        "legacy": {"player1": primary.get("player1"), "player2": primary.get("player2"), "requiresManualVisualPort": True},
    }
    chart = {
        "version": "2.0.0",
        "scrollSpeed": scroll_speeds(primary, available),
        "events": build_events(primary),
        "notes": {difficulty: note_data(charts[difficulty].get("notes")) for difficulty in available},
        "generatedBy": "tools/migrate_mfm_legacy.py (FNF v0.8.4)",
    }
    (song_output / f"{song_id}-metadata.json").write_text(json.dumps(metadata, indent=2) + "\n", encoding="utf-8")
    (song_output / f"{song_id}-chart.json").write_text(json.dumps(chart, indent=2) + "\n", encoding="utf-8")
    return copy_audio(legacy_root / "music", song_id, output / "songs" / song_id)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--legacy-assets", type=Path, default=DEFAULT_LEGACY, help="path to the old assets directory")
    parser.add_argument("--output", type=Path, default=DEFAULT_OUTPUT, help="directory for the current-FNF mod package")
    args = parser.parse_args()

    if not args.legacy_assets.is_dir():
        parser.error(f"legacy assets directory does not exist: {args.legacy_assets}")
    if args.output.exists():
        shutil.rmtree(args.output)
    args.output.mkdir(parents=True)
    polymod = {
        "title": "Mid-Fight Masses (legacy chart port)",
        "description": "Core MFM songs converted for Friday Night Funkin' v0.8.4 mobile.",
        "contributors": [{"name": "Original Mid-Fight Masses team"}, {"name": "Sr-agente208"}],
        "api_version": "0.8.0",
        "mod_version": "0.8.4-mfm.1",
        "license": "See original mod readme and asset licenses.",
    }
    (args.output / "_polymod_meta.json").write_text(json.dumps(polymod, indent=2) + "\n", encoding="utf-8")
    converted = [song_id for song_id in MFM_SONGS if convert_song(song_id, args.legacy_assets, args.output)]
    (args.output / "README.txt").write_text(
        "Generated MFM legacy chart port.\n\n"
        "Includes playable chart/audio conversions only. Custom characters, stages, cutscenes, crossfades, and special note behavior require a manual port because this repository supplied only a compiled 2021 Windows executable.\n"
        f"Converted songs: {', '.join(converted) or '(none)'}\n",
        encoding="utf-8",
    )
    print(f"Created {args.output} ({len(converted)} playable song package(s)).")
    return 0 if converted else 1


if __name__ == "__main__":
    raise SystemExit(main())
