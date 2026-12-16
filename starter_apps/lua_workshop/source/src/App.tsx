import { useState, useEffect, useCallback } from 'react';
import LuaEditor from './LuaEditor';

// ================================================================
// PRODUCT IDENTITY
// ================================================================


// ================================================================
// SVG ICON COMPONENTS
// ================================================================

const LuaMark = ({ className }: { className?: string }) => (
  <svg viewBox="0 0 100 100" fill="none" stroke="currentColor" strokeWidth="6" strokeLinecap="round" strokeLinejoin="round" className={className}>
    <path d="M 15 70 L 25 25 L 42 55 L 50 15 L 58 55 L 75 25 L 85 70 Z" />
    <ellipse cx="50" cy="88" rx="35" ry="6" />
  </svg>
);

const CodeIcon = ({ className }: { className?: string }) => (
  <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2.5" strokeLinecap="round" strokeLinejoin="round" className={className}>
    <polyline points="9 8 5 12 9 16" />
    <polyline points="15 8 19 12 15 16" />
    <line x1="14" y1="4" x2="10" y2="20" />
  </svg>
);

const HomeIcon = ({ className }: { className?: string }) => (
  <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round" className={className}><path d="m3 9 9-7 9 7v11a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2z"/><polyline points="9 22 9 12 15 12 15 22"/></svg>
);

const SettingsIcon = ({ className }: { className?: string }) => (
  <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round" className={className}><circle cx="12" cy="12" r="3"/><path d="M19.4 15a1.65 1.65 0 0 0 .33 1.82l.06.06a2 2 0 0 1 0 2.83 2 2 0 0 1-2.83 0l-.06-.06a1.65 1.65 0 0 0-1.82-.33 1.65 1.65 0 0 0-1 1.51V21a2 2 0 0 1-2 2 2 2 0 0 1-2-2v-.09A1.65 1.65 0 0 0 9 19.4a1.65 1.65 0 0 0-1.82.33l-.06.06a2 2 0 0 1-2.83 0 2 2 0 0 1 0-2.83l.06-.06a1.65 1.65 0 0 0 .33-1.82 1.65 1.65 0 0 0-1.51-1H3a2 2 0 0 1-2-2 2 2 0 0 1 2-2h.09A1.65 1.65 0 0 0 4.6 9a1.65 1.65 0 0 0-.33-1.82l-.06-.06a2 2 0 0 1 0-2.83 2 2 0 0 1 2.83 0l.06.06a1.65 1.65 0 0 0 1.82.33H9a1.65 1.65 0 0 0 1-1.51V3a2 2 0 0 1 2-2 2 2 0 0 1 2 2v.09a1.65 1.65 0 0 0 1 1.51 1.65 1.65 0 0 0 1.82-.33l.06-.06a2 2 0 0 1 2.83 0 2 2 0 0 1 0 2.83l-.06.06a1.65 1.65 0 0 0-.33 1.82V9a1.65 1.65 0 0 0 1.51 1H21a2 2 0 0 1 2 2 2 2 0 0 1-2 2h-.09a1.65 1.65 0 0 0-1.51 1z"/></svg>
);

const InfoIcon = ({ className }: { className?: string }) => (
  <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round" className={className}><circle cx="12" cy="12" r="10"/><path d="M12 16v-4"/><path d="M12 8h.01"/></svg>
);

const PlayIcon = ({ className }: { className?: string }) => (
  <svg viewBox="0 0 24 24" fill="currentColor" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round" className={className}><polygon points="5 3 19 12 5 21 5 3"/></svg>
);

const TrashIcon = ({ className }: { className?: string }) => (
  <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round" className={className}><path d="M3 6h18"/><path d="M19 6v14c0 1-1 2-2 2H7c-1 0-2-1-2-2V6"/><path d="M8 6V4c0-1 1-2 2-2h4c1 0 2 1 2 2v2"/></svg>
);

const PasteDocumentIcon = ({ className }: { className?: string }) => (
  <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round" className={className}><rect width="14" height="20" x="5" y="2" rx="2" ry="2"/><path d="M9 8h6"/><path d="M9 12h6"/><path d="M9 16h6"/></svg>
);

const SaveIcon = ({ className }: { className?: string }) => (
  <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round" className={className}><path d="M19 21H5a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2h11l5 5v11a2 2 0 0 1-2 2z"/><polyline points="17 21 17 13 7 13 7 21"/><polyline points="7 3 7 8 15 8"/></svg>
);

const SearchIcon = ({ className }: { className?: string }) => (
  <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round" className={className}><circle cx="11" cy="11" r="8"/><path d="m21 21-4.3-4.3"/></svg>
);

const CheckIcon = ({ className }: { className?: string }) => (
  <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="3" strokeLinecap="round" strokeLinejoin="round" className={className}><polyline points="20 6 9 17 4 12"/></svg>
);

// ================================================================
// TOAST NOTIFICATION SYSTEM
// ================================================================

interface ToastMessage {
  id: number;
  text: string;
  type: 'success' | 'error' | 'info';
}

let toastId = 0;

function useToast() {
  const [toasts, setToasts] = useState<ToastMessage[]>([]);

  const addToast = useCallback((text: string, type: ToastMessage['type'] = 'info') => {
    const id = ++toastId;
    setToasts(prev => [...prev, { id, text, type }]);
    setTimeout(() => {
      setToasts(prev => prev.filter(t => t.id !== id));
    }, 2500);
  }, []);

  return { toasts, addToast };
}

function ToastContainer({ toasts }: { toasts: ToastMessage[] }) {
  return (
    <div className="fixed top-4 right-4 z-[999] flex flex-col gap-2 pointer-events-none">
      {toasts.map(t => (
        <div
          key={t.id}
          className={`pointer-events-auto px-5 py-3 rounded-lg border text-sm font-bold flex items-center gap-3 animate-slide-in shadow-lg
            ${t.type === 'success' ? 'bg-green-900/90 border-green-500 text-green-200' :
              t.type === 'error' ? 'bg-red-900/90 border-red-500 text-red-200' :
              'bg-blue-900/90 border-blue-500 text-blue-200'
            }`}
        >
          {t.type === 'success' && <CheckIcon className="w-4 h-4" />}
          {t.type === 'error' && <TrashIcon className="w-4 h-4" />}
          {t.type === 'info' && <InfoIcon className="w-4 h-4" />}
          {t.text}
        </div>
      ))}
    </div>
  );
}

// ================================================================
// SCRIPT DATA TYPE
// ================================================================

interface ScriptItem {
  id: number;
  name: string;
  code: string;
  createdAt: number;
}

const LS_KEY = 'lua_workshop_scripts';
const memoryStore = new Map<string, string>();
function safeGet(k: string) { try { return localStorage.getItem(k); } catch { return memoryStore.get(k) ?? null; } }
function safeSet(k: string, v: string) { try { localStorage.setItem(k,v); } catch { memoryStore.set(k,v); } }

function loadScripts(): ScriptItem[] {
  try {
    const raw = safeGet(LS_KEY);
    return raw ? JSON.parse(raw) : [];
  } catch { return []; }
}

function saveScripts(scripts: ScriptItem[]) {
  safeSet(LS_KEY, JSON.stringify(scripts));
}

// ================================================================
// SIMPLE LUA INTERPRETER (subset)
// ================================================================

function executeLua(code: string): string[] {
  const output: string[] = [];
  const variables: Record<string, any> = {};

  // built-in functions
  const env: Record<string, (...args: any[]) => any> = {
    print: (...args: any[]) => {
      output.push(args.map(a => String(a)).join('\t'));
    },
    tostring: (v: any) => String(v),
    tonumber: (v: any) => { const n = Number(v); return isNaN(n) ? null : n; },
    type: (v: any) => {
      if (v === null || v === undefined) return 'nil';
      if (typeof v === 'number') return 'number';
      if (typeof v === 'string') return 'string';
      if (typeof v === 'boolean') return 'boolean';
      if (Array.isArray(v)) return 'table';
      if (typeof v === 'object') return 'table';
      if (typeof v === 'function') return 'function';
      return typeof v;
    },
    warn: (...args: any[]) => {
      output.push('[WARN] ' + args.map(a => String(a)).join('\t'));
    },
    error: (msg: any) => {
      throw new Error(String(msg));
    },
    math: ((..._args: any[]) => mathLib) as (...args: any[]) => any,
    string: ((..._args: any[]) => stringLib) as (...args: any[]) => any,
    table: ((..._args: any[]) => tableLib) as (...args: any[]) => any,
  };

  // Math library
  const mathLib: Record<string, any> = {
    abs: Math.abs, ceil: Math.ceil, floor: Math.floor,
    max: Math.max, min: Math.min, sqrt: Math.sqrt,
    random: (a?: number, b?: number) => {
      if (a === undefined) return Math.random();
      if (b === undefined) return Math.floor(Math.random() * a) + 1;
      return Math.floor(Math.random() * (b - a + 1)) + a;
    },
    pi: Math.PI, huge: Infinity,
    sin: Math.sin, cos: Math.cos, tan: Math.tan,
    log: Math.log, exp: Math.exp, pow: Math.pow,
  };

  const stringLib: Record<string, any> = {
    len: (s: string) => s.length,
    sub: (s: string, i: number, j?: number) => s.substring((i > 0 ? i - 1 : s.length + i), j ? (j > 0 ? j : s.length + j + 1) : undefined),
    upper: (s: string) => s.toUpperCase(),
    lower: (s: string) => s.toLowerCase(),
    rep: (s: string, n: number) => s.repeat(n),
    reverse: (s: string) => s.split('').reverse().join(''),
    format: (fmt: string, ...args: any[]) => {
      let i = 0;
      return fmt.replace(/%[dsf]/g, (m: string) => {
        const v = args[i++];
        if (m === '%d') return String(Math.floor(Number(v)));
        if (m === '%f') return String(Number(v));
        return String(v);
      });
    },
  };

  const tableLib: Record<string, any> = {
    insert: (t: any[], v: any) => { t.push(v); },
    remove: (t: any[], i?: number) => { if (i) t.splice(i - 1, 1); else t.pop(); },
    concat: (t: any[], sep?: string) => t.join(sep || ''),
    sort: (t: any[]) => t.sort(),
  };

  function resolveValue(expr: string): any {
    expr = expr.trim();
    if (expr === 'nil') return null;
    if (expr === 'true') return true;
    if (expr === 'false') return false;

    // string
    if ((expr.startsWith('"') && expr.endsWith('"')) || (expr.startsWith("'") && expr.endsWith("'"))) {
      return expr.slice(1, -1).replace(/\\n/g, '\n').replace(/\\t/g, '\t').replace(/\\"/g, '"').replace(/\\'/g, "'");
    }

    // number
    if (/^-?(\d+\.?\d*|\.\d+)([eE][+-]?\d+)?$/.test(expr)) return Number(expr);
    if (/^0x[0-9a-fA-F]+$/.test(expr)) return parseInt(expr, 16);

    // table constructor {}
    if (expr.startsWith('{') && expr.endsWith('}')) {
      const inner = expr.slice(1, -1).trim();
      if (inner === '') return [];
      const items = smartSplit(inner, ',');
      const arr: any[] = [];
      for (const item of items) {
        arr.push(resolveValue(item.trim()));
      }
      return arr;
    }

    // string concatenation with ..
    if (expr.includes('..')) {
      const parts = expr.split('..');
      return parts.map(p => {
        const v = resolveValue(p.trim());
        return v === null ? 'nil' : String(v);
      }).join('');
    }

    // arithmetic
    if (/[+\-*/%]/.test(expr) && !expr.startsWith('-')) {
      for (const op of ['+', '-', '*', '/', '%']) {
        const idx = expr.lastIndexOf(op);
        if (idx > 0) {
          const left = resolveValue(expr.slice(0, idx));
          const right = resolveValue(expr.slice(idx + 1));
          if (typeof left === 'number' && typeof right === 'number') {
            switch (op) {
              case '+': return left + right;
              case '-': return left - right;
              case '*': return left * right;
              case '/': return right !== 0 ? left / right : Infinity;
              case '%': return left % right;
            }
          }
        }
      }
    }

    // # length operator
    if (expr.startsWith('#')) {
      const val = resolveValue(expr.slice(1));
      if (typeof val === 'string') return val.length;
      if (Array.isArray(val)) return val.length;
      return 0;
    }

    // not operator
    if (expr.startsWith('not ')) {
      return !resolveValue(expr.slice(4));
    }

    // dot access: math.pi, string.len(...)
    if (expr.includes('.') && /^[a-zA-Z_]/.test(expr)) {
      const dotMatch = expr.match(/^([a-zA-Z_][a-zA-Z0-9_]*)\.([a-zA-Z_][a-zA-Z0-9_]*)(\(.*\))?$/);
      if (dotMatch) {
        const [, obj, method, argsPart] = dotMatch;
        let lib: Record<string, any> | undefined;
        if (obj === 'math') lib = mathLib;
        else if (obj === 'string') lib = stringLib;
        else if (obj === 'table') lib = tableLib;
        else if (variables[obj] && typeof variables[obj] === 'object') lib = variables[obj];

        if (lib) {
          const val = lib[method];
          if (argsPart && typeof val === 'function') {
            const rawArgs = argsPart.slice(1, -1);
            const args = smartSplit(rawArgs, ',').map(a => resolveValue(a.trim()));
            return val(...args);
          }
          return val;
        }
      }
    }

    // function call
    const funcMatch = expr.match(/^([a-zA-Z_][a-zA-Z0-9_]*)\((.*)?\)$/s);
    if (funcMatch) {
      const [, fname, rawArgs] = funcMatch;
      const fn = env[fname] || variables[fname];
      if (typeof fn === 'function') {
        const args = rawArgs ? smartSplit(rawArgs, ',').map(a => resolveValue(a.trim())) : [];
        return fn(...args);
      }
      output.push(`[ERROR] attempt to call '${fname}' (not a function)`);
      return null;
    }

    // colon call: obj:method(args)
    const colonMatch = expr.match(/^([a-zA-Z_][a-zA-Z0-9_]*):([a-zA-Z_][a-zA-Z0-9_]*)\((.*)\)$/s);
    if (colonMatch) {
      const [, objName, method, rawArgs] = colonMatch;
      const obj = resolveValue(objName);
      if (obj && typeof obj === 'object' && typeof obj[method] === 'function') {
        const args = rawArgs ? smartSplit(rawArgs, ',').map(a => resolveValue(a.trim())) : [];
        return obj[method](...args);
      }
    }

    // variable lookup
    if (/^[a-zA-Z_][a-zA-Z0-9_]*$/.test(expr)) {
      if (expr in variables) return variables[expr];
      if (expr in env) return env[expr];
      return null; // nil
    }

    return expr;
  }

  // Split by delimiter, respecting strings and brackets
  function smartSplit(str: string, delim: string): string[] {
    const result: string[] = [];
    let depth = 0;
    let inStr: string | null = null;
    let current = '';

    for (let i = 0; i < str.length; i++) {
      const c = str[i];

      if (inStr) {
        current += c;
        if (c === inStr && str[i - 1] !== '\\') inStr = null;
        continue;
      }

      if (c === '"' || c === "'") {
        inStr = c;
        current += c;
        continue;
      }

      if (c === '(' || c === '{' || c === '[') depth++;
      if (c === ')' || c === '}' || c === ']') depth--;

      if (c === delim && depth === 0) {
        result.push(current);
        current = '';
      } else {
        current += c;
      }
    }
    if (current.trim()) result.push(current);
    return result;
  }

  function executeLine(line: string) {
    line = line.trim();
    if (!line || line.startsWith('--')) return;

    // local x = value
    const localMatch = line.match(/^local\s+([a-zA-Z_][a-zA-Z0-9_]*)\s*=\s*(.+)$/);
    if (localMatch) {
      const [, varName, expr] = localMatch;
      variables[varName] = resolveValue(expr);
      return;
    }

    // x = value (assignment)
    const assignMatch = line.match(/^([a-zA-Z_][a-zA-Z0-9_]*)\s*=\s*(.+)$/);
    if (assignMatch) {
      const [, varName, expr] = assignMatch;
      variables[varName] = resolveValue(expr);
      return;
    }

    // function call
    resolveValue(line);
  }

  try {
    // Simple multi-line handling: join for/while/if/function blocks
    const lines = code.split('\n');
    const processedLines: string[] = [];
    let blockBuffer = '';
    let blockDepth = 0;
    const blockStarters = /^(if|for|while|repeat|function)\b/;
    const blockEnders = /^end\b/;

    for (const rawLine of lines) {
      const trimmed = rawLine.trim();
      if (!trimmed || trimmed.startsWith('--')) {
        if (blockDepth === 0) {
          processedLines.push(trimmed);
        }
        continue;
      }

      if (blockStarters.test(trimmed)) {
        blockDepth++;
        if (blockDepth === 1) {
          blockBuffer = trimmed;
        }
        continue;
      }

      if (blockEnders.test(trimmed)) {
        blockDepth--;
        if (blockDepth === 0 && blockBuffer) {
          // Execute for loops
          const forMatch = blockBuffer.match(/^for\s+([a-zA-Z_]\w*)\s*=\s*(.+?)\s*,\s*(.+?)(?:\s*,\s*(.+?))?\s+do$/);
          if (forMatch) {
            const [, varName, startExpr, endExpr, stepExpr] = forMatch;
            const start = Number(resolveValue(startExpr)) || 0;
            const end = Number(resolveValue(endExpr)) || 0;
            const step = stepExpr ? Number(resolveValue(stepExpr)) || 1 : 1;
            // Get body lines from the original source
            // For simplicity, use inline evaluation
            for (let idx = start; step > 0 ? idx <= end : idx >= end; idx += step) {
              variables[varName] = idx;
              // Execute lines between 'for' and 'end'
              let foundFor = false;
              let bodyLines: string[] = [];
              let innerDepth = 0;
              for (const bl of lines) {
                const bt = bl.trim();
                if (!foundFor && bt === blockBuffer) { foundFor = true; continue; }
                if (foundFor) {
                  if (blockStarters.test(bt)) innerDepth++;
                  if (bt === 'end') {
                    if (innerDepth > 0) { innerDepth--; bodyLines.push(bt); }
                    else break;
                  } else {
                    bodyLines.push(bt);
                  }
                }
              }
              for (const bodyLine of bodyLines) {
                executeLine(bodyLine);
              }
              if (output.length > 500) break;
            }
          }

          // Execute while loops
          const whileMatch = blockBuffer.match(/^while\s+(.+?)\s+do$/);
          if (whileMatch) {
            const [, condition] = whileMatch;
            let iterations = 0;
            let foundWhile = false;
            let bodyLines: string[] = [];
            let innerDepth = 0;
            for (const bl of lines) {
              const bt = bl.trim();
              if (!foundWhile && bt === blockBuffer) { foundWhile = true; continue; }
              if (foundWhile) {
                if (blockStarters.test(bt)) innerDepth++;
                if (bt === 'end') {
                  if (innerDepth > 0) { innerDepth--; bodyLines.push(bt); }
                  else break;
                } else {
                  bodyLines.push(bt);
                }
              }
            }
            while (resolveValue(condition) && iterations < 1000) {
              for (const bodyLine of bodyLines) {
                executeLine(bodyLine);
              }
              iterations++;
              if (output.length > 500) break;
            }
          }

          // If statements
          const ifMatch = blockBuffer.match(/^if\s+(.+?)\s+then$/);
          if (ifMatch) {
            const [, condition] = ifMatch;
            const condVal = resolveValue(condition);
            if (condVal && condVal !== null) {
              let foundIf = false;
              let bodyLines: string[] = [];
              let innerDepth = 0;
              for (const bl of lines) {
                const bt = bl.trim();
                if (!foundIf && bt === blockBuffer) { foundIf = true; continue; }
                if (foundIf) {
                  if (blockStarters.test(bt)) innerDepth++;
                  if (bt === 'end' || bt.startsWith('else')) {
                    if (innerDepth > 0 && bt === 'end') { innerDepth--; bodyLines.push(bt); }
                    else break;
                  } else {
                    bodyLines.push(bt);
                  }
                }
              }
              for (const bodyLine of bodyLines) {
                executeLine(bodyLine);
              }
            }
          }

          blockBuffer = '';
        }
        continue;
      }

      if (blockDepth === 0) {
        processedLines.push(trimmed);
      }
    }

    for (const pLine of processedLines) {
      executeLine(pLine);
    }
  } catch (e: any) {
    output.push(`[ERROR] ${e.message || e}`);
  }

  if (output.length === 0) {
    output.push('[✓] Script executed successfully (no output)');
  }

  return output;
}

// ================================================================
// TAB: EXECUTE
// ================================================================

interface ExecuteTabProps {
  code: string;
  setCode: (v: string) => void;
  onExecute: (code: string) => void;
  consoleOutput: string[];
  addToast: (text: string, type: ToastMessage['type']) => void;
}

const ExecuteTab = ({ code, setCode, onExecute, consoleOutput, addToast }: ExecuteTabProps) => {
  const [showConsole, setShowConsole] = useState(false);

  return (
    <div className="flex flex-col h-full gap-2 relative">
      {/* Editor */}
      <div className={`${showConsole ? 'flex-[2]' : 'flex-1'} flex min-h-0`}>
        <LuaEditor value={code} onChange={setCode} />
      </div>

      {/* Console Output */}
      {showConsole && (
        <div className="flex-1 min-h-0 bg-[#040610] border border-[#003388] rounded-lg flex flex-col overflow-hidden">
          <div className="flex items-center justify-between px-3 py-[6px] border-b border-[#003388] bg-[#060a15]">
            <span className="text-[11px] font-bold text-[#0066ff] uppercase tracking-wider">Output Console</span>
            <button
              onClick={() => setShowConsole(false)}
              className="text-[#556688] hover:text-white text-[11px] font-bold"
            >✕</button>
          </div>
          <div className="flex-1 overflow-y-auto lua-scrollbar p-3 font-mono text-[12px] leading-5">
            {consoleOutput.map((line, i) => (
              <div key={i} className={`${
                line.startsWith('[ERROR]') ? 'text-red-400' :
                line.startsWith('[WARN]') ? 'text-yellow-400' :
                line.startsWith('[✓]') ? 'text-green-400' :
                'text-gray-300'
              }`}>
                <span className="text-[#0055cc] mr-2 select-none">{`>`}</span>
                {line}
              </div>
            ))}
          </div>
        </div>
      )}

      {/* Buttons */}
      <div className="flex gap-2 shrink-0">
        <button
          className="flex-[1.5] bg-[#0055ff] hover:bg-[#0044cc] active:scale-[0.98] border border-[#0066ff] rounded-[4px] py-[10px] flex items-center justify-center gap-2 transition-all"
          onClick={() => {
            onExecute(code);
            setShowConsole(true);
            addToast('Script executed!', 'success');
          }}
        >
          <PlayIcon className="w-5 h-5 text-white" />
          <span className="text-white font-bold text-[15px] tracking-wide">Execute</span>
        </button>

        <button
          onClick={() => { setCode(""); addToast('Editor cleared', 'info'); }}
          className="flex-1 bg-[#0a0f20] hover:bg-[#0d1428] active:scale-[0.98] border border-[#003388] rounded-[4px] py-[10px] flex items-center justify-center gap-2 transition-all"
        >
          <TrashIcon className="w-5 h-5 text-white" />
          <span className="text-white font-bold text-[15px] tracking-wide">Clear</span>
        </button>

        <button
          onClick={async () => {
            try {
              const text = await navigator.clipboard.readText();
              setCode(code + text);
              addToast('Pasted from clipboard!', 'success');
            } catch {
              addToast('Clipboard access denied', 'error');
            }
          }}
          className="flex-1 bg-[#0a0f20] hover:bg-[#0d1428] active:scale-[0.98] border border-[#003388] rounded-[4px] py-[10px] flex items-center justify-center gap-2 transition-all"
        >
          <PasteDocumentIcon className="w-5 h-5 text-white" />
          <span className="text-white font-bold text-[15px] tracking-wide">Paste</span>
        </button>
      </div>
    </div>
  );
};

// ================================================================
// TAB: HOME (Saved Scripts)
// ================================================================

interface HomeTabProps {
  scripts: ScriptItem[];
  setScripts: (s: ScriptItem[]) => void;
  code: string;
  setCode: (v: string) => void;
  setActiveTab: (t: string) => void;
  addToast: (text: string, type: ToastMessage['type']) => void;
}

const HomeTab = ({ scripts, setScripts, code, setCode, setActiveTab, addToast }: HomeTabProps) => {
  const [search, setSearch] = useState('');
  const [scriptName, setScriptName] = useState('');

  const filtered = scripts.filter(s =>
    s.name.toLowerCase().includes(search.toLowerCase()) ||
    s.code.toLowerCase().includes(search.toLowerCase())
  );

  const handleSave = () => {
    const name = scriptName.trim();
    if (!name) { addToast('Enter a script name!', 'error'); return; }
    if (!code.trim()) { addToast('Editor is empty!', 'error'); return; }

    const existing = scripts.find(s => s.name === name);
    let updated: ScriptItem[];
    if (existing) {
      updated = scripts.map(s => s.name === name ? { ...s, code } : s);
      addToast(`"${name}" updated!`, 'success');
    } else {
      updated = [...scripts, { id: Date.now(), name, code, createdAt: Date.now() }];
      addToast(`"${name}" saved!`, 'success');
    }
    setScripts(updated);
    saveScripts(updated);
    setScriptName('');
  };

  const handleDelete = (id: number, name: string) => {
    const updated = scripts.filter(s => s.id !== id);
    setScripts(updated);
    saveScripts(updated);
    addToast(`"${name}" deleted`, 'info');
  };

  const handleExecuteScript = (s: ScriptItem) => {
    setCode(s.code);
    setActiveTab('execute');
    addToast(`"${s.name}" loaded — press Execute`, 'success');
  };

  const handleSaveCurrentScript = () => {
    if (!code.trim()) { addToast('Editor is empty!', 'error'); return; }
    setScriptName('My Script ' + (scripts.length + 1));
    addToast('Enter a name and press Save', 'info');
  };

  return (
    <div className="flex flex-col h-full gap-3">
      {/* Header */}
      <div className="flex justify-between items-center bg-[#070b16] border border-[#003388] rounded-lg p-[10px]">
        <div className="flex items-center gap-3 pl-2">
          <HomeIcon className="w-6 h-6 text-white" />
          <span className="text-white font-bold text-[17px]">Saved Scripts</span>
          <span className="text-[#0055cc] text-[12px] font-bold ml-1">({scripts.length})</span>
        </div>
        <div className="relative">
          <SearchIcon className="w-[14px] h-[14px] text-gray-400 absolute left-3 top-1/2 -translate-y-1/2" />
          <input
            type="text"
            value={search}
            onChange={e => setSearch(e.target.value)}
            placeholder="Search..."
            className="bg-[#03050a] border border-[#003388] rounded-[4px] py-[6px] pl-9 pr-3 text-[13px] text-gray-300 focus:outline-none focus:border-[#0055ff] w-48"
          />
        </div>
      </div>

      {/* Script List */}
      <div className="flex-1 bg-[#070b16] border border-[#003388] rounded-lg p-[6px] overflow-y-auto lua-scrollbar">
        {filtered.length === 0 ? (
          <div className="h-full flex flex-col items-center justify-center text-[#334466] text-[14px]">
            <CodeIcon className="w-12 h-12 mb-3 opacity-30" />
            <p className="font-bold">{search ? 'No scripts found' : 'No saved scripts yet'}</p>
            <p className="text-[12px] mt-1">Write code and save it here</p>
          </div>
        ) : (
          <div className="flex flex-col gap-[6px]">
            {filtered.map(script => (
              <div key={script.id} className="bg-[#0a0f20] border border-[#0044aa] rounded-[4px] p-3 flex items-center justify-between group hover:border-[#0066ff] transition-colors">
                <div className="flex items-center gap-4 min-w-0 flex-1">
                  <div className="w-11 h-11 bg-[#04060d] border border-[#003388] rounded-[4px] flex items-center justify-center shrink-0">
                    <CodeIcon className="w-5 h-5 text-white" />
                  </div>
                  <div className="flex flex-col min-w-0">
                    <span className="text-white font-bold text-[14px] truncate">{script.name}</span>
                    <span className="text-gray-500 text-[12px] font-mono truncate">{script.code.split('\n')[0]}</span>
                  </div>
                </div>
                <div className="flex gap-2 shrink-0 ml-3">
                  <button
                    onClick={() => handleExecuteScript(script)}
                    className="bg-[#0055ff] hover:bg-[#0044cc] active:scale-95 border border-[#0066ff] rounded-[4px] px-3 py-[6px] flex items-center gap-[6px] transition-all"
                  >
                    <PlayIcon className="w-[12px] h-[12px] text-white" />
                    <span className="text-white font-bold text-[12px]">Execute</span>
                  </button>
                  <button
                    onClick={() => handleDelete(script.id, script.name)}
                    className="bg-[#aa0022] hover:bg-[#880011] active:scale-95 border border-[#ff0033] rounded-[4px] px-3 py-[6px] flex items-center gap-[6px] transition-all"
                  >
                    <TrashIcon className="w-[12px] h-[12px] text-white" />
                    <span className="text-white font-bold text-[12px]">Delete</span>
                  </button>
                </div>
              </div>
            ))}
          </div>
        )}
      </div>

      {/* Bottom Save Bar */}
      <div className="flex gap-2 shrink-0">
        <button
          onClick={handleSaveCurrentScript}
          className="bg-[#0a0f20] hover:bg-[#0d1428] active:scale-[0.98] border border-[#003388] rounded-[4px] px-4 py-[10px] flex items-center justify-center gap-2 transition-all whitespace-nowrap"
        >
          <SaveIcon className="w-[18px] h-[18px] text-white" />
          <span className="text-white font-bold text-[14px]">Save Script</span>
        </button>
        <input
          type="text"
          value={scriptName}
          onChange={e => setScriptName(e.target.value)}
          onKeyDown={e => e.key === 'Enter' && handleSave()}
          placeholder="Script Name..."
          className="flex-1 bg-[#040610] border border-[#003388] rounded-[4px] px-4 text-gray-300 placeholder-gray-500 focus:outline-none focus:border-[#0055ff] text-[14px]"
        />
        <button
          onClick={handleSave}
          className="bg-[#0055ff] hover:bg-[#0044cc] active:scale-[0.98] border border-[#0066ff] rounded-[4px] px-6 py-[10px] flex items-center justify-center gap-2 transition-all whitespace-nowrap"
        >
          <SaveIcon className="w-[18px] h-[18px] text-white" />
          <span className="text-white font-bold text-[14px]">Save</span>
        </button>
      </div>
    </div>
  );
};

// ================================================================
// TAB: SETTINGS
// ================================================================

const SettingsTab = () => (
  <div className="flex flex-col h-full gap-3"><div className="flex items-center gap-3 pl-2 mb-1"><SettingsIcon className="w-6 h-6 text-white"/><span className="text-white font-bold text-[17px]">Settings</span></div>
  <div className="bg-[#070b16] border border-[#003388] rounded-lg p-[14px]"><div className="text-white font-bold text-[15px]">Local interpreter</div><div className="text-gray-400 text-[13px] mt-2">Always uses the built-in educational Lua subset. It has no external game integration, privileged runtime, or network execution.</div><div className="text-green-300 text-[13px] mt-3">Active • local only</div></div></div>
);

// ================================================================
// TAB: ABOUT
// ================================================================

interface AboutTabProps {
  addToast: (text: string, type: ToastMessage['type']) => void;
}

const AboutTab = ({ addToast }: AboutTabProps) => {
  return (
    <div className="flex flex-col h-full gap-3">
      <div className="flex items-center gap-3 pl-2 mb-1">
        <InfoIcon className="w-6 h-6 text-white" />
        <span className="text-white font-bold text-[17px]">About</span>
      </div>

      <div className="flex-1 bg-[#070b16] border border-[#003388] rounded-lg p-6 flex flex-col justify-between relative overflow-hidden">
        <div className="flex gap-8 items-center relative z-10">
          <div className="w-[140px] h-[140px] bg-[#04060d] border-[1.5px] border-[#0055ff] rounded-2xl flex items-center justify-center shadow-[0_0_25px_rgba(0,85,255,0.25)]">
            <LuaMark className="w-[85px] h-[85px] text-[#0066ff] drop-shadow-[0_0_15px_rgba(0,102,255,0.9)]" />
          </div>

          <div className="flex flex-col">
            <h1 className="text-[44px] font-black italic tracking-wider text-white glow-text leading-none mb-1">Lua Workshop</h1>
            <p className="text-[#a0b0d0] font-semibold text-[15px]">Local Lua Sandbox</p>
            <p className="text-[#a0b0d0] text-[14px] mt-[6px]">Version 1.0.0</p>

            <div className="h-[1px] w-[260px] bg-[#0044aa] my-[14px]" />

            <div className="flex items-center gap-3">
              <InfoIcon className="w-[26px] h-[26px] text-white" />
              <div className="flex flex-col">
                <p className="font-bold text-[13px] text-white">A local, educational Lua playground</p>
                <p className="text-[12px] text-[#a0b0d0]">A local educational Lua subset interpreter.</p>
              </div>
            </div>
          </div>
        </div>

        <button
          onClick={() => {
            addToast('Lua Workshop runs locally in this preview.', 'info');
          }}
          className="w-full bg-[#0a0f20] hover:bg-[#0d1428] active:scale-[0.99] border border-[#003388] rounded-[4px] py-3 flex items-center justify-center gap-3 transition-all mt-auto relative z-10"
        >
          <InfoIcon className="w-5 h-5 text-white" />
          <span className="text-white font-bold text-[15px] tracking-wide">About Lua Workshop</span>
        </button>
      </div>
    </div>
  );
};

// ================================================================
// MAIN APP
// ================================================================

export default function App() {
  const [activeTab, setActiveTab] = useState('execute');
  const [code, setCode] = useState('');
  const [consoleOutput, setConsoleOutput] = useState<string[]>([]);
  const [scripts, setScripts] = useState<ScriptItem[]>([]);

  // Settings
  

  // Toasts
  const { toasts, addToast } = useToast();

  // Window state
  const [minimized, setMinimized] = useState(false);

  // Load saved scripts on mount.
  useEffect(() => { setScripts(loadScripts()); }, []);

  const handleExecute = useCallback((luaCode: string) => {
    if (!luaCode.trim()) {
      setConsoleOutput(['[ERROR] No code to execute']);
      return;
    }
    const output = executeLua(luaCode);
    setConsoleOutput(output);
  }, []);

  const tabs = [
    { id: 'execute', label: 'Execute', icon: CodeIcon },
    { id: 'home', label: 'Home', icon: HomeIcon },
    { id: 'settings', label: 'Settings', icon: SettingsIcon },
    { id: 'about', label: 'About', icon: InfoIcon },
  ];

  return (
    <div className="min-h-screen bg-[#070b14] flex items-center justify-center p-4">
      <ToastContainer toasts={toasts} />

      {/* Lua Workshop Window */}
      <div className={`relative w-[800px] transition-all duration-300 ${minimized ? 'h-[46px]' : 'h-[460px]'}`}>
        <div className="absolute inset-0 bg-[#02040a] rounded-xl border border-[#0044aa] sci-fi-border flex flex-col overflow-hidden">

          {/* Title Bar */}
          <div className="h-[46px] shrink-0 flex items-center justify-between border-b border-[#003388] bg-[#04060d]">
            <div className="flex items-center gap-2 pl-[18px]">
              <LuaMark className="w-7 h-7 text-[#0066ff] drop-shadow-[0_0_8px_rgba(0,102,255,0.8)]" />
              <span className="text-[22px] font-black italic tracking-wide text-white glow-text">Lua Workshop</span>
            </div>

            <div className="flex h-full border-l border-[#003388]">
              <button
                onClick={() => setMinimized(!minimized)}
                className="w-12 h-full flex items-center justify-center text-white hover:bg-white/10 transition-colors"
              >
                <svg width="14" height="2" viewBox="0 0 14 2" fill="currentColor"><path d="M0 0h14v2H0z"/></svg>
              </button>
              <button
                onClick={() => setMinimized(true)}
                className="w-12 h-full flex items-center justify-center text-white hover:bg-[#e00022] transition-colors border-l border-[#003388]/50"
              >
                <svg width="14" height="14" viewBox="0 0 14 14" fill="currentColor"><path d="M14 1.41L12.59 0L7 5.59L1.41 0L0 1.41L5.59 7L0 12.59L1.41 14L7 8.41L12.59 14L14 12.59L8.41 7z"/></svg>
              </button>
            </div>
          </div>

          {/* Body */}
          {!minimized && (
            <div className="flex-1 flex overflow-hidden">
              {/* Sidebar */}
              <div className="w-[100px] bg-[#03050a] border-r border-[#003388] flex flex-col px-2 py-3 gap-[6px]">
                {tabs.map(tab => {
                  const isActive = activeTab === tab.id;
                  return (
                    <button
                      key={tab.id}
                      onClick={() => setActiveTab(tab.id)}
                      className={`w-full flex flex-col items-center justify-center py-[10px] gap-[6px] rounded-lg transition-all duration-200 border
                        ${isActive
                          ? 'bg-[#0055ff]/25 border-[#0066ff] shadow-[0_0_12px_rgba(0,85,255,0.4)]'
                          : 'bg-transparent border-transparent hover:bg-white/5'
                        }`}
                    >
                      <tab.icon className={`w-[26px] h-[26px] ${isActive ? 'text-white' : 'text-[#a0b0d0]'}`} />
                      <span className={`text-[12px] font-bold tracking-tight ${isActive ? 'text-white' : 'text-[#a0b0d0]'}`}>
                        {tab.label}
                      </span>
                    </button>
                  );
                })}
              </div>

              {/* Content */}
              <div className="flex-1 p-[14px] bg-[#02040a]">
                {activeTab === 'execute' && (
                  <ExecuteTab
                    code={code}
                    setCode={setCode}
                    onExecute={handleExecute}
                    consoleOutput={consoleOutput}
                    addToast={addToast}
                  />
                )}
                {activeTab === 'home' && (
                  <HomeTab
                    scripts={scripts}
                    setScripts={setScripts}
                    code={code}
                    setCode={setCode}
                    setActiveTab={setActiveTab}
                    addToast={addToast}
                  />
                )}
                {activeTab === 'settings' && (
                  <SettingsTab />
                )}
                {activeTab === 'about' && (
                  <AboutTab addToast={addToast} />
                )}
              </div>
            </div>
          )}
        </div>
      </div>
    </div>
  );
}
