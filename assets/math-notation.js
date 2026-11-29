/* Trusted math layout; input is still plain question-bank text, never HTML. */
(function (root, factory) {
  const api = factory();
  if (typeof module !== 'undefined' && module.exports) module.exports = api;
  else root.MathNotation = api;
})(typeof globalThis !== 'undefined' ? globalThis : this, function () {
  const escape = value => String(value).replace(/[&<>"']/g, c =>
    ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' })[c]);
  const vulgar = { '¼':'1/4', '½':'1/2', '¾':'3/4', '⅐':'1/7', '⅑':'1/9', '⅒':'1/10',
    '⅓':'1/3', '⅔':'2/3', '⅕':'1/5', '⅖':'2/5', '⅗':'3/5', '⅘':'4/5', '⅙':'1/6',
    '⅚':'5/6', '⅛':'1/8', '⅜':'3/8', '⅝':'5/8', '⅞':'7/8' };
  const math = body => '<math class="question-math" xmlns="http://www.w3.org/1998/Math/MathML">' + body + '</math>';
  const node = value => /^[-−+]?\d+(\.\d+)?$/.test(value.trim())
    ? '<mn>' + escape(value.trim()) + '</mn>' : '<mtext>' + escape(value.trim()) + '</mtext>';
  const fraction = (a,b) => '<mfrac><mrow>' + parts(a,true) + '</mrow><mrow>' + parts(b,true) + '</mrow></mfrac>';
  const vector = (a,b) => '<mrow><mo>(</mo><mtable columnalign="center"><mtr><mtd>' + parts(a,true)
    + '</mtd></mtr><mtr><mtd>' + parts(b,true) + '</mtd></mtr></mtable><mo>)</mo></mrow>';
  const script = (base, value, type) => '<m' + type + '>' + node(base) + node(value) + '</m' + type + '>';

  // Numeric x/y with obvious boundaries is safe. Deliberately do not interpret
  // adjacency or dashes as a fraction: those may encode powers or subtraction.
  const token = /(?<![A-Za-z0-9./⁄])\d+(?:\.\d+)?[ \t]*[/⁄][ \t]*\d+(?:\.\d+)?(?![A-Za-z0-9./⁄])|[¼½¾⅐⅑⅒⅓⅔⅕⅖⅗⅘⅙⅚⅛⅜⅝⅞]|[A-Za-z0-9]+[\^_]\([^()\n]+\)|[A-Za-z0-9]+\^-?\d+(?![A-Za-z0-9])/gu;
  function basic(s, embedded) {
    let out = '', at = 0;
    const plain = embedded ? node : escape;
    for (const match of s.matchAll(token)) {
      if (match.index > at) out += plain(s.slice(at,match.index));
      const t = vulgar[match[0]] || match[0];
      let item;
      const f = t.match(/^([\d.]+)\s*[/⁄]\s*([\d.]+)$/u);
      if (f) item = fraction(f[1],f[2]);
      else {
        const [,base,mark,value] = t.match(/^([A-Za-z0-9]+)([\^_])(.+)$/u);
        item = script(base,value.replace(/^\((.*)\)$/u,'$1'),mark === '^' ? 'sup' : 'sub');
      }
      out += embedded ? item : math(item);
      at = match.index + match[0].length;
    }
    return out + (at < s.length ? plain(s.slice(at)) : '');
  }

  function structured(s, start, opener) {
    const closer = opener === '⟦' ? '⟧' : '⟩';
    const divider = opener === '⟦' ? '⁄' : ';';
    const stack = [closer];
    let split = -1;
    for (let i = start + 1; i < s.length; i++) {
      const c = s[i];
      if (c === '⟦' || c === '⟨') stack.push(c === '⟦' ? '⟧' : '⟩');
      else if (c === stack[stack.length - 1]) {
        stack.pop();
        if (!stack.length) {
          if (split <= start+1 || split >= i-1) return null;
          return { end:i, body:(opener === '⟦' ? fraction : vector)(s.slice(start+1,split),s.slice(split+1,i)) };
        }
      } else if (stack.length === 1 && c === divider && split === -1) split = i;
    }
    return null;
  }

  function parts(text, embedded = false) {
    const input = String(text);
    let output = '', at = 0;
    for (let i = 0; i < input.length; i++) {
      const c = input[i];
      if (c !== '⟦' && c !== '⟨') continue;
      const part = structured(input,i,c);
      if (!part) continue;
      output += basic(input.slice(at,i),embedded) + (embedded ? part.body : math(part.body));
      i = part.end;
      at = i + 1;
    }
    return output + basic(input.slice(at),embedded);
  }

  return { render: parts };
});
