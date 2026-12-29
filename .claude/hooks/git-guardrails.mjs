#!/usr/bin/env node
// Git guardrails for Claude Code (PreToolUse on Bash and PowerShell). Optional and not switched on: see ../template/OPTIONAL-TOOLS.md.
// It is a safety net against mistakes, not a security boundary.
// Deny: force push (--force, -f, --force-with-lease, --mirror, +refspec), push to main/master/develop,
//       reset --hard, clean -f*, checkout -- . / checkout ., restore . (also --staged .), branch -D,
//       stash drop/clear, filter-branch, filter-repo.
// Ask:  any other push, rebase, commit --amend.
// Everything else: no output, normal permission flow.
// Fails OPEN: unreadable input is allowed and logged to stderr, so a hook bug never blocks all shell work.
// Test: echo '{"tool_name":"Bash","tool_input":{"command":"git push -f"}}' | node git-guardrails.mjs

const PROTECTED = new Set(['main', 'master', 'develop']);

function tokenize(s) {
  const out = []; let cur = ''; let q = null; let has = false;
  for (let i = 0; i < s.length; i++) {
    const c = s[i];
    if (q) {
      if (c === q) { q = null; } else if (c === '\\' && q === '"' && i + 1 < s.length && s[i + 1] === '"') { cur += '"'; i++; } else { cur += c; }
    } else if (c === '"' || c === "'") { q = c; has = true; }
    else if (/\s/.test(c)) { if (has || cur) out.push(cur); cur = ''; has = false; }
    else { cur += c; has = true; }
  }
  if (has || cur) out.push(cur);
  return out;
}

// Split on && || ; | & (background) and newlines, outside quotes.
function segments(s) {
  const out = []; let cur = ''; let q = null;
  for (let i = 0; i < s.length; i++) {
    const c = s[i];
    if (q) { cur += c; if (c === q) q = null; continue; }
    if (c === '"' || c === "'") { q = c; cur += c; continue; }
    if (c === ';' || c === '\n' || c === '|') { out.push(cur); cur = ''; if (s[i + 1] === '|') i++; continue; }
    if (c === '&' && s[i + 1] === '&') { out.push(cur); cur = ''; i++; continue; }
    cur += c;
  }
  out.push(cur);
  return out.map(x => x.trim()).filter(Boolean);
}

const isGit = t => /(^|[\\/])git(\.exe)?$/i.test(t);

function checkGit(args) {
  // skip global options before the subcommand
  let i = 0;
  while (i < args.length && args[i].startsWith('-')) {
    if (['-C', '-c', '--git-dir', '--work-tree', '--namespace'].includes(args[i])) i += 2; else i += 1;
  }
  const sub = args[i]; const rest = args.slice(i + 1);
  const has = f => rest.includes(f);
  if (!sub) return null;
  switch (sub) {
    case 'push': {
      for (const a of rest) {
        if (a === '--force' || a === '-f' || a === '--mirror' || a.startsWith('--force-with-lease') || a.startsWith('--force-if-includes'))
          return ['deny', `git push with ${a} rewrites remote history`];
        if (/^-[a-zA-Z]*f[a-zA-Z]*$/.test(a)) return ['deny', `git push with ${a} (force) rewrites remote history`];
      }
      const refs = rest.filter(a => !a.startsWith('-'));
      for (const r of refs.slice(1)) {
        if (r.startsWith('+')) return ['deny', `git push with +refspec ${r} is a force push`];
        const target = (r.includes(':') ? r.split(':').pop() : r).replace(/^refs\/heads\//, '');
        if (PROTECTED.has(target)) return ['deny', `git push to protected branch ${target}`];
      }
      return ['ask', 'git push: confirm remote, branch and commits'];
    }
    case 'reset':
      if (has('--hard')) return ['deny', 'git reset --hard discards uncommitted work'];
      return null;
    case 'clean':
      if (rest.some(a => a === '--force' || /^-[a-zA-Z]*f/.test(a))) return ['deny', 'git clean -f deletes untracked files'];
      return null;
    case 'checkout': {
      const dd = rest.indexOf('--');
      const paths = dd >= 0 ? rest.slice(dd + 1) : rest.filter(a => !a.startsWith('-'));
      if (paths.includes('.') || paths.includes(':/') || paths.includes('*')) return ['deny', 'git checkout of the whole tree discards uncommitted changes'];
      return null;
    }
    case 'restore': {
      const paths = rest.filter(a => !a.startsWith('-'));
      if (paths.includes('.') || paths.includes(':/') || paths.includes('*')) return ['deny', 'git restore of the whole tree discards changes'];
      return null;
    }
    case 'branch':
      if (has('-D') || (has('--delete') && has('--force')) || rest.some(a => /^-[a-zA-Z]*D/.test(a))) return ['deny', 'git branch -D deletes a branch with unmerged work'];
      return null;
    case 'stash':
      if (rest[0] === 'drop' || rest[0] === 'clear') return ['deny', `git stash ${rest[0]} loses stashed work`];
      return null;
    case 'filter-branch':
    case 'filter-repo':
      return ['deny', `git ${sub} rewrites history`];
    case 'rebase':
      return ['ask', 'git rebase rewrites local history'];
    case 'commit':
      if (has('--amend')) return ['ask', 'git commit --amend rewrites the last commit'];
      return null;
    default:
      return null;
  }
}

const rank = { deny: 2, ask: 1 };

function evaluate(command, depth = 0) {
  let worst = null;
  const take = r => { if (r && (!worst || rank[r[0]] > rank[worst[0]])) worst = r; };
  for (const seg of segments(command)) {
    let toks = tokenize(seg);
    while (toks.length && (toks[0] === '&' || toks[0] === '.' || /^(env|sudo|command|exec|call)$/i.test(toks[0]))) toks = toks.slice(1);
    const gi = toks.findIndex(isGit);
    if (gi === 0) take(checkGit(toks.slice(1)));
    // nested shells only: bash -c "...", powershell -Command "...", cmd /c "..."
    if (depth < 3 && toks.length > 2 && /(^|[\\/])(bash|sh|zsh|powershell|pwsh|cmd)(\.exe)?$/i.test(toks[0])) {
      const fi = toks.findIndex((t, k) => k > 0 && /^(-c|-command|\/c|\/k)$/i.test(t));
      if (fi > 0 && fi + 1 < toks.length) take(evaluate(toks.slice(fi + 1).join(' '), depth + 1));
    }
  }
  return worst;
}

let raw = '';
process.stdin.setEncoding('utf8');
process.stdin.on('data', d => { raw += d; });
process.stdin.on('end', () => {
  try {
    const input = JSON.parse(raw);
    const cmd = input?.tool_input?.command;
    if (typeof cmd !== 'string' || !/\bgit/i.test(cmd)) process.exit(0);
    const r = evaluate(cmd);
    if (!r) process.exit(0);
    process.stdout.write(JSON.stringify({
      hookSpecificOutput: {
        hookEventName: 'PreToolUse',
        permissionDecision: r[0],
        permissionDecisionReason: `git-guardrails: ${r[1]}`,
      },
    }));
    process.exit(0);
  } catch (e) {
    process.stderr.write(`git-guardrails: could not parse input, allowing (${e.message})\n`);
    process.exit(0);
  }
});
