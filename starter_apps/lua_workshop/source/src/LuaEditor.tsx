import { useRef, useCallback, useEffect } from 'react';

// =====================================================
// LUA SYNTAX HIGHLIGHTER (custom, no library needed)
// =====================================================

const LUA_KEYWORDS = new Set([
  'and','break','do','else','elseif','end','false','for','function',
  'goto','if','in','local','nil','not','or','repeat','return','then',
  'true','until','while'
]);

const LUA_BUILTINS = new Set([
  'print','tostring','tonumber','type','pairs','ipairs','next',
  'select','unpack','rawget','rawset','rawequal','rawlen',
  'setmetatable','getmetatable','require','pcall','xpcall','error',
  'assert','collectgarbage','dofile','load','loadfile','loadstring',
  'warn','_VERSION','_G',
  // string lib
  'string','table','math','io','os','coroutine','package','utf8',
  // General Lua editor built-ins only.
]);

const LUA_SPECIAL = new Set([
  'self','_ENV','_G','_VERSION',
]);

type TokenType =
  | 'keyword'
  | 'builtin'
  | 'special'
  | 'string'
  | 'comment'
  | 'number'
  | 'operator'
  | 'bracket'
  | 'punctuation'
  | 'function_call'
  | 'plain';

interface Token {
  type: TokenType;
  value: string;
}

function tokenizeLua(line: string): Token[] {
  const tokens: Token[] = [];
  let i = 0;

  while (i < line.length) {
    // ── Long string [[ ... ]] (single line part)
    if (line[i] === '[' && line[i + 1] === '[') {
      let j = i + 2;
      while (j < line.length && !(line[j] === ']' && line[j + 1] === ']')) j++;
      j = Math.min(j + 2, line.length);
      tokens.push({ type: 'string', value: line.slice(i, j) });
      i = j;
      continue;
    }

    // ── Single-line comment --
    if (line[i] === '-' && line[i + 1] === '-') {
      tokens.push({ type: 'comment', value: line.slice(i) });
      break;
    }

    // ── String " ... "
    if (line[i] === '"' || line[i] === "'") {
      const quote = line[i];
      let j = i + 1;
      while (j < line.length && !(line[j] === quote && line[j - 1] !== '\\')) j++;
      tokens.push({ type: 'string', value: line.slice(i, j + 1) });
      i = j + 1;
      continue;
    }

    // ── Number
    if (/[0-9]/.test(line[i]) || (line[i] === '.' && /[0-9]/.test(line[i + 1] ?? ''))) {
      let j = i;
      // hex
      if (line[i] === '0' && (line[i + 1] === 'x' || line[i + 1] === 'X')) {
        j += 2;
        while (j < line.length && /[0-9a-fA-F_]/.test(line[j])) j++;
      } else {
        while (j < line.length && /[0-9._eE]/.test(line[j])) {
          if ((line[j] === 'e' || line[j] === 'E') && (line[j + 1] === '+' || line[j + 1] === '-')) j++;
          j++;
        }
      }
      tokens.push({ type: 'number', value: line.slice(i, j) });
      i = j;
      continue;
    }

    // ── Identifier / keyword / builtin
    if (/[a-zA-Z_]/.test(line[i])) {
      let j = i;
      while (j < line.length && /[a-zA-Z0-9_]/.test(line[j])) j++;
      const word = line.slice(i, j);

      // check if it's a function call: word(
      let k = j;
      while (k < line.length && line[k] === ' ') k++;
      const isFuncCall = line[k] === '(';

      let type: TokenType = 'plain';
      if (LUA_KEYWORDS.has(word)) type = 'keyword';
      else if (LUA_SPECIAL.has(word)) type = 'special';
      else if (LUA_BUILTINS.has(word)) type = 'builtin';
      else if (isFuncCall) type = 'function_call';

      tokens.push({ type, value: word });
      i = j;
      continue;
    }

    // ── Brackets
    if ('()[]{}'.includes(line[i])) {
      tokens.push({ type: 'bracket', value: line[i] });
      i++;
      continue;
    }

    // ── Operators
    if ('+-*/%^#&|~<>='.includes(line[i])) {
      let j = i + 1;
      // multi-char operators
      while (j < line.length && '+-*/%^#&|~<>='.includes(line[j]) && j - i < 3) j++;
      tokens.push({ type: 'operator', value: line.slice(i, j) });
      i = j;
      continue;
    }

    // ── Punctuation
    if ('.,;:'.includes(line[i])) {
      tokens.push({ type: 'punctuation', value: line[i] });
      i++;
      continue;
    }

    // ── Whitespace → plain
    tokens.push({ type: 'plain', value: line[i] });
    i++;
  }

  return tokens;
}

const TOKEN_COLOR: Record<TokenType, string> = {
  keyword:       '#ff79c6',   // pink
  builtin:       '#8be9fd',   // cyan
  special:       '#ff5555',   // red
  string:        '#f1fa8c',   // yellow
  comment:       '#6272a4',   // muted blue-grey
  number:        '#bd93f9',   // purple
  operator:      '#ff79c6',   // pink
  bracket:       '#ffb86c',   // orange
  punctuation:   '#f8f8f2',   // white
  function_call: '#50fa7b',   // green
  plain:         '#f8f8f2',   // white
};

function HighlightedLine({ line }: { line: string }) {
  const tokens = tokenizeLua(line);
  if (tokens.length === 0) return <span>&nbsp;</span>;
  return (
    <>
      {tokens.map((tok, idx) => (
        <span key={idx} style={{ color: TOKEN_COLOR[tok.type] }}>
          {tok.value}
        </span>
      ))}
    </>
  );
}

// =====================================================
// MAIN EDITOR COMPONENT
// =====================================================

interface LuaEditorProps {
  value: string;
  onChange: (val: string) => void;
}

export default function LuaEditor({ value, onChange }: LuaEditorProps) {
  const textareaRef = useRef<HTMLTextAreaElement>(null);
  const highlightRef = useRef<HTMLDivElement>(null);
  const lineNumRef   = useRef<HTMLDivElement>(null);
  const containerRef = useRef<HTMLDivElement>(null);

  const lines = value.split('\n');
  const lineCount = lines.length;

  // Sync horizontal + vertical scroll between textarea ↔ highlight layer
  const syncScroll = useCallback(() => {
    const ta = textareaRef.current;
    const hl = highlightRef.current;
    const ln = lineNumRef.current;
    if (!ta || !hl || !ln) return;
    hl.scrollTop  = ta.scrollTop;
    hl.scrollLeft = ta.scrollLeft;
    ln.scrollTop  = ta.scrollTop;
  }, []);

  // Tab key → insert 2 spaces
  const handleKeyDown = useCallback((e: React.KeyboardEvent<HTMLTextAreaElement>) => {
    if (e.key === 'Tab') {
      e.preventDefault();
      const ta = e.currentTarget;
      const start = ta.selectionStart;
      const end   = ta.selectionEnd;
      const next  = value.slice(0, start) + '  ' + value.slice(end);
      onChange(next);
      requestAnimationFrame(() => {
        ta.selectionStart = ta.selectionEnd = start + 2;
      });
    }
  }, [value, onChange]);

  // keep highlight scroll in sync when value changes
  useEffect(() => { syncScroll(); }, [value, syncScroll]);

  const LINE_H = 24; // px — must match CSS line-height

  return (
    <div
      ref={containerRef}
      className="flex-1 flex overflow-hidden rounded-lg border border-[#0044aa] bg-[#040610]"
      style={{ minHeight: 0 }}
    >
      {/* ── Line Numbers ── */}
      <div
        ref={lineNumRef}
        className="shrink-0 overflow-hidden select-none"
        style={{
          width: 44 + String(lineCount).length * 7,
          background: '#060a15',
          borderRight: '1px solid #003388',
          paddingTop: 14,
          paddingBottom: 14,
        }}
      >
        {Array.from({ length: lineCount }, (_, i) => (
          <div
            key={i}
            style={{
              height: LINE_H,
              lineHeight: `${LINE_H}px`,
              textAlign: 'right',
              paddingRight: 10,
              paddingLeft: 8,
              color: '#0055cc',
              fontSize: 13,
              fontFamily: "'Fira Code', 'Cascadia Code', 'Consolas', monospace",
            }}
          >
            {i + 1}
          </div>
        ))}
      </div>

      {/* ── Editor pane ── */}
      <div className="flex-1 relative overflow-hidden">

        {/* Syntax-highlighted backdrop */}
        <div
          ref={highlightRef}
          aria-hidden="true"
          style={{
            position: 'absolute',
            inset: 0,
            padding: '14px 14px 14px 14px',
            fontFamily: "'Fira Code', 'Cascadia Code', 'Consolas', monospace",
            fontSize: 13,
            lineHeight: `${LINE_H}px`,
            whiteSpace: 'pre',
            overflowX: 'hidden',
            overflowY: 'hidden',
            pointerEvents: 'none',
            userSelect: 'none',
            wordBreak: 'keep-all',
            color: '#f8f8f2',
          }}
        >
          {lines.map((line, idx) => (
            <div key={idx} style={{ height: LINE_H, minWidth: '100%' }}>
              {line === '' ? <>&nbsp;</> : <HighlightedLine line={line} />}
            </div>
          ))}
        </div>

        {/* Invisible textarea on top — captures all input */}
        <textarea
          ref={textareaRef}
          value={value}
          onChange={e => onChange(e.target.value)}
          onScroll={syncScroll}
          onKeyDown={handleKeyDown}
          spellCheck={false}
          autoComplete="off"
          autoCorrect="off"
          autoCapitalize="off"
          placeholder={value === '' ? '-Enter your Lua code here...' : ''}
          style={{
            position: 'absolute',
            inset: 0,
            padding: '14px',
            fontFamily: "'Fira Code', 'Cascadia Code', 'Consolas', monospace",
            fontSize: 13,
            lineHeight: `${LINE_H}px`,
            color: 'transparent',
            caretColor: '#ffffff',
            background: 'transparent',
            border: 'none',
            outline: 'none',
            resize: 'none',
            overflowX: 'auto',
            overflowY: 'auto',
            whiteSpace: 'pre',
            wordBreak: 'keep-all',
            zIndex: 10,
          }}
          className="lua-scrollbar placeholder-[#334466]"
        />
      </div>
    </div>
  );
}
