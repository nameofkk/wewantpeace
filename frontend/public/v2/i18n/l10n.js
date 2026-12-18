/* 새 화면(/v2) 언어 사전 엔진
 *
 * 원문은 영어입니다. 시안(index.html)은 영어로만 쓰고, 다른 언어는 i18n/<언어>.js 사전이
 * 화면에 보이는 영어 문장을 그 언어로 바꿉니다. 사전에 없는 문장은 영어 그대로 보입니다 (대체 언어 = 영어).
 * 그래서 시안의 영어 문장은 마음대로 고쳐도 되고, 고친 문장은 사전에 넣기 전까지 영어로 보입니다.
 *   번역 빠진 문장 찾기: node design/prototype/check/i18n.js ko
 *
 * 언어 고르기: window.WWP_LANG (운영 /v2 는 V2App 이 넣습니다), 시안 단독으로 볼 때는 index.html?lang=ko
 *
 * 사전 파일 모양 (감싼 줄만 벗기면 JSON):
 *   WWPL10N.add("ko", {
 *     "text":     { "영어 원문": "번역", ... },        원문은 앞뒤 공백을 떼고 공백을 하나로 줄인 문장
 *     "patterns": [ ["^(\\d+) outlets$", "$1곳"], ... ],  숫자·이름이 섞인 문장. ^…$ 로 문장 전체를 잡습니다.
 *                                                     $1 은 그대로, $t1 은 1번 묶음을 사전으로 한 번 더 번역합니다.
 *     "css":      "..."                                그 언어에서만 쓰는 스타일 (예: 한국어 줄바꿈)
 *   });
 *   앞뒤 공백: 원문 조각("<b>17</b> outlets" 의 " outlets") 앞뒤에 공백이 있으면 번역에도 붙입니다.
 *   번역 맨 앞이나 맨 뒤에 "|" 를 쓰면 그쪽 공백을 붙이지 않습니다 (" outlets" → "|곳" 이면 "17곳").
 *
 * 바꾸는 곳: 글자, 그리고 placeholder·title·aria-label·alt 속성.
 * 안 바꾸는 곳: script·style·textarea·code·pre, translate="no" 가 붙은 곳, 사용자가 입력한 값, 캔버스에 그린 글자
 * (기체 표기 스텐실은 실제 우주선처럼 영어로 둡니다).
 */
(function () {
  'use strict';
  if (window.WWPL10N && window.WWPL10N.v) return;
  var L = (window.WWPL10N = { v: 1, base: 'en', missing: {} });
  var q = /[?&]lang=([a-zA-Z]{2,3}(?:-[a-zA-Z]{2,4})?)/.exec(location.search);
  L.lang = String(window.WWP_LANG || (q && q[1]) || L.base).toLowerCase();

  var D = null, PAT = [], root = null, obs = null;
  var seenT = new WeakMap(), seenA = new WeakMap();
  var outs = new Set(); /* 이미 번역해 넣은 문장. 시안이 번역된 글자를 복사해 새로 붙여도 다시 찾지 않습니다 */
  var ATTRS = ['placeholder', 'title', 'aria-label', 'alt'];
  var SKIP = /^(SCRIPT|STYLE|NOSCRIPT|TEXTAREA|CODE|PRE|TITLE)$/;
  var LATIN = /[A-Za-z]/;

  var norm = function (s) {
    return String(s).replace(/[    ]/g, ' ').replace(/[⁠​­]/g, '').replace(/\s+/g, ' ').trim();
  };

  /* 한 문장 번역. 없으면 null */
  var tr = function (k) {
    if (!D || !k || !LATIN.test(k)) return null;
    if (Object.prototype.hasOwnProperty.call(D.text, k)) return D.text[k];
    for (var i = 0; i < PAT.length; i++) {
      var p = PAT[i], m = p[0].exec(k);
      if (!m) continue;
      /* 번역한 조각이 마침표로 끝나는데(러시아어 날짜 "18 дек. 2027 г.") 문장도 바로 마침표가 오면 하나만 남깁니다 */
      return p[1].replace(/\$(t?)(\d)/g, function (_, t, n) {
        var g = m[+n] == null ? '' : m[+n];
        if (!t) return g;
        var v = tr(norm(g));
        v = v == null ? g : v.replace(/^\||\|$/g, '');
        return /\.$/.test(v) ? v + '\u0000' : v;
      }).replace(/\.\u0000\./g, '.').replace(/\u0000/g, '');
    }
    var r = region(k);
    if (r != null) return r;
    return countries(k);
  };

  /* 나라 이름: 사전에 없는 나라(데이터에 나오는 모든 나라)는 브라우저가 가진 나라 이름표(Intl.DisplayNames)로 바꿉니다.
   * 영어 이름("Saudi Arabia")이 글 한 조각 전체와 똑같을 때만. 사전에 넣은 이름이 언제나 먼저입니다 */
  var REG = null, has = function (o, k) { return Object.prototype.hasOwnProperty.call(o, k); };
  var region = function (k) {
    if (REG === null) {
      REG = {};
      try {
        var en = new Intl.DisplayNames(['en'], { type: 'region' }), to = new Intl.DisplayNames([L.lang], { type: 'region' });
        var A = 'ABCDEFGHIJKLMNOPQRSTUVWXYZ';
        for (var i = 0; i < 26; i++) for (var j = 0; j < 26; j++) {
          var c = A[i] + A[j], e, t;
          try { e = en.of(c); t = to.of(c); } catch (x) { continue; }
          if (e && t && e !== c && t !== c && !/^Unknown/.test(e)) REG[e] = t;
        }
      } catch (x) { /* 오래된 브라우저: 나라 이름은 영어 그대로 */ }
    }
    return has(REG, k) ? REG[k] : null;
  };
  /* 나라 이름만 쉼표로 이은 줄("Ukraine, Iran, Japan")은 하나씩 바꿔 그 언어의 쉼표로 잇습니다 */
  var countries = function (k) {
    var parts = k.split(', ');
    if (parts.length < 2) return null;
    var out = [];
    for (var i = 0; i < parts.length; i++) {
      var p = parts[i];
      if (region(p) == null) return null;
      out.push((has(D.text, p) ? D.text[p] : REG[p]).replace(/^\||\|$/g, ''));
    }
    return out.join(/^(zh|ja)/.test(L.lang) ? '\u3001' : /^ar/.test(L.lang) ? '\u060c ' : ', ');
  };
  L.t = function (s) {
    var v = tr(norm(s));
    return v == null ? s : v.replace(/^\||\|$/g, '');
  };

  var miss = function (k) {
    if (k.length > 400) return;
    L.missing[k] = (L.missing[k] || 0) + 1;
  };

  var skipEl = function (el) {
    if (!el || el.nodeType !== 1) return true;
    if (SKIP.test(el.nodeName)) return true;
    return !!(el.closest && el.closest('script,style,textarea,code,pre,[translate="no"]'));
  };

  var inScope = function (n) {
    if (!root) return false;
    if (root === document.body || root.contains(n)) return true;
    var e = n.nodeType === 1 ? n : n.parentElement;
    /* 시안 스크립트가 body 에 바로 붙이는 날아가는 이름표 */
    return !!(e && e.closest && e.closest('.fly'));
  };

  var withSpace = function (raw, v) {
    var lead = /^\s/.test(raw) && v[0] !== '|' ? ' ' : '';
    var trail = /\s$/.test(raw) && v[v.length - 1] !== '|' ? ' ' : '';
    return lead + v.replace(/^\||\|$/g, '') + trail;
  };

  /* 중국어·일본어: 굵은 글씨·숫자 칸 바로 뒤에 홀로 남은 영어 마침표 "." 를 "。" 로 (라틴 글자가 없어 사전을 안 거치는 조각) */
  var fullStop = function (n) {
    if (!/^(zh|ja)/.test(L.lang) || !/^\.\s*$/.test(n.data)) return;
    var p = n.previousSibling;
    if (!p || p.nodeType !== 1 || skipEl(n.parentNode)) return;
    n.data = '\u3002';
  };

  /* 줄바꿈 손질: 숫자와 그 뒤 단위가 서로 다른 줄로 갈라지지 않게 그 사이 공백을 줄바꿈 없는 공백(U+00A0)으로 바꿉니다.
   * 한국어 "다섯 개", "세 곳", "할 수 있습니다"의 "할 수", 중국어·일본어 "5 家" 처럼 숫자 뒤에 띄운 한자.
   * 중국어·일본어에서 숫자 바로 뒤에 붙은 한자·가나("17日", "2つ")는 글자 사이에서도 줄이 바뀌므로 단어 잇개(U+2060)를 넣습니다.
   * 중국어·일본어 글 조각의 마지막 두 글자도 단어 잇개로 묶어, 마지막 줄에 한 글자("启。", "る")만 남지 않게 합니다 (W3C clreq 의 외톨이 기준).
   * 번역한 글과, 사전을 안 거치는 그 언어 글(서버가 보낸 기사 제목 등) 모두에 씁니다. norm() 이 U+00A0 을 공백으로 되돌려 사전 찾기는 그대로입니다 */
  var KO_NUM = '(\\d[\\d,.]*|한|두|세|네|다섯|여섯|일곱|여덟|아홉|열|스무|몇|여러|수십|수백|수천|첫|한두|두세|서너)';
  var KO_CTR = '(?:개|곳|명|건|번|가지|시간|분|초|일|주|달|개월|년|해|살|배|장|쪽|줄|칸|단계|차례|군데|개국|번째|위|계단|매체|나라|사람|편|회|차|대|자|글자|국|종|점|%)';
  var GLUE = null;
  var glue = function (s) {
    if (GLUE === null) {
      GLUE = /^ko/.test(L.lang)
        ? [[new RegExp('(^|[\\s(\\[\u201c"\u2018\'])' + KO_NUM + ' (?=' + KO_CTR + ')', 'g'), '$1$2\u00a0'],
           [/(\S) 수 (?=(?:있|없))/g, '$1\u00a0수 ']]
        : /^(zh|ja)/.test(L.lang) ? [[/(\d) (?=[\u3400-\u9fff])/g, '$1\u00a0'],
           [/(\d)(?=[\u3040-\u30ff\u3400-\u9fff])/g, '$1\u2060'],
           [/([\u3040-\u30ff\u3400-\u9fff])([\u3040-\u30ff\u3400-\u9fff][\u3001\u3002\uff01\uff1f\uff0c\uff1a\uff1b\u300d\u300f\uff09\u3011\u300b\u201d\u2019.!?)]*\s*)$/, '$1\u2060$2']] : [];
    }
    for (var i = 0; i < GLUE.length; i++) s = s.replace(GLUE[i][0], GLUE[i][1]);
    return s;
  };
  /* 숫자와 단위가 서로 다른 글 조각에 있을 때(<span class="num">$49</span>起, <b>3</b> 곳): 앞 조각 끝이 숫자면 이 조각 머리를 붙입니다 */
  var BLK = /^(P|DIV|LI|DD|DT|TD|TH|H[1-6]|SECTION|ARTICLE|ASIDE|HEADER|FOOTER|MAIN|NAV|BUTTON|LABEL|FIGCAPTION|BLOCKQUOTE|BODY|UL|OL|DL|TABLE|TR|FORM|FIELDSET)$/;
  var prevTxt = function (n) {
    var p = n;
    while (!p.previousSibling) {
      p = p.parentNode;
      if (!p || p.nodeType !== 1 || BLK.test(p.nodeName)) return '';
    }
    var q = p.previousSibling;
    while (q && q.nodeType === 1 && !BLK.test(q.nodeName) && q.lastChild) q = q.lastChild;
    return q && q.nodeType === 3 ? q.data : '';
  };
  var glueHead = function (n, s) {
    if (/^ko/.test(L.lang)) {
      if (!new RegExp('^ ' + KO_CTR).test(s)) return s;
      return new RegExp('(^|[\\s(])' + KO_NUM + '$').test(prevTxt(n)) ? '\u00a0' + s.slice(1) : s;
    }
    if (!/^(zh|ja)/.test(L.lang) || !/^[ \u3040-\u30ff\u3400-\u9fff]/.test(s) || !/\d$/.test(prevTxt(n))) return s;
    return /^ [\u3400-\u9fff]/.test(s) ? '\u00a0' + s.slice(1) : /^[\u3040-\u30ff\u3400-\u9fff]/.test(s) ? '\u2060' + s : s;
  };
  var glueNode = function (n) {
    if (GLUE === null) glue('');
    if (!GLUE.length || skipEl(n.parentNode)) return;
    var g = glueHead(n, glue(n.data));
    if (g !== n.data) n.data = g;
  };

  var doText = function (n) {
    var raw = n.data;
    if (!LATIN.test(raw)) { fullStop(n); glueNode(n); return; }
    var k = norm(raw);
    if (seenT.get(n) === k) return;
    if (skipEl(n.parentNode)) return;
    if (outs.has(k)) { seenT.set(n, k); return; }
    var v = tr(k);
    if (v == null) { seenT.set(n, k); miss(k); glueNode(n); return; }
    var out = glueHead(n, glue(withSpace(raw, v)));
    seenT.set(n, norm(out));
    outs.add(norm(out));
    if (out !== raw) n.data = out;
  };

  var doAttr = function (el, a) {
    var raw = el.getAttribute(a);
    if (!raw || !LATIN.test(raw)) return;
    var k = norm(raw), s = seenA.get(el);
    if (s && s[a] === k) return;
    if (skipEl(el) && el.nodeName !== 'TEXTAREA') return;
    if (!s) seenA.set(el, (s = {}));
    if (outs.has(k)) { s[a] = k; return; }
    var v = tr(k);
    if (v == null) { s[a] = k; miss(k); return; }
    v = v.replace(/^\||\|$/g, '');
    s[a] = norm(v);
    outs.add(s[a]);
    if (v !== raw) el.setAttribute(a, v);
  };

  var walk = function (n) {
    if (n.nodeType === 3) { doText(n); return; }
    if (n.nodeType !== 1 || skipEl(n)) return;
    for (var i = 0; i < ATTRS.length; i++) if (n.hasAttribute(ATTRS[i])) doAttr(n, ATTRS[i]);
    var els = n.querySelectorAll('[placeholder],[title],[aria-label],[alt]');
    for (var j = 0; j < els.length; j++) for (var a = 0; a < ATTRS.length; a++) if (els[j].hasAttribute(ATTRS[a])) doAttr(els[j], ATTRS[a]);
    var w = document.createTreeWalker(n, NodeFilter.SHOW_TEXT), t;
    while ((t = w.nextNode())) doText(t);
  };

  var handle = function (ms) {
    for (var i = 0; i < ms.length; i++) {
      var m = ms[i];
      if (!inScope(m.target)) continue;
      if (m.type === 'characterData') doText(m.target);
      else if (m.type === 'attributes') doAttr(m.target, m.attributeName);
      else for (var j = 0; j < m.addedNodes.length; j++) walk(m.addedNodes[j]);
    }
  };

  /* 화면을 그린 직후 한 번에 바꾸고, 이후 바뀌는 글자를 따라갑니다. root 를 안 주면 body 전체 */
  L.run = function (r) {
    if (!D) return;
    if (r && r !== document.body) root = r;
    else if (!root) root = document.body;
    walk(r || root);
    if (!obs) {
      obs = new MutationObserver(handle);
      obs.observe(document.body, { subtree: true, childList: true, characterData: true, attributes: true, attributeFilter: ATTRS });
    }
  };
  /* 쌓인 변화를 지금 바로 처리 (글자 폭을 재기 직전에 부르면 번역된 폭으로 잽니다) */
  L.flush = function () { if (obs) handle(obs.takeRecords()); };

  L.add = function (lang, d) {
    if (String(lang).toLowerCase() !== L.lang) return;
    D = { text: (d && d.text) || {} };
    PAT = ((d && d.patterns) || []).map(function (p) { return [new RegExp(p[0]), p[1]]; });
    if (d && d.css) {
      var st = document.createElement('style');
      st.setAttribute('data-l10n', L.lang);
      st.textContent = d.css;
      (document.head || document.documentElement).appendChild(st);
    }
    /* 운영 /v2 는 V2App 이 화면을 그린 뒤 run(root) 을 부릅니다. 시안 단독일 때는 이미 그려진 body 를 바로 바꿉니다 */
    if (!window.WWP_LANG && document.body) {
      document.documentElement.lang = L.lang;
      L.run(document.body);
    }
  };

  /* 시안 단독(file:// 포함): 이 파일 바로 뒤에 사전 파일을 읽어 둡니다. 다음 스크립트(시안 본문)보다 먼저 읽혀야 해서 document.write 를 씁니다 */
  if (!window.WWP_LANG && L.lang !== L.base && document.currentScript && document.readyState === 'loading') {
    var src = document.currentScript.src.replace(/[^/]*$/, '') + L.lang + '.js';
    document.write('<script src="' + src.replace(/"/g, '&quot;') + '"><\/script>');
  }
})();
