#!/usr/bin/env python3
"""
Verify the Gxulu Village Website.

Checks:
  1. npm run build exits 0
  2. dist/index.html exists
  3. No TODO/FIXME in src/
  4. No localhost in src/
  5. Nav links resolve (if Header.astro exists)
  6. Favicon + OG image exist (if public/ is populated)
  7. Content markdown parses with required frontmatter
  8. status:awaiting entries contain "to be confirmed with elders"
  9. status:confirmed entries have confirmed_by + confirmed_date
"""
from __future__ import annotations
import re, subprocess, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ANSI = re.compile(r"\x1b\[[0-9;]*m")


def safe(s, maxlen=110):
    if not s:
        return ""
    s = ANSI.sub("", str(s))
    if len(s) > maxlen:
        s = s[:maxlen] + "..."
    return "".join(c if (32 <= ord(c) < 127 or c == "\t") else "?" for c in s)


def check(label, ok, detail=""):
    mark = "OK  " if ok else "FAIL"
    print(f"  [{mark}] {label}" + (f" - {detail}" if detail else ""))
    return ok


def main() -> int:
    results = []
    src = ROOT / "src"
    public = ROOT / "public"
    content = ROOT / "src" / "content"

    print("1. Build")
    log = ROOT / "npm_build.log"
    try:
        r = subprocess.run(
            "npm run build > npm_build.log 2>&1",
            shell=True, cwd=str(ROOT), timeout=180,
        )
        rc = r.returncode
    except subprocess.TimeoutExpired:
        rc = 124
    except Exception as e:
        rc = 1
        print(f"  [FAIL] exception: {safe(str(e))}")

    if log.exists():
        for line in log.read_text(encoding="utf-8", errors="ignore").splitlines():
            if ("error" in line.lower() or "ERR" in line) and len(line) < 200:
                print(f"    {safe(line)}")
    results.append(check("npm run build exits 0", rc == 0, f"rc={rc}"))

    print("2. Output")
    results.append(check("dist/index.html exists", (ROOT / "dist" / "index.html").exists()))

    print("3-4. Code hygiene")
    todos, localhosts = [], []
    if src.exists():
        for f in src.rglob("*"):
            if f.is_file() and f.suffix in (".astro", ".css", ".js", ".ts", ".md"):
                text = f.read_text(encoding="utf-8", errors="ignore")
                for i, line in enumerate(text.splitlines(), 1):
                    if "TODO" in line or "FIXME" in line:
                        todos.append(f"{f.relative_to(ROOT)}:{i}")
                if "localhost" in text:
                    localhosts.append(str(f.relative_to(ROOT)))
    results.append(check("no TODO/FIXME in src", not todos, f"{len(todos)} found" if todos else ""))
    for t in todos[:5]:
        print(f"    {safe(t)}")
    results.append(check("no localhost in src", not localhosts, f"{len(localhosts)} files" if localhosts else ""))

    print("5. Nav links")
    header = src / "components" / "Header.astro"
    if header.exists():
        hrefs = re.findall(r'href=["\'](/[^"\']*)["\']', header.read_text(encoding="utf-8", errors="ignore"))
        broken = []
        for href in hrefs:
            slug = href.strip("/")
            if slug and not (src / "pages" / f"{slug}.astro").exists():
                broken.append(href)
        results.append(check("nav links resolve", not broken, f"broken: {broken[:3]}" if broken else ""))
    else:
        print("  [skip] Header.astro not written yet")

    print("6. Public assets")
    if public.exists() and any(public.iterdir()):
        fav = (public / "favicon.svg").exists() or (public / "favicon.ico").exists()
        og = (public / "og-image.png").exists() or (public / "og-image.jpg").exists()
        results.append(check("favicon exists", fav))
        results.append(check("og image exists", og))
    else:
        print("  [skip] public/ not populated yet")

    print("7-9. Content")
    md_files = list(content.rglob("*.md")) if content.exists() else []
    if md_files:
        fm_problems, awaiting_problems, confirmed_problems = [], [], []
        for f in md_files:
            text = f.read_text(encoding="utf-8", errors="ignore")
            if not text.startswith("---"):
                fm_problems.append(f"{f.relative_to(ROOT)}: no frontmatter")
                continue
            end = text.find("---", 3)
            if end == -1:
                fm_problems.append(f"{f.relative_to(ROOT)}: unterminated")
                continue
            fm = text[3:end]
            for field in ("title", "status", "last_reviewed"):
                if field not in fm:
                    fm_problems.append(f"{f.relative_to(ROOT)}: missing {field}")
            if "status: awaiting" in text or 'status: "awaiting"' in text:
                if "to be confirmed with elders" not in text.lower():
                    awaiting_problems.append(str(f.relative_to(ROOT)))
            if "status: confirmed" in text or 'status: "confirmed"' in text:
                if "confirmed_by" not in text or "confirmed_date" not in text:
                    confirmed_problems.append(str(f.relative_to(ROOT)))
        results.append(check("frontmatter complete", not fm_problems, f"{len(fm_problems)} problems" if fm_problems else f"{len(md_files)} files"))
        results.append(check("awaiting entries have margin note", not awaiting_problems, f"{len(awaiting_problems)} problems" if awaiting_problems else ""))
        results.append(check("confirmed entries have attribution", not confirmed_problems, f"{len(confirmed_problems)} problems" if confirmed_problems else ""))
    else:
        print("  [skip] no content yet")

    passed = sum(1 for r in results if r)
    total = len(results)
    print()
    print("=" * 60)
    print(f"  VERIFY: {passed}/{total} checks passed")
    print("=" * 60)
    return 0 if passed == total else 1


if __name__ == "__main__":
    sys.exit(main())