"""Source size of the subject applications, one counter for all three (paper Table tab:subjects).

    python scripts/count_loc.py <dir> [<dir> ...]

Counts non-blank lines of first-party source files (PHP, JS/TS, templates, styles), skipping third-party
dependencies, tests, built or minified assets, caches and translations. The app sources are copied out of the
benchmark images (BookStack: solidnerd/bookstack:25.2.1 /var/www/bookstack; PrestaShop: prestashop-webapp
/var/www/html) or taken from apps/realworld (Conduit back end and front end src/).
"""
import os
import sys

EXT = {".php", ".js", ".mjs", ".ts", ".tsx", ".vue", ".twig", ".tpl", ".html", ".css", ".scss", ".less"}
SKIP_DIRS = {"vendor", "node_modules", "tests", "test", "__tests__", "e2e", "dist", "build", "public", "cache",
             "var", "translations", "lang", "localization", ".git", "storage", "upload", "download", "img"}


def count(root: str) -> tuple[int, int, dict]:
    files = lines = 0
    by_ext: dict[str, int] = {}
    for d, dirs, names in os.walk(root):
        dirs[:] = [x for x in dirs if x not in SKIP_DIRS]
        for n in names:
            ext = os.path.splitext(n)[1].lower()
            if ext not in EXT or ".min." in n or n.endswith((".spec.ts", ".test.ts", ".test.js", ".d.ts")):
                continue
            try:
                with open(os.path.join(d, n), encoding="utf-8", errors="replace") as f:
                    k = sum(1 for line in f if line.strip())
            except OSError:
                continue
            files += 1
            lines += k
            by_ext[ext] = by_ext.get(ext, 0) + k
    return files, lines, by_ext


if __name__ == "__main__":
    total = 0
    for root in sys.argv[1:]:
        f, n, by = count(root)
        total += n
        top = ", ".join(f"{e} {v}" for e, v in sorted(by.items(), key=lambda x: -x[1])[:5])
        print(f"{root}: {f} files, {n} non-blank lines ({top})")
    if len(sys.argv) > 2:
        print("total", total)
