#!/usr/bin/env python3
"""
Batch 05b - Harden content schema against YAML type ambiguity.

Problem (hit twice now):
  - last_reviewed: 2026-12-23  -> YAML parses as Date, schema wanted string
  - founding: 1940             -> YAML parses as number, schema wanted string

Fix:
  Accept both forms. A content editor should never have to know YAML's
  type-inference rules to write an honest entry.

Files:
  src/content.config.ts  (rewrite with unions)

Verifies:
  npm run build exits 0
  dist/churches/index.html exists
"""
from __future__ import annotations
import shutil, subprocess, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def safe(s, maxlen=110):
    if not s:
        return ""
    s = str(s)
    if len(s) > maxlen:
        s = s[:maxlen] + "..."
    return "".join(c if (32 <= ord(c) < 127 or c == "\t") else "?" for c in s)


def step(n, msg):
    print(f"\n-- Step {n} - {msg}")


NEW_CONFIG = '''import { defineCollection, z } from "astro:content";
import { glob } from "astro/loaders";

// Content editors write YAML by hand. YAML turns unquoted dates into
// Date objects and unquoted years into numbers. The schema accepts
// both forms and normalises them, so writing an honest entry never
// requires knowing YAML's rules.
const dateish = z.union([
  z.string(),
  z.date().transform((d) => d.toISOString().slice(0, 10)),
]);

const stringish = z.union([
  z.string(),
  z.number().transform((n) => String(n)),
]);

const baseSchema = z.object({
  title: z.string(),
  status: z.enum(["confirmed", "awaiting", "record"]).default("awaiting"),
  last_reviewed: dateish,
  confirmed_by: z.string().optional(),
  confirmed_date: dateish.optional(),
  summary: z.string().optional(),
});

export const collections = {
  story: defineCollection({
    loader: glob({ pattern: "**/*.md", base: "./src/content/story" }),
    schema: baseSchema,
  }),
  places: defineCollection({
    loader: glob({ pattern: "**/*.md", base: "./src/content/places" }),
    schema: baseSchema.extend({
      location: z.string().optional(),
      why_it_matters: z.string().optional(),
      elder_note: z.string().optional(),
    }),
  }),
  churches: defineCollection({
    loader: glob({ pattern: "**/*.md", base: "./src/content/churches" }),
    schema: baseSchema.extend({
      founding: stringish.optional(),
      early_leaders: z.string().optional(),
    }),
  }),
  people: defineCollection({
    loader: glob({ pattern: "**/*.md", base: "./src/content/people" }),
    schema: baseSchema.extend({
      role: z.string().optional(),
    }),
  }),
};
'''


def main() -> int:
    step(1, "Preflight")
    if not (ROOT / "package.json").exists():
        print("  [FAIL] no package.json")
        return 1
    if not (ROOT / "src" / "content.config.ts").exists():
        print("  [FAIL] content.config.ts missing - run batch 03 first")
        return 1
    print("  [ok] prerequisites")

    step(2, "Rewrite content.config.ts with tolerant schema")
    cfg = ROOT / "src" / "content.config.ts"
    shutil.copy2(cfg, cfg.with_suffix(".ts.bak"))
    print("  [backup] src/content.config.ts.bak")
    cfg.write_text(NEW_CONFIG, encoding="utf-8")
    print(f"  [write] src/content.config.ts ({len(NEW_CONFIG)} chars)")

    step(3, "Build")
    r = subprocess.run(
        "npm run build > npm_build.log 2>&1",
        shell=True, cwd=str(ROOT), timeout=180,
    )
    log = ROOT / "npm_build.log"
    if r.returncode != 0:
        print(f"  [FAIL] build failed (rc={r.returncode})")
        if log.exists():
            for line in log.read_text(encoding="utf-8", errors="ignore").splitlines()[-25:]:
                if line.strip():
                    print(f"    {safe(line)}")
        return 1
    print("  [ok] build succeeded")

    step(4, "Verify churches page built")
    if not (ROOT / "dist" / "churches" / "index.html").exists():
        print("  [FAIL] dist/churches/index.html missing")
        return 1
    print("  [ok] dist/churches/index.html present")

    # Sanity: all four churches actually rendered
    html = (ROOT / "dist" / "churches" / "index.html").read_text(
        encoding="utf-8", errors="ignore"
    )
    needles = ["AFM Church", "Assembly of God", "St Patrick", "Mount Nicholas"]
    missing = [n for n in needles if n not in html]
    if missing:
        print(f"  [FAIL] missing churches: {missing}")
        return 1
    print("  [ok] all 4 churches rendered")

    print()
    print("=" * 60)
    print("  BATCH 05b - COMPLETE - schema is now tolerant")
    print("=" * 60)
    return 0


if __name__ == "__main__":
    sys.exit(main())