#!/usr/bin/env node
/**
 * Tests for scripts/check_principle_cites.py and scripts/generate_principle_index.py.
 *
 * Both scripts take the workspace root as an argument (they operate on a
 * per-client workspace tree, not this repo's own tree), so these tests
 * build throwaway fixture trees in a temp dir and invoke the scripts via
 * spawnSync — mirroring scanner-reference-guard.test.mjs's spawnSync pattern.
 *
 * Matrix:
 *   LINTER
 *     - SKIP when no global register (this repo's own tree)
 *     - exit 0 + "OK" when all EP cites resolve
 *     - exit 1 + [error] lines for dangling EP cites (file:line context)
 *     - register exemption: ARC-00*-PRIN*.md files are never scanned
 *     - register present but zero ### EPNN headings -> exit 1 clear error
 *     - multi-digit ids: EP013 is not read as EP01+"3"; EP013 resolves when EP01..EP13 exist
 *   GENERATOR
 *     - SKIP when no global register
 *     - writes .arckit/ep-index.json with id+name pairs in heading order
 *     - zero-EP register -> exit 1 clear error
 *
 * The no-global-register (SKIP) case is exercised by pointing the scripts at
 * a root with no projects/000-global at all — the matrix requirement that the
 * SKIP path is tested even when no EPs are parseable.
 *
 * Run with: node tests/plugin/principle-cites.test.mjs
 */

import { test } from 'node:test';
import assert from 'node:assert/strict';
import { spawnSync } from 'node:child_process';
import {
  mkdtempSync,
  writeFileSync,
  mkdirSync,
  rmSync,
  readFileSync,
  existsSync,
} from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { fileURLToPath } from 'node:url';

// Repo root = two levels up from this test file (tests/plugin/ → repo root).
const REPO_ROOT = join(fileURLToPath(new URL('..', import.meta.url)), '..');
const LINTER = join(REPO_ROOT, 'scripts/check_principle_cites.py');
const GENERATOR = join(REPO_ROOT, 'scripts/generate_principle_index.py');

// A minimal global register with 3 EP headings. The em dash (–, U+2013)
// matches the register's canonical heading style.
const REGISTER_MD = [
  '# Global Architecture Principles Register (EP)',
  '',
  '## Endorsed Principles',
  '',
  '### EP01 – Business First',
  '',
  'Body of EP01…',
  '',
  '### EP05 – Cloud First',
  '',
  'Body of EP05…',
  '',
  '### EP10 – Internet-Scale NFRs',
  '',
  'Body of EP10…',
  '',
].join('\n');

function makeWorkspace(overrides = {}) {
  const root = mkdtempSync(join(tmpdir(), 'arckit-ep-'));
  const globalDir = join(root, 'projects/000-global');
  const p1 = join(root, 'projects/001');
  mkdirSync(globalDir, { recursive: true });
  mkdirSync(p1, { recursive: true });
  if (overrides.hasRegister !== false) {
    writeFileSync(join(globalDir, 'ARC-000-PRIN-v1.0.md'), overrides.registerMd ?? REGISTER_MD);
  }
  for (const [rel, content] of Object.entries(overrides.files ?? {})) {
    const target = join(root, rel);
    mkdirSync(join(target, '..'), { recursive: true });
    writeFileSync(target, content);
  }
  return root;
}

function runPython(script, root, extraArgs = []) {
  return spawnSync('python3', [script, root, ...extraArgs], { encoding: 'utf8' });
}

// ---------------------------------------------------------------------------
// LINTER
// ---------------------------------------------------------------------------

test('linter: SKIP when no global EP register present', () => {
  // No 000-global dir at all — the per-client workspace takes the SKIP path.
  const root = mkdtempSync(join(tmpdir(), 'arckit-ep-skip-'));
  mkdirSync(join(root, 'projects/001'), { recursive: true });
  writeFileSync(join(root, 'projects/001/DOC.md'), 'EP05 cite with no register\n');
  try {
    const r = runPython(LINTER, root);
    assert.equal(r.status, 0, `expected SKIP exit 0, got ${r.status}\n${r.stderr}`);
    assert.match(r.stdout, /SKIP \(no global EP register found\)/);
  } finally {
    rmSync(root, { recursive: true, force: true });
  }
});

test('linter: SKIP when projects/ has no 000-global subdirectory', () => {
  // projects/ exists but the global register path is absent — still SKIP.
  const root = mkdtempSync(join(tmpdir(), 'arckit-ep-skip2-'));
  mkdirSync(join(root, 'projects/002'), { recursive: true });
  writeFileSync(join(root, 'projects/002/ARC-002-REQ-v1.0.md'), 'EP01 cite\n');
  try {
    const r = runPython(LINTER, root);
    assert.equal(r.status, 0);
    assert.match(r.stdout, /SKIP \(no global EP register found\)/);
  } finally {
    rmSync(root, { recursive: true, force: true });
  }
});

test('linter: OK when all EP cites resolve to the global register', () => {
  const root = makeWorkspace({
    files: {
      'projects/001/ARC-001-REQ-v1.0.md':
        'Must follow EP01 (Business First) and EP05 (Cloud First).\nAlso EP10.\n',
      'projects/002/DOC.md': 'EP01 EP05 EP10 all good\n',
    },
  });
  try {
    const r = runPython(LINTER, root);
    assert.equal(r.status, 0, `expected OK exit 0, got ${r.status}\n${r.stderr}`);
    assert.match(r.stdout, /OK  \d+ file\(s\) scanned; all EP cites resolve/);
  } finally {
    rmSync(root, { recursive: true, force: true });
  }
});

test('linter: dangling EP cite fails with file:line context on stderr', () => {
  const root = makeWorkspace({
    files: {
      'projects/001/ARC-001-REQ-v1.0.md':
        'Good EP01 cite.\nBad EP99 cite not in register.\n',
    },
  });
  try {
    const r = runPython(LINTER, root);
    assert.equal(r.status, 1, `expected exit 1, got ${r.status}\n${r.stderr}`);
    assert.match(
      r.stderr,
      /ARC-001-REQ-v1\.0\.md:2: EP cite 'EP99' not in global register/,
    );
    assert.match(r.stderr, /dangling EP citation/);
  } finally {
    rmSync(root, { recursive: true, force: true });
  }
});

test('linter: register-named files (ARC-00*-PRIN*.md) are exempt from scanning', () => {
  const root = makeWorkspace({
    files: {
      // A project-level register keeps its own numbering (SPP P9/P10 style)
      // and may cite EP ids that are not in the global set; it must not fail.
      'projects/001/ARC-001-PRIN-v1.0.md':
        'P9 Partner-Ready Service Design\nEP99 cited from a project register — exempt\n',
      'projects/001/ARC-001-REQ-v1.0.md': 'EP01\n',
    },
  });
  try {
    const r = runPython(LINTER, root);
    assert.equal(r.status, 0, `expected exemption, got ${r.status}\n${r.stderr}`);
    assert.match(r.stdout, /OK  1 file\(s\) scanned/);
  } finally {
    rmSync(root, { recursive: true, force: true });
  }
});

test('linter: register present but zero ### EPNN headings -> exit 1 clear error', () => {
  const root = makeWorkspace({
    registerMd: '# Global PRIN register\n\n### Crosswalk section only, no EP headings\n',
    files: { 'projects/001/DOC.md': 'EP01\n' },
  });
  try {
    const r = runPython(LINTER, root);
    assert.equal(r.status, 1, `expected exit 1, got ${r.status}\n${r.stderr}`);
    assert.match(r.stderr, /no '### EPNN' headings found/);
    assert.match(r.stderr, /fix the register/);
  } finally {
    rmSync(root, { recursive: true, force: true });
  }
});

test('linter: EP013 is not read as EP01 + "3" (digit-boundary guard)', () => {
  // EP013 must not be split into EP01 (valid) + "3". The lookbehind/\\b
  // guard means "EP013" is a single token resolving to EP013 (not in the 3-EP
  // fixture register), so it must fail as a dangling cite named EP013.
  const root = makeWorkspace({
    files: { 'projects/001/DOC.md': 'Cites EP013 (thirteen), not EP01 plus 3.\n' },
  });
  try {
    const r = runPython(LINTER, root);
    assert.equal(r.status, 1, `expected EP013 dangling, got ${r.status}\n${r.stderr}`);
    assert.match(r.stderr, /EP cite 'EP013'/);
    assert.doesNotMatch(r.stderr, /EP cite 'EP01'/);
  } finally {
    rmSync(root, { recursive: true, force: true });
  }
});

test('linter: EP013 resolves when the register defines EP13 (multi-digit ok)', () => {
  const root = makeWorkspace({
    registerMd: REGISTER_MD.replace(
      '### EP10 – Internet-Scale NFRs',
      '### EP10 – Internet-Scale NFRs\n\n### EP13 – Thirteenth Principle',
    ),
    files: { 'projects/001/DOC.md': 'Cites EP013 which is defined.\n' },
  });
  try {
    const r = runPython(LINTER, root);
    assert.equal(r.status, 0, `expected OK, got ${r.status}\n${r.stderr}`);
    assert.match(r.stdout, /OK/);
  } finally {
    rmSync(root, { recursive: true, force: true });
  }
});

// ---------------------------------------------------------------------------
// GENERATOR
// ---------------------------------------------------------------------------

test('generator: SKIP when no global EP register present', () => {
  const root = mkdtempSync(join(tmpdir(), 'arckit-ep-gen-skip-'));
  mkdirSync(join(root, 'projects/001'), { recursive: true });
  try {
    const r = runPython(GENERATOR, root);
    assert.equal(r.status, 0, `expected SKIP exit 0, got ${r.status}\n${r.stderr}`);
    assert.match(r.stdout, /SKIP \(no global EP register found\)/);
    assert.equal(existsSync(join(root, '.arckit/ep-index.json')), false,
      'no index file may be written on the SKIP path');
  } finally {
    rmSync(root, { recursive: true, force: true });
  }
});

test('generator: writes .arckit/ep-index.json with ordered id+name pairs', () => {
  const root = makeWorkspace();
  try {
    const r = runPython(GENERATOR, root);
    assert.equal(r.status, 0, `expected OK, got ${r.status}\n${r.stderr}`);
    assert.match(r.stdout, /OK  .*\.arckit\/ep-index\.json/);
    const outPath = join(root, '.arckit/ep-index.json');
    assert.equal(existsSync(outPath), true);
    const index = JSON.parse(readFileSync(outPath, 'utf8'));
    assert.equal(index.count, 3);
    assert.deepEqual(
      index.principles.map((p) => p.id),
      ['EP01', 'EP05', 'EP10'],
      'id order must follow heading order',
    );
    assert.equal(index.principles[0].name, 'Business First');
    assert.equal(index.principles[2].name, 'Internet-Scale NFRs');
    assert.match(index.generated, /^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}\+00:00$/);
    assert.equal(index.source, 'projects/000-global/ARC-000-PRIN-v1.0.md');
  } finally {
    rmSync(root, { recursive: true, force: true });
  }
});

test('generator: zero-EP register -> exit 1 clear error, no index written', () => {
  const root = makeWorkspace({
    registerMd: '# Global PRIN register\n\n### Crosswalk only, no EPNN headings\n',
  });
  try {
    const r = runPython(GENERATOR, root);
    assert.equal(r.status, 1, `expected exit 1, got ${r.status}\n${r.stderr}`);
    assert.match(r.stderr, /no '### EPNN' headings found/);
    assert.equal(existsSync(join(root, '.arckit/ep-index.json')), false,
      'no index may be written when the register has zero EPs');
  } finally {
    rmSync(root, { recursive: true, force: true });
  }
});

test('generator: multi-digit EP13 heading is captured whole', () => {
  const root = makeWorkspace({
    registerMd: REGISTER_MD + '\n### EP13 – Thirteenth Principle\n',
  });
  try {
    const r = runPython(GENERATOR, root);
    assert.equal(r.status, 0);
    const index = JSON.parse(readFileSync(join(root, '.arckit/ep-index.json'), 'utf8'));
    assert.equal(index.count, 4);
    assert.deepEqual(
      index.principles.map((p) => p.id),
      ['EP01', 'EP05', 'EP10', 'EP13'],
    );
  } finally {
    rmSync(root, { recursive: true, force: true });
  }
});
