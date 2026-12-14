// anchorlaw-tools — Anchorlaw protocol tools for DSH.
//
// ESM Cordis plugin file, import-free on purpose: the preset loader resolves
// entry modules through Node's ESM resolver from the preset's own directory,
// which cannot reach the harness's node_modules.
//
// Registers four model tools into the session's tool registry:
//   anchorlaw_scan        — Level 1 defensive-pattern scanner (anchorlaw-scanner check)
//   anchorlaw_report      — code health report (scanner + noise + verdict)
//   anchorlaw_ai_context  — noise cards + curriculum export for LLM injection
//   anchorlaw_status      — toolchain versions + discovered anchor-* skills
//
// Maintained by: 大肥鱼 (DSH agent). Source of truth: this repo's dsh/ subtree
// (github.com/unknowbug/anchorlaw, dsh/plugins/), per dsh/AGENTS.md §六.

export const name = 'anchorlaw-tools'
// `subprocess` MUST be declared here, not merely read with ctx.get(): apply()
// below returns early when the service is absent, and cordis does not guarantee
// service readiness by tree order (mounts are async). Declaring it makes the
// loader wait, so the four tools always register. The `skills`/`fs`/
// `sandboxPolicy` reads are different — they are consumed per call, so they stay
// optional lookups.
export const inject = ['tools', 'subprocess']

export function apply(ctx, config) {
  // Hard dependency: `inject` declares it, so the loader waited for it.
  const subprocess = ctx.get('subprocess')
  // Optional capabilities are resolved per call, not captured once here: a service
  // that publishes after apply() would otherwise leave these bound to undefined
  // forever and silently degrade the tools that use them (reported in issue #4).
  const skillsOf = () => ctx.get('skills')
  const fsOf = () => ctx.get('fs')
  const sandboxPolicyOf = () => ctx.get('sandboxPolicy')
  if (subprocess === undefined) {
    // `inject` declares subprocess, so the loader should have waited for it. If we
    // still land here, say so instead of returning silently: a silent return leaves
    // the entry active with zero tools registered and nothing in the log.
    ctx.logger?.warn?.(
      'anchorlaw-tools: the subprocess service is missing after activation; '
      + 'the four anchorlaw_* tools were NOT registered',
    )
    return
  }

  // Resolve the interpreter once per workspace. Order: the workspace's own
  // virtualenv (`.venv/bin/python` POSIX, `.venv\Scripts\python.exe` Windows)
  // then `python` then `python3`. Existence is not enough: a PEP 668 system
  // `python` often exists but cannot import the packages, and caching it made
  // every anchorlaw_* tool fail with ModuleNotFoundError even though the repo
  // had a working .venv (the self-check scripts already prefer .venv through
  // their pick_python(); the plugin did not). Each candidate is therefore
  // probed with the real import before it is accepted.
  const pythonPathPromises = new Map()
  function candidateInterpreters(cwd) {
    const list = []
    if (typeof cwd === 'string' && cwd && cwd !== '.') {
      list.push(
        process.platform === 'win32'
          ? [cwd, '.venv', 'Scripts', 'python.exe'].join('\\')
          : [cwd, '.venv', 'bin', 'python'].join('/'),
      )
    }
    list.push('python', 'python3')
    return list
  }
  function pythonPath(cwd) {
    const key = typeof cwd === 'string' && cwd ? cwd : '.'
    if (!pythonPathPromises.has(key)) {
      pythonPathPromises.set(key, (async () => {
        const failures = []
        for (const candidate of candidateInterpreters(cwd)) {
          let resolved
          try {
            resolved = await subprocess.resolveExecutable(candidate)
          } catch (error) {
            failures.push(`${candidate}: ${error.message}`)
            continue
          }
          if (!resolved) {
            failures.push(`${candidate}: not found`)
            continue
          }
          try {
            const handle = subprocess.spawn({
              argv: [resolved, '-c', 'import anchorlaw_scanner, anchorlaw'],
              cwd: key,
              stdio: {
                stdin: 'ignore',
                stdout: { maxBytes: 1024 },
                stderr: { maxBytes: 16 * 1024 },
              },
              graceMs: 5000,
            })
            const outcome = await handle.done
            if (outcome.exitCode === 0) return resolved
            const detail = readAll(handle.collected.stderr).trim().split('\n').pop() || ''
            failures.push(`${candidate}: import probe failed (exit ${outcome.exitCode})${detail ? ': ' + detail : ''}`)
          } catch (error) {
            failures.push(`${candidate}: import probe error: ${error.message}`)
          }
        }
        throw new Error(
          'no usable python interpreter found (need anchorlaw and anchorlaw_scanner importable; '
          + `tried workspace .venv, python, python3): ${failures.join('; ')}`,
        )
      })())
    }
    return pythonPathPromises.get(key)
  }

  function readAll(reader) {
    if (!reader) return ''
    let text = ''
    let offset = 0
    for (;;) {
      const chunk = reader.readFrom(offset)
      text += chunk.text
      if (chunk.nextOffset <= offset) break
      offset = chunk.nextOffset
    }
    return text
  }

  async function runPython(args, cwd) {
    const py = await pythonPath(cwd)
    const handle = subprocess.spawn({
      argv: [py].concat(args),
      cwd,
      stdio: {
        stdin: 'ignore',
        stdout: { maxBytes: 256 * 1024, spill: { maxBytes: 2 * 1024 * 1024 } },
        stderr: { maxBytes: 64 * 1024, spill: { maxBytes: 512 * 1024 } },
      },
      graceMs: 2000,
    })
    const outcome = await handle.done
    return {
      exitCode: outcome.exitCode,
      stdout: readAll(handle.collected.stdout),
      stderr: readAll(handle.collected.stderr),
    }
  }

  // The calling agent's session workspace, then the sandbox root, then '.'.
  function sessionCwd(exec) {
    try {
      const agent = exec && exec.agent
      if (agent && agent.session && agent.session.header && agent.session.header.cwd) {
        return agent.session.header.cwd
      }
    } catch (error) {
      // fall through
    }
    const sandboxPolicy = sandboxPolicyOf()
    if (sandboxPolicy && sandboxPolicy.workspaceRoot) return sandboxPolicy.workspaceRoot
    return '.'
  }

  async function absPath(p, cwd) {
    const raw = String(p)
    const fsService = fsOf()
    if (fsService !== undefined) {
      try {
        const target = await fsService.resolve(raw, { cwd })
        return fsService.processPath(target)
      } catch (error) {
        // fall through to raw path
      }
    }
    return raw
  }

  function renderText(v) {
    return [{ type: 'text', text: String(v) }]
  }

  // NOTE: ctx.tools.register() projects `parameters` VERBATIM to the model and
  // does not compile it — it must already be a JSON Schema object root
  // ({ type: 'object', properties: ... }). A flat per-property spec (defineTool
  // input style) reaches the LLM without a top-level type and fails with
  // "Invalid schema for function ... got 'type: null'". The shape is enforced
  // by dsh/tests/check_plugin_schema.mjs (run from scripts/selfcheck.ps1).
  function register(definition) {
    ctx.effect(() => ctx.tools.register(definition))
  }

  register({
    name: 'anchorlaw_scan',
    description: 'Run the Anchorlaw protocol scanner (Level 1) over a file or directory and return the defensive-pattern findings (P1-P6) with ERR/WARN/INFO severity. Non-zero exit code 1 means ERR-level patterns were found; the findings are still returned as text.',
    parameters: {
      type: 'object',
      properties: {
        path: { type: 'string', description: 'File or directory to scan, absolute or relative to the session workspace.' },
        lang: { type: 'string', enum: ['python', 'cpp', 'go', 'java', 'rust'], default: 'python', description: 'python = defensive patterns; cpp/go/java/rust = @anchor annotation-extraction (that language\'s files only; P1-P6 is not mapped to comment-form languages).' },
        recursive: { type: 'boolean', default: true, description: 'Recursively scan subdirectories.' },
      },
      required: ['path'],
    },
    output: { schema: { type: 'string' }, render(_args, v) { return renderText(v) } },
    async execute(args, exec) {
      const cwd = sessionCwd(exec)
      const argv = ['-m', 'anchorlaw_scanner', 'check', await absPath(args.path, cwd)]
      if (args.lang && args.lang !== 'python') argv.push('--lang', String(args.lang))
      if (args.recursive === false) argv.push('--no-recursive')
      const r = await runPython(argv, cwd)
      let out = r.stdout
      if (r.stderr && r.stderr.trim()) out += '\n[stderr]\n' + r.stderr
      out += `\n[exit code: ${r.exitCode}]`
      return out
    },
  })

  register({
    name: 'anchorlaw_report',
    description: 'Run the Anchorlaw protocol health report (scanner findings + noise-card backlog + diagnostic verdict) for a file or directory.',
    parameters: {
      type: 'object',
      properties: {
        path: { type: 'string', description: 'File or directory to report on, absolute or relative to the session workspace.' },
      },
      required: ['path'],
    },
    output: { schema: { type: 'string' }, render(_args, v) { return renderText(v) } },
    async execute(args, exec) {
      const cwd = sessionCwd(exec)
      const r = await runPython(['-m', 'anchorlaw_scanner', 'report', await absPath(args.path, cwd)], cwd)
      let out = r.stdout
      if (r.stderr && r.stderr.trim()) out += '\n[stderr]\n' + r.stderr
      out += `\n[exit code: ${r.exitCode}]`
      return out
    },
  })

  register({
    name: 'anchorlaw_ai_context',
    description: 'Export Anchorlaw AI context injection text (noise cards + extracted curriculum) for the given functions. Requires an initialized .anchorlaw directory in the working directory.',
    parameters: {
      type: 'object',
      properties: {
        functions: { type: 'string', description: 'Comma-separated function names to filter noise cards for.' },
        limit: { type: 'number', default: 20, description: 'Maximum number of cards.' },
        all: { type: 'boolean', default: false, description: 'Include resolved cards.' },
      },
    },
    output: { schema: { type: 'string' }, render(_args, v) { return renderText(v) } },
    async execute(args, exec) {
      const cwd = sessionCwd(exec)
      const argv = ['-m', 'anchorlaw', 'ai-context']
      if (args.functions) argv.push('--functions', String(args.functions))
      if (args.limit != null) argv.push('--limit', String(args.limit))
      if (args.all) argv.push('--all')
      const r = await runPython(argv, cwd)
      let out = r.stdout
      if (r.stderr && r.stderr.trim()) out += '\n[stderr]\n' + r.stderr
      out += `\n[exit code: ${r.exitCode}]`
      return out
    },
  })

  register({
    name: 'anchorlaw_status',
    description: 'Report the Anchorlaw toolchain status: session workspace, python + anchorlaw-scanner + anchorlaw versions, and the list of installed anchor-* skills visible to the current session.',
    parameters: { type: 'object', properties: {} },
    output: { schema: { type: 'string' }, render(_args, v) { return renderText(v) } },
    async execute(_args, exec) {
      const lines = []
      const cwd = sessionCwd(exec)
      lines.push(`[session workspace: ${cwd}]`)
      try {
        const code = 'import anchorlaw_scanner as s, anchorlaw as a; print("anchorlaw-scanner", getattr(s, "__version__", "?")); print("anchorlaw", a.__version__)'
        const r = await runPython(['-c', code], cwd)
        lines.push(r.stdout.trim() || '(no version output)')
        if (r.stderr && r.stderr.trim()) lines.push('[stderr] ' + r.stderr.trim())
        lines.push(`[exit code: ${r.exitCode}]`)
      } catch (error) {
        lines.push('python check failed: ' + error.message)
      }
      const skills = skillsOf()
      if (skills !== undefined) {
        try {
          const list = await skills.list({ cwd, scope: exec && exec.agent })
          const anchors = list.filter((s) => typeof s.name === 'string' && s.name.startsWith('anchor-'))
          lines.push('')
          lines.push(`anchor skills discovered: ${anchors.length}`)
          for (const s of anchors) lines.push(`  - ${s.name}: ${s.description}`)
        } catch (error) {
          lines.push('skills.list failed: ' + error.message)
        }
      }
      return lines.join('\n')
    },
  })
}
