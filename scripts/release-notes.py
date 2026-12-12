#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
release-notes.py — Notas de release de GitHub desde CHANGELOG.md (dbv-specs-ops).

Extrae la sección `## [X.Y.Z]` del CHANGELOG (inglés primero si existe CHANGELOG.en.md junto a él,
y el español debajo) y, opcionalmente, crea el Release de GitHub
con `gh`. Solo librería estándar (Python 3.8+). Un tag de git NO es un Release: este script
cubre ese paso de la fase Ship.

Uso (desde la raíz del repositorio):
  python scripts/release-notes.py v3.1.0                 # imprime las notas
  python scripts/release-notes.py v3.1.0 --create        # crea el Release (el tag debe estar subido)
  python scripts/release-notes.py --all --create         # releases de todos los tags que falten
  python scripts/release-notes.py v3.1.0 --publish       # saca el Release de borrador y lo deja como Latest
  python scripts/release-notes.py v3.1.0 --publish --expect .msi,.dmg,.AppImage   # exige esos instaladores

`--publish` es el último paso cuando el CI crea el Release como borrador (docs/NATIVE_APPS_RELEASE_CI.md):
comprueba que los workflows del tag han terminado bien y que están los ficheros esperados, publica y verifica.

Códigos de salida: 0 correcto · 1 error (sin sección, sin gh, tag no subido…).
"""
import argparse
import json
import os
import re
import subprocess
import sys

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")

SEMVER = re.compile(r"^v?(\d+)\.(\d+)\.(\d+)$")


def run(args, input_bytes=None):
    """Ejecuta un comando y devuelve (código, stdout, stderr) sin lanzar si falta el binario."""
    result = (127, "", f"no se encuentra «{args[0]}»")
    try:
        p = subprocess.run(args, input=input_bytes, capture_output=True)
        result = (p.returncode, p.stdout.decode("utf-8", "replace"), p.stderr.decode("utf-8", "replace"))
    except FileNotFoundError:
        pass
    return result


def section(changelog_text, version):
    """Devuelve el cuerpo de `## [version]` hasta el siguiente `## ` o separador `---`."""
    lines = changelog_text.splitlines()
    head = re.compile(r"^##\s*\[" + re.escape(version) + r"\]")
    start = next((i for i, l in enumerate(lines) if head.match(l)), None)
    if start is None:
        return None
    body = []
    for l in lines[start + 1:]:
        if l.startswith("## ") or l.strip() == "---":
            break
        body.append(l)
    return "\n".join(body).strip() or None


def repo_url():
    code, out, _ = run(["git", "remote", "get-url", "origin"])
    if code != 0:
        return None
    url = out.strip()
    url = re.sub(r"^git@github\.com:", "https://github.com/", url)
    return re.sub(r"\.git$", "", url)


def git_root_rel(path):
    """Ruta del fichero relativa a la raíz del repo (para el enlace al CHANGELOG)."""
    code, out, _ = run(["git", "rev-parse", "--show-toplevel"])
    if code != 0:
        return path.replace(os.sep, "/")
    return os.path.relpath(os.path.abspath(path), out.strip()).replace(os.sep, "/")


def one_notes(tag, changelog, english):
    """Notas de un solo idioma a partir de un CHANGELOG, con enlace a ese fichero en el tag."""
    with open(changelog, encoding="utf-8") as f:
        body = section(f.read(), tag.lstrip("v"))
    url = repo_url()
    if body and url:
        link = f"{url}/blob/{tag}/{git_root_rel(changelog)}"
        label = "Full details in the" if english else "Detalle completo en el"
        body += "\n\n" + f"{label} [CHANGELOG]({link})."
    return body


def notes_for(tag, changelog):
    """Inglés primero (si existe CHANGELOG.en.md con la sección) y el español debajo."""
    es = one_notes(tag, changelog, english=False)
    en_path = changelog[:-3] + ".en.md" if changelog.endswith(".md") else changelog + ".en"
    en = one_notes(tag, en_path, english=True) if os.path.isfile(en_path) else None
    body = en or es
    if en and es:
        body = en + "\n\n---\n\n## Versión en español\n\n" + es
    return body + "\n" if body else None


def remote_tags():
    code, out, err = run(["git", "ls-remote", "--tags", "origin"])
    if code != 0:
        return None
    return {m.group(1) for l in out.splitlines() if (m := re.search(r"refs/tags/([^\^]+)$", l))}


def gh_json(args):
    """Salida JSON de `gh`, o None si falla."""
    code, out, _ = run(["gh"] + args)
    try:
        data = json.loads(out) if code == 0 else None
    except ValueError:
        data = None
    return data


def existing_releases():
    """{tag: es_borrador}. Un borrador NO es un Release publicado: nadie lo ve salvo el dueño del repo."""
    data = gh_json(["release", "list", "--limit", "500", "--json", "tagName,isDraft"])
    return {r["tagName"]: r["isDraft"] for r in data or []}


def draft_message(tag):
    """Aviso único para un Release que sigue en borrador."""
    return f"ERROR: {tag} sigue en BORRADOR (no es público). Publícalo con: release-notes.py {tag} --publish"


def tag_commit(tag):
    """Commit al que apunta el tag en el remoto (el pelado `^{}` si es anotado), o cadena vacía."""
    _, out, _ = run(["git", "ls-remote", "--tags", "origin", f"refs/tags/{tag}", f"refs/tags/{tag}^{{}}"])
    lines = [l.split() for l in out.splitlines() if l.strip()]
    peeled = [sha for sha, ref in lines if ref.endswith("^{}")]
    return (peeled or [sha for sha, _ in lines] or [""])[0]


def workflow_problems(sha):
    """Workflows del commit sin terminar o fallidos. Cuenta solo la última ejecución de cada uno."""
    runs = gh_json(["run", "list", "--commit", sha, "--limit", "100", "--json", "workflowName,status,conclusion,createdAt"])
    latest = {}
    for r in sorted(runs or [], key=lambda r: r["createdAt"]):
        latest[r["workflowName"]] = r
    problems = ["no se pudo consultar el CI con gh"] if runs is None else []
    for name, r in sorted(latest.items()):
        if r["status"] != "completed":
            problems.append(f"«{name}» aún no ha terminado ({r['status']})")
        elif r["conclusion"] not in ("success", "skipped", "neutral"):
            problems.append(f"«{name}» terminó en {r['conclusion']}")
    return problems


def missing_assets(assets, expected):
    """Terminaciones pedidas con --expect que no tiene ningún fichero del Release."""
    return [e for e in expected if not any(a.lower().endswith(e.lower()) for a in assets)]


def publish(a, tag):
    """Saca un Release de borrador, lo marca Latest si es la versión más alta y lo verifica."""
    info = gh_json(["release", "view", tag, "--json", "isDraft,assets"])
    pushed = remote_tags() or set()
    if info is None or tag not in pushed:
        print(f"ERROR: {tag} no tiene Release o su tag no está en el remoto. ¿Ha terminado el CI? ¿Has hecho el push?",
              file=sys.stderr)
        return 1
    names = [x["name"] for x in info["assets"]]
    problems = workflow_problems(tag_commit(tag))
    problems += [f"falta un fichero «{e}»" for e in missing_assets(names, [e.strip() for e in a.expect.split(",") if e.strip()])]
    print(f"{tag}: {'borrador' if info['isDraft'] else 'publicado'} · {len(names)} fichero(s): {', '.join(names) or 'ninguno'}")
    if problems:
        print("ERROR: no se publica:\n  - " + "\n  - ".join(problems), file=sys.stderr)
        return 1
    highest = max((semver_key(t) for t in pushed if semver_key(t)), default=None)
    latest = semver_key(tag) is not None and semver_key(tag) == highest
    notes = None if a.keep_notes or not info["isDraft"] else notes_for(tag, a.changelog)
    args = ["gh", "release", "edit", tag, "--draft=false", "--latest" if latest else "--latest=false"]
    _, _, err = run(args + (["--notes-file", "-"] if notes else []), notes.encode("utf-8") if notes else None)
    after = gh_json(["release", "view", tag, "--json", "isDraft"])
    top = gh_json(["release", "view", "--json", "tagName"])
    done = bool(after) and not after["isDraft"] and (not latest or (top or {}).get("tagName") == tag)
    print(f"OK    {tag} publicado{' como Latest' if latest else ''}" if done
          else f"ERROR {tag} no ha quedado publicado{' como Latest' if latest else ''} — {err.strip()}")
    return 0 if done else 1


def create(tag, notes, latest):
    flag = "--latest" if latest else "--latest=false"
    code, out, err = run(["gh", "release", "create", tag, "--title", tag, "--notes-file", "-", flag],
                         notes.encode("utf-8"))
    print(("OK    " if code == 0 else "ERROR ") + tag + ("" if code == 0 else f" — {err.strip()}"))
    return code == 0


def semver_key(tag):
    m = SEMVER.match(tag)
    return tuple(int(x) for x in m.groups()) if m else None


def release_one(a):
    """Imprime o crea el Release de una versión. Devuelve el código de salida."""
    tag = a.tag if a.tag.startswith("v") else "v" + a.tag
    notes = notes_for(tag, a.changelog)
    if notes is None:
        print(f"ERROR: {a.changelog} no tiene la sección [{tag.lstrip('v')}]", file=sys.stderr)
        return 1
    if not a.create:
        print(notes)
        return 0
    pushed = remote_tags()
    if pushed is None or tag not in pushed:
        print(f"ERROR: el tag {tag} no está en el remoto; haz `git push origin {tag}` antes "
              "(gh lo crearía en la cabeza de la rama por defecto).", file=sys.stderr)
        return 1
    have = existing_releases()
    if have.get(tag):
        print(draft_message(tag), file=sys.stderr)
        return 1
    if tag in have:
        print(f"SKIP  {tag} (ya tiene Release)")
        return 0
    highest = max((semver_key(t) for t in pushed if semver_key(t)), default=None)
    return 0 if create(tag, notes, semver_key(tag) == highest) else 1


def release_all(a):
    """Recorre los tags semver sin Release, del más antiguo al más reciente."""
    pushed = remote_tags() or set()
    tags = sorted((t for t in pushed if semver_key(t)), key=semver_key)
    have = existing_releases()
    drafts = [t for t in tags if have.get(t)]
    for tag in drafts:
        print(draft_message(tag), file=sys.stderr)
    ok = not drafts
    for tag in (t for t in tags if t not in have):
        notes = notes_for(tag, a.changelog)
        if notes is None:
            print(f"SKIP  {tag} (sin sección en el CHANGELOG)")
        elif not a.create:
            print(f"PEND  {tag}")
        else:
            ok = create(tag, notes, tag == tags[-1]) and ok
    return 0 if ok else 1


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("tag", nargs="?", help="Versión (v3.1.0 o 3.1.0)")
    ap.add_argument("--all", action="store_true", help="Todos los tags semver sin Release")
    ap.add_argument("--create", action="store_true", help="Crea el Release con gh (si no, solo imprime)")
    ap.add_argument("--publish", action="store_true", help="Publica un Release que está en borrador y lo deja como Latest")
    ap.add_argument("--expect", default="", metavar="EXT,EXT", help="Con --publish: terminaciones de fichero obligatorias")
    ap.add_argument("--keep-notes", action="store_true", help="Con --publish: conserva las notas escritas en el borrador")
    ap.add_argument("--changelog", default="CHANGELOG.md", help="Ruta del CHANGELOG (por defecto CHANGELOG.md)")
    a = ap.parse_args()
    if not a.tag and not a.all:
        print("ERROR: indica una versión o --all", file=sys.stderr)
        return 2
    if a.publish and (a.all or a.create or not a.tag):
        print("ERROR: --publish necesita una versión y no se combina con --all ni --create", file=sys.stderr)
        return 2
    if not os.path.isfile(a.changelog):
        print(f"ERROR: no existe {a.changelog}", file=sys.stderr)
        return 1
    if a.publish:
        return publish(a, a.tag if a.tag.startswith("v") else "v" + a.tag)
    return release_all(a) if a.all else release_one(a)


if __name__ == "__main__":
    sys.exit(main())
