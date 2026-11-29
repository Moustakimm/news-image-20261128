// main.ts — entrypoint for the news-image-20261128 entry.
// Copies the repository's entry.png to /output/entry.png (or to the
// directory named by MAKEFUN_OUTPUT_DIR when that variable is set).
// Deterministic by construction: the output bytes are exactly the
// committed image bytes, so both runs write identical files — the
// program never re-renders, it only copies the finished broadsheet.
// No network access, no randomness, no reading outside this repository.
import { copyFileSync, mkdirSync } from "node:fs";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";

const here = dirname(fileURLToPath(import.meta.url));
const outDir = process.env.MAKEFUN_OUTPUT_DIR ?? "/output";
mkdirSync(outDir, { recursive: true });
copyFileSync(join(here, "entry.png"), join(outDir, "entry.png"));
