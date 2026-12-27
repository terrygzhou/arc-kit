/**
 * ArcKit project-context builder.
 *
 * Returns a markdown string describing the current ArcKit repo state —
 * detected projects, ARC-* artifacts (top-level + subdirectories),
 * vendor profiles, tech notes, external documents, and global policies.
 *
 * Used by:
 *   - arckit-context.mjs        (UserPromptSubmit hook — fires on direct
 *                                user `/arckit:foo ...` prompts)
 *   - inject-agent-context.mjs  (PreToolUse hook on the Agent tool —
 *                                injects context when the LLM dispatches
 *                                an arckit-* subagent that wasn't
 *                                triggered by a user prompt, since
 *                                UserPromptSubmit hooks do NOT fire on
 *                                Agent/Skill tool dispatch)
 *
 * Returns `null` if `projects/` does not exist under the repo root, or
 * if no projects are present. Callers must handle that case.
 */

import { readdirSync } from 'node:fs';
import { join, dirname } from 'node:path';
import { fileURLToPath } from 'node:url';
import { DOC_TYPES, SUBDIR_MAP } from '../config/doc-types.mjs';
import { isDir, isFile, listFilesRecursive, mtimeMs, readText, extractDocType } from './hook-utils.mjs';

function docTypeName(code) {
  return DOC_TYPES[code]?.name || code;
}

export function buildProjectContext(repoRoot) {
  if (!repoRoot) return null;
  const projectsDir = join(repoRoot, 'projects');
  if (!isDir(projectsDir)) return null;

  const pluginRoot = join(dirname(fileURLToPath(import.meta.url)), '..');
  const arckitVersion = readText(join(pluginRoot, 'VERSION'))?.trim() || 'unknown';

  const lines = [];
  lines.push('## ArcKit Project Context (auto-detected by hook)\n');
  lines.push(`Repository: ${repoRoot}`);
  lines.push(`ArcKit Version: ${arckitVersion}\n`);

  const projectEntries = readdirSync(projectsDir)
    .filter(e => isDir(join(projectsDir, e)))
    .sort();

  if (projectEntries.length === 0) return null;

  lines.push(`**${projectEntries.length} project(s) found:**\n`);

  for (const projectName of projectEntries) {
    const projectDir = join(projectsDir, projectName);

    let projectNumber = '';
    const pm = projectName.match(/^(\d{3})-/);
    if (pm) projectNumber = pm[1];

    lines.push(`### ${projectName}`);
    lines.push(`- **Path**: ${projectDir}`);
    if (projectNumber) lines.push(`- **Project ID**: ${projectNumber}`);

    const artifactList = [];
    let artifactCount = 0;
    let newestArtifactMtime = 0;

    for (const f of readdirSync(projectDir).sort()) {
      const fp = join(projectDir, f);
      if (isFile(fp) && f.startsWith('ARC-') && f.endsWith('.md')) {
        const dtype = extractDocType(f) || f;
        const dname = docTypeName(dtype);
        artifactList.push(`  - \`${f}\` (${dname})`);
        artifactCount++;
        const amtime = mtimeMs(fp);
        if (amtime > newestArtifactMtime) newestArtifactMtime = amtime;
      }
    }

    const subdirs = [...new Set(Object.values(SUBDIR_MAP)), 'reviews'];
    for (const subdir of subdirs) {
      const subPath = join(projectDir, subdir);
      if (isDir(subPath)) {
        for (const f of readdirSync(subPath).sort()) {
          const fp = join(subPath, f);
          if (isFile(fp) && f.startsWith('ARC-') && f.endsWith('.md')) {
            const dtype = extractDocType(f) || f;
            const dname = docTypeName(dtype);
            artifactList.push(`  - \`${subdir}/${f}\` (${dname})`);
            artifactCount++;
            const amtime = mtimeMs(fp);
            if (amtime > newestArtifactMtime) newestArtifactMtime = amtime;
          }
        }
      }
    }

    if (artifactCount > 0) {
      lines.push(`- **Artifacts** (${artifactCount}):`);
      lines.push(...artifactList);
    } else {
      lines.push('- **Artifacts**: none');
    }

    const vendorsDir = join(projectDir, 'vendors');
    if (isDir(vendorsDir)) {
      const vendorDirs = [];
      const vendorProfiles = [];
      for (const vname of readdirSync(vendorsDir).sort()) {
        const vpath = join(vendorsDir, vname);
        if (isDir(vpath)) vendorDirs.push(`  - ${vname}`);
        else if (isFile(vpath) && vname.endsWith('-profile.md')) vendorProfiles.push(`  - ${vname}`);
      }
      if (vendorDirs.length > 0 || vendorProfiles.length > 0) {
        lines.push(`- **Vendors** (${vendorDirs.length + vendorProfiles.length}):`);
        lines.push(...vendorProfiles, ...vendorDirs);
      }
    }

    const techNotesDir = join(projectDir, 'tech-notes');
    if (isDir(techNotesDir)) {
      const noteList = [];
      for (const f of readdirSync(techNotesDir).sort()) {
        if (isFile(join(techNotesDir, f)) && f.endsWith('.md')) noteList.push(`  - ${f}`);
      }
      if (noteList.length > 0) {
        lines.push(`- **Tech Notes** (${noteList.length}):`);
        lines.push(...noteList);
      }
    }

    const externalDir = join(projectDir, 'external');
    if (isDir(externalDir)) {
      const extList = [];
      for (const file of listFilesRecursive(externalDir)) {
        if (file.name === 'README.md') continue;
        const extMtime = mtimeMs(file.path);
        if (extMtime > newestArtifactMtime) {
          extList.push(`  - \`${file.relativePath}\` (**NEW** — newer than latest artifact)`);
        } else {
          extList.push(`  - \`${file.relativePath}\``);
        }
      }
      if (extList.length > 0) {
        lines.push(`- **External documents** (${extList.length}) in \`external/\`:`);
        lines.push(...extList);
      }
    }

    lines.push('');
  }

  // Endorsed-Principles register (P1 EP05: keep principles in context).
  // Parses `### EPnn – Title` headings under the `## The Endorsed Principles`
  // section of the canonical 000-global PRIN register, in declaration order.
  // Fail-soft: omitted when the register or its section/entries are absent,
  // so non-PRIN projects produce no additional output.
  const prinFile = findPrinRegister(projectsDir);
  if (prinFile) {
    const epSection = extractPrinciplesSection(prinFile);
    if (epSection.length > 0) {
      lines.push('### Endorsed Principles (000-global PRIN register)');
      for (const e of epSection) {
        lines.push(`  - **${e.id} – ${e.title}**${e.titleLine ? ` — ${e.titleLine}` : ''}`);
      }
      lines.push('');
    }
  }

  const policiesDir = join(projectsDir, '000-global', 'policies');
  if (isDir(policiesDir)) {
    const policyList = [];
    for (const f of readdirSync(policiesDir).sort()) {
      const fp = join(policiesDir, f);
      if (isFile(fp)) policyList.push(`  - \`${f}\``);
    }
    if (policyList.length > 0) {
      lines.push('### Global Policies (000-global/policies/)');
      lines.push(...policyList);
      lines.push('');
    }
  }

  return lines.join('\n');
}

/**
 * Locate the canonical 000-global PRIN register: the latest-version
 * `ARC-000-PRIN-v*.md` file under `projects/000-global/`. Subdirectories
 * are skipped (the register is a top-level file of the 000-global dir).
 * Returns the full path of the newest version, or null when none exists
 * or the directory is unreadable — callers must treat null as "no
 * principles register" and omit the section entirely (fail-soft).
 */
function findPrinRegister(projectsDir) {
  const globalDir = join(projectsDir, '000-global');
  if (!isDir(globalDir)) return null;

  let best = null;
  let bestMtime = -1;
  for (const f of readdirSync(globalDir).sort()) {
    if (!/^ARC-000-PRIN-v\d+(\.\d+)?\.md$/.test(f)) continue;
    const fp = join(globalDir, f);
    if (!isFile(fp)) continue;
    const mtime = mtimeMs(fp);
    if (mtime > bestMtime) {
      bestMtime = mtime;
      best = fp;
    }
  }
  return best;
}

/**
 * Parse the `## The Endorsed Principles` section of a PRIN register file
 * into a compact listing of the endorsed principles, in declaration order.
 *
 * Each `### EPnn – Title` heading (en dash or hyphen) contributes one
 * entry. The first non-blank line after the heading that is not itself a
 * heading is taken as the principle's catchphrase (the convention in the
 * register is an italicised `**catchphrase**` line) and appended after
 * an em-dash, so the context section stays one line per principle.
 *
 * Returns `[]` when the file is unreadable, when it has no
 * `## The Endorsed Principles` section, or when that section contains no
 * `### EP` entries — a missing/empty register never contributes output.
 */
function extractPrinciplesSection(filePath) {
  const text = readText(filePath);
  if (!text) return [];

  const lines = text.split('\n');
  const out = [];
  let inSection = false;

  for (let i = 0; i < lines.length; i += 1) {
    const line = lines[i];

    if (/^##\s+The Endorsed Principles\s*$/.test(line)) {
      inSection = true;
      continue;
    }
    // Any other H2 closes the section (e.g. `## References`).
    if (inSection && /^##\s/.test(line) && !/^###\s/.test(line)) {
      inSection = false;
      continue;
    }
    if (!inSection) continue;

    const m = /^###\s+(EP\d+)\s*[–-]\s*(.*)$/.exec(line);
    if (!m) continue;

    // First non-blank, non-heading line after the heading → catchphrase.
    let titleLine = '';
    for (let j = i + 1; j < lines.length; j += 1) {
      const next = lines[j];
      if (next.trim() === '') continue;
      if (/^#{2,3}\s/.test(next)) break;
      titleLine = next.replace(/\*\*/g, '').trim();
      break;
    }

    out.push({ id: m[1], title: m[2].trim(), titleLine });
  }

  return out;
}
