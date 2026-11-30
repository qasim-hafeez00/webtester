"""Build the double-anonymous artifact for the ISSTA submission (Data Availability).

    python scripts/make_artifact.py <out_dir>        # e.g. build  (build/ is gitignored)

Copies every tracked file plus the run folders (runs/) into <out_dir>/webtester-artifact, replaces identifying
strings in text files, leaves out files that only concern the course or the supervisor, and writes
<out_dir>/webtester-artifact.zip. It then scans the copy and fails if an identifying string or an API key is left.
Upload the zip by hand (anonymous.4open.science or a Zenodo draft without author names).

The identifying strings are NOT in this file (it is part of the artifact): they are read from `.anon_terms`
(gitignored), one rule per line, `<regex> => <replacement>`, matched case-insensitively. Lines starting with # are
comments. Every regex is also used by the final scan.
"""
import re
import shutil
import subprocess
import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TERMS = ROOT / ".anon_terms"
LEAVE_OUT = {"docs/project_guide.md", "docs/project_guide_PLAN.md", ".anon_terms"}  # course and supervisor documents
LEAVE_OUT_DIRS = ("paper/", ".claude/", "docs/upstream_reports/")  # paper submitted separately; reports name the author
GENERIC = [  # links to upstream reports filed under the author's accounts
    (r"https?://(github\.com|codeberg\.org)/[\w.-]+/[\w.-]+/(issues|pull)/\d+", "<upstream report link removed for review>"),
]
KEY = r"AIza[0-9A-Za-z_-]{20,}"  # Gemini API keys must never be in the artifact
TEXT_EXT = {".py", ".md", ".toml", ".json", ".jsonl", ".txt", ".log", ".tex", ".bib", ".yml", ".yaml", ".sh", ".ps1",
            ".cmd", ".js", ".ts", ".html", ".css", ".java", ".xml", ".sql", ".csv", ".php", ".example",
            ".cfg", ".ini", ".twig", ".tpl", ".gitignore", ".gitattributes", ""}


def load_terms() -> list[tuple[str, str]]:
    if not TERMS.exists():
        sys.exit(f"missing {TERMS.name}: one '<regex> => <replacement>' per line (see this script's docstring)")
    rules = []
    for line in TERMS.read_text(encoding="utf-8").splitlines():
        if line.strip() and not line.lstrip().startswith("#"):
            pat, _, rep = line.partition("=>")
            rules.append((pat.strip(), rep.strip()))
    return rules


def tracked() -> list[str]:
    out = subprocess.run(["git", "ls-files", "-z"], cwd=ROOT, capture_output=True, check=True).stdout
    return [p for p in out.decode("utf-8").split("\0") if p]


def runs() -> list[str]:
    base = ROOT / "runs"
    return [p.relative_to(ROOT).as_posix() for p in base.rglob("*") if p.is_file()] if base.exists() else []


def keep(rel: str) -> bool:
    return rel not in LEAVE_OUT and not rel.startswith(LEAVE_OUT_DIRS) and not rel.endswith(".env")


def main() -> None:
    terms = load_terms()
    subs = terms + GENERIC
    check = re.compile("|".join(f"(?:{p})" for p, _ in terms) + f"|{KEY}", re.I)
    out = Path(sys.argv[1]).resolve() / "webtester-artifact"
    if out.exists():
        shutil.rmtree(out)
    files = [r for r in tracked() + runs() if keep(r)]
    left = []
    for rel in files:
        src, dst = ROOT / rel, out / rel
        if not src.is_file():
            continue
        dst.parent.mkdir(parents=True, exist_ok=True)
        if src.suffix.lower() in TEXT_EXT:
            try:
                text = src.read_text(encoding="utf-8")
            except UnicodeDecodeError:
                text = None
            if text is not None:
                for pat, rep in subs:
                    text = re.sub(pat, rep, text, flags=re.I)
                if check.search(text):
                    left.append(rel)
                dst.write_text(text, encoding="utf-8", newline="")
                continue
        data = src.read_bytes()
        if check.search(data.decode("latin-1")):
            left.append(rel + " (binary)")
        shutil.copyfile(src, dst)
    if left:
        print("identifying strings left in:", *left[:30], sep="\n  ")
        sys.exit(1)
    z = out.parent / "webtester-artifact.zip"
    with zipfile.ZipFile(z, "w", zipfile.ZIP_DEFLATED) as zf:
        for p in sorted(out.rglob("*")):
            if p.is_file():
                zf.write(p, p.relative_to(out.parent).as_posix())
    print(f"{len(files)} files -> {z} ({z.stat().st_size / 1e6:.1f} MB); scan clean")


if __name__ == "__main__":
    main()
