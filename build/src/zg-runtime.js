/*
 * v46 运行时：服务器 / 离线演示 两种模式的统一接口层。
 * - 服务器模式：页面由 server.js 托管且 /api/status 可用时，所有 /api/* 请求发往服务器。
 * - 离线演示模式：直接打开 HTML 或没有服务器时启用。只按原文逐句定位、分组、标出待核原句，
 *   不调用模型、不联网、不生成任何伪造的依据或检索结果。
 * - 代码实测始终在浏览器 Web Worker 沙箱里运行（无网络、无页面与存储访问、3 秒超时）。
 */
(function (root) {
  'use strict';
  const C = root.ZhigengCore;
  const OFFLINE_REVISION = 'v46-offline-1';
  const META_BASE = (root.document && document.querySelector('meta[name="zhigeng-api-base"]')?.content) || '';
  const API_BASE = String(META_BASE || '').trim().replace(/\/+$/, '');

  // ------------------------------------------------------------------
  // 文本工具
  // ------------------------------------------------------------------
  const CLOSERS = '”’」』）)】》"\'';
  const BOILERPLATE = /^(?:作者：.*|链接：https?:\/\/\S+|来源：.*|著作权归作者所有.*|商业转载请联系作者获得授权.*|发布于\s.*|编辑于\s.*)$/;

  // 返回 [{start,end,text}]，text 为原文中逐字连续的片段（已去掉首尾空白）。
  function sentenceSpans(raw) {
    const s = String(raw || '').replace(/\r\n?/g, '\n');
    const cuts = [];
    let start = 0;
    const cut = end => { if (end > start) cuts.push([start, end]); start = end; };
    for (let i = 0; i < s.length; i++) {
      const ch = s[i];
      if (ch === '\n') { cut(i + 1); continue; }
      if ('。！？!?'.includes(ch)) {
        let j = i + 1;
        while (j < s.length && ('。！？!?'.includes(s[j]) || CLOSERS.includes(s[j]))) j++;
        cut(j); i = j - 1; continue;
      }
      if (ch === '.') {
        const prev = s[i - 1] || '', next = s[i + 1] || '';
        if ((next === '' || /\s/.test(next) || /[\u4e00-\u9fff]/.test(next)) && !/\d/.test(prev)) cut(i + 1);
      }
    }
    cut(s.length);
    const spans = [];
    for (const [a, b] of cuts) {
      let x = a, y = b;
      while (x < y && /\s/.test(s[x])) x++;
      while (y > x && /\s/.test(s[y - 1])) y--;
      if (y > x) spans.push({ start: x, end: y });
    }
    // 过长句在分号处再切；过短碎片与前一句合并（合并后仍是原文连续片段）
    const out = [];
    for (const sp of spans) {
      const t = s.slice(sp.start, sp.end);
      if (t.length > 180 && /[；;]/.test(t)) {
        let a = sp.start;
        for (let k = sp.start; k < sp.end; k++) {
          if ('；;'.includes(s[k]) && k + 1 - a >= 20) { out.push({ start: a, end: k + 1 }); a = k + 1; while (a < sp.end && /\s/.test(s[a])) a++; }
        }
        if (a < sp.end) out.push({ start: a, end: sp.end });
      } else out.push(sp);
    }
    const merged = [];
    for (const sp of out) {
      const t = s.slice(sp.start, sp.end);
      const prev = merged[merged.length - 1];
      if (prev && t.length < 6 && !s.slice(prev.end, sp.start).includes('\n')) prev.end = sp.end;
      else merged.push({ ...sp });
    }
    return merged.map(sp => ({ ...sp, text: s.slice(sp.start, sp.end) })).filter(sp => sp.text && !BOILERPLATE.test(sp.text));
  }
  const splitSentences = raw => sentenceSpans(raw).map(sp => sp.text);

  function grams(value) {
    const t = String(value || '').toLowerCase();
    const set = new Set();
    const compact = t.replace(/\s+/g, '');
    for (let i = 0; i < compact.length - 1; i++) {
      const g = compact.slice(i, i + 2);
      if (/^[\p{L}\p{N}]{2}$/u.test(g)) set.add(g);
    }
    for (const w of t.match(/[a-z][a-z0-9_]{2,}/g) || []) set.add('w:' + w);
    return set;
  }
  function jaccard(a, b) {
    if (!a.size || !b.size) return 0;
    let inter = 0;
    for (const x of a) if (b.has(x)) inter++;
    return inter / (a.size + b.size - inter);
  }
  function overlapScore(focus, sentence) {
    if (!focus.size) return 0;
    const g = grams(sentence);
    let n = 0;
    for (const x of g) if (focus.has(x)) n++;
    return n / Math.sqrt(g.size || 1);
  }
  const MARKERS = /(因此|所以|结论|关键|核心|应该|应当|建议|需要|必须|不要|别再|注意|可以|改用|替代|换成|原因|本质|意味着|导致|取决于|前提|如果|只有|才能|最好|推荐|避免|否则|一定)/;
  const TUTORIAL_RE = /```|`[^`\n]{2,}`|\b[A-Za-z_][\w]*\.[A-Za-z_]\w*\s*\(|=\s*[A-Z][A-Z0-9_.]*\(|\b(?:pip|npm|brew|apt|git|cd|sudo|conda|docker)\s|点击|点按|打开|设置|安装|卸载|运行|执行|输入|选择|勾选|按住|拖动|备份|快捷键|菜单|命令|配置|升级|降级|替换为|改为|改用/;
  const KNOWLEDGE_RE = /\d+(?:\.\d+)?\s*(?:%|％|万|亿|年|月|日|倍|个|次|元|小时|分钟|秒|岁|人|家)|是指|指的是|意味着|导致|因为|由于|所以|本质|原理|定义|研究表明|数据显示|统计/;
  const VERSION_SUFFIX = '\\s*(?:及以上|以上|及更高版本|或更高版本|及更高|及以下|以下|之前|以前|以后|起|\\+)?';
  const KNOWN_PRODUCTS = 'iPhone|iPad|iPadOS|iOS|macOS|Windows|Android|Excel|Word|PowerPoint|Office|Photoshop|Python|pandas|Pillow|NumPy|Node(?:\\.js)?|Chrome|Safari|Firefox|Java|JDK|Ubuntu|CUDA|微信|鸿蒙|HarmonyOS';
  const VERSION_RE = new RegExp('(?:(?:' + KNOWN_PRODUCTS + ')\\s*v?\\d+(?:\\.\\d+){0,3}|[A-Za-z][A-Za-z0-9+#-]{1,20}\\s*v?\\d+\\.\\d+(?:\\.\\d+){0,2})' + VERSION_SUFFIX, 'g');
  const OS_RE = /\b(?:Windows|macOS|Linux|Android|iOS|HarmonyOS)\b|鸿蒙/g;

  function detectConditions(value) {
    const found = [];
    for (const re of [VERSION_RE, OS_RE]) {
      for (const m of String(value || '').matchAll(re)) {
        const v = m[0].trim();
        if (v.length >= 3 && !found.some(x => x.includes(v))) found.push(v);
      }
    }
    return found.slice(0, 4);
  }
  function sentenceScore(sentence, focus, index, total) {
    let score = overlapScore(focus, sentence) * 3;
    if (MARKERS.test(sentence)) score += 1.2;
    if (/\d/.test(sentence)) score += 0.4;
    if (TUTORIAL_RE.test(sentence)) score += 0.6;
    score += (1 - index / Math.max(1, total)) * 0.8;
    const len = sentence.length;
    if (len < 8) score -= 2; else if (len > 220) score -= 0.8;
    return score;
  }
  const shorten = (value, n) => { const t = String(value || '').replace(/\s+/g, ' ').trim(); return t.length > n ? t.slice(0, n - 1) + '…' : t; };
  function ensureQuestion(label) {
    let t = String(label || '').replace(/\s+/g, ' ').trim().slice(0, 100);
    if (!t) return '';
    t = t.replace(/[？?]+(?=.*[？?])/g, '，');
    return /[？?]$/.test(t) ? t : t + '？';
  }

  // 同源检测：去掉转载声明后，出现 30 字以上的连续相同文字即视为同源（转载／洗稿）。
  function normalizedBody(textValue) {
    return String(textValue || '').split('\n').filter(line => !BOILERPLATE.test(line.trim())).join('')
      .replace(/[\s，。、；：！？,.;:!?“”"'‘’「」（）()【】\[\]《》<>…—-]/g, '').toLowerCase();
  }
  function sharedPassage(a, b, size = 24) {
    const x = normalizedBody(a), y = normalizedBody(b);
    if (x.length < size || y.length < size) return '';
    const [short, long] = x.length <= y.length ? [x, y] : [y, x];
    const shingles = new Set();
    for (let i = 0; i + size <= long.length; i++) shingles.add(long.slice(i, i + size));
    let run = 0, best = 0, bestEnd = 0;
    for (let i = 0; i + size <= short.length; i++) {
      if (shingles.has(short.slice(i, i + size))) { run++; if (run > best) { best = run; bestEnd = i; } } else run = 0;
    }
    if (best + size - 1 < 30) return '';
    return short.slice(bestEnd - best + 1, bestEnd + size).slice(0, 40);
  }
  function zhihuQuestionId(url) {
    const m = String(url || '').match(/zhihu\.com\/(?:question|qus)\/(\d+)/);
    return m ? m[1] : '';
  }

  // ------------------------------------------------------------------
  // 离线分析
  // ------------------------------------------------------------------
  function clusterMaterials(materials) {
    const n = materials.length, parent = materials.map((_, i) => i);
    const find = i => (parent[i] === i ? i : (parent[i] = find(parent[i])));
    const union = (a, b) => { parent[find(a)] = find(b); };
    const sig = materials.map(m => ({ q: zhihuQuestionId(m.url), title: String(m.title || '').replace(/\s+/g, '').toLowerCase(), g: grams(m.title + ' ' + String(m.text || '').slice(0, 1500)), tg: grams(m.title) }));
    for (let i = 0; i < n; i++) for (let j = i + 1; j < n; j++) {
      const a = sig[i], b = sig[j];
      if ((a.q && a.q === b.q) || (a.title && a.title === b.title)) { union(i, j); continue; }
      const sim = jaccard(a.g, b.g), tsim = jaccard(a.tg, b.tg);
      if (sim >= 0.14 || (sim >= 0.09 && tsim >= 0.2)) union(i, j);
    }
    const groups = new Map();
    materials.forEach((m, i) => { const r = find(i); if (!groups.has(r)) groups.set(r, []); groups.get(r).push(m); });
    return [...groups.values()];
  }
  function questionFor(goal, group) {
    if (goal) return ensureQuestion(goal);
    const asked = group.map(m => String(m.title || '')).find(t => /[？?]\s*$/.test(t) || /(如何|怎么|怎样|为什么|为何|是否|能不能|要不要|哪些|什么)/.test(t));
    if (asked) return ensureQuestion(shorten(asked, 60));
    const title = shorten(group[0].title || '这组收藏', 36);
    const tutorial = group.some(m => TUTORIAL_RE.test(m.text));
    return title + (tutorial ? '：该怎么做，什么条件下适用？' : '：讲了什么，在什么条件下成立？');
  }
  function joinQuotes(picked) {
    let out = '';
    picked.forEach((p, i) => {
      if (i) out += picked[i - 1].index + 1 === p.index ? (/[A-Za-z0-9]$/.test(out) ? ' ' : '') : ' …… ';
      out += p.text;
    });
    return out;
  }

  function analyzeOffline(input) {
    const materials = C.arr(input?.materials).filter(m => C.text(m?.text).trim());
    if (!materials.length) throw Error('请先提供至少一篇包含正文的材料。');
    const goal = C.text(input.goal).trim(), environment = C.text(input.environment).trim();
    const groups = goal ? [materials] : clusterMaterials(materials);
    const topics = [], checks = [], solutions = [], notices = [];
    let checkSeq = 0;
    groups.forEach((group, ti) => {
      const topicId = 'off-t-' + ti;
      const question = questionFor(goal, group);
      const focus = grams(goal || question + ' ' + group.map(m => m.title).join(' '));
      const sections = [], items = [], paragraphIds = [], answerPool = [], claimPool = [];
      group.forEach((m, mi) => {
        const spans = sentenceSpans(m.text).map((sp, index, all) => ({ ...sp, index, score: sentenceScore(sp.text, focus, index, all.length) }));
        const usable = spans.filter(sp => sp.text.length >= 8);
        if (!usable.length) return;
        const k = group.length === 1 ? 3 : 2;
        const picked = usable.slice().sort((a, b) => b.score - a.score).slice(0, k).sort((a, b) => a.index - b.index);
        picked.forEach(p => items.push({ materialId: m.id, quote: p.text }));
        const pid = `off-p-${ti}-${mi}`;
        paragraphIds.push(pid);
        sections.push({
          heading: shorten(m.title || '材料 ' + (mi + 1), 40) + ' · 原文要点',
          paragraphs: [{ id: pid, text: joinQuotes(picked), citations: picked.map(p => ({ materialId: m.id, quote: p.text })), grounding: { status: 'supported', reason: '这一段由所引原句直接组成（离线逐句定位），没有经过模型改写。' } }]
        });
        picked.forEach(p => answerPool.push({ ...p, materialId: m.id }));
        for (const sp of spans) {
          if (sp.text.length < 10 || sp.text.length > 260) continue;
          const type = TUTORIAL_RE.test(sp.text) ? 'tutorial' : KNOWLEDGE_RE.test(sp.text) ? 'knowledge' : '';
          if (type) claimPool.push({ ...sp, materialId: m.id, type, rank: sp.score + (type === 'tutorial' ? 0.5 : 0) });
        }
      });
      if (!sections.length) return;
      // 同源检测
      const originGroups = [];
      const cited = group.filter(m => items.some(it => it.materialId === m.id));
      const sharedPairs = [];
      for (let i = 0; i < cited.length; i++) for (let j = i + 1; j < cited.length; j++) {
        const passage = sharedPassage(cited[i].text, cited[j].text);
        if (passage) sharedPairs.push([cited[i].id, cited[j].id, passage]);
      }
      const sameLink = (x, y) => { const k = m => { const u = C.url(m.url); if (!u) return ''; const ans = u.match(/zhihu\.com\/(?:question\/\d+\/)?answer\/(\d+)/); return ans ? 'zhihu-answer:' + ans[1] : u.replace(/[#?].*$/, ''); }; return k(x) && k(x) === k(y); };
      for (let i = 0; i < cited.length; i++) for (let j = i + 1; j < cited.length; j++) {
        if (sameLink(cited[i], cited[j]) && !sharedPairs.some(p => p[0] === cited[i].id && p[1] === cited[j].id)) sharedPairs.unshift([cited[i].id, cited[j].id, '', 'link']);
      }
      const used = new Set();
      for (const [a, b, passage, why] of sharedPairs) {
        if (used.has(a) || used.has(b)) continue;
        used.add(a); used.add(b);
        originGroups.push({ materialIds: [a, b], relation: 'shared', reason: why === 'link' ? '两份材料来自同一链接（同一篇内容的不同段落），合计只算一份来源。' : '两篇有 30 字以上的连续相同文字（如「' + passage.slice(0, 16) + '…」），可能是转载或洗稿，合计只算一份来源。' });
        notices.push('「' + shorten(question, 24) + '」里有两份材料' + (why === 'link' ? '来自同一链接' : '存在大段相同文字') + '，已标为同一来源。');
      }
      // 待核原句：每张卡最多 2 条教程类 + 2 条事实类
      const chosen = [...claimPool.filter(c => c.type === 'tutorial').sort((a, b) => b.rank - a.rank).slice(0, 2), ...claimPool.filter(c => c.type === 'knowledge').sort((a, b) => b.rank - a.rank).slice(0, 2)];
      for (const c of chosen) {
        if (checks.length >= 12) break;
        const material = group.find(m => m.id === c.materialId);
        const conditions = detectConditions(c.text);
        const fromMaterial = conditions.length ? conditions : [];
        checks.push({
          id: 'off-c-' + (++checkSeq), type: c.type, kind: c.type === 'tutorial' ? 'procedure' : 'fact', materialId: c.materialId, quote: c.text, claim: c.text,
          status: 'unchecked',
          applicability: c.type === 'tutorial' ? (environment ? 'unverified' : 'needs_context') : 'not_relevant',
          condition: fromMaterial.length ? '原文写明的条件：' + fromMaterial.join('、') : '',
          requiredConditions: c.type === 'tutorial' ? ['version'] : [],
          missingConditions: c.type === 'tutorial' && !environment ? ['version'] : [],
          reason: c.type === 'tutorial'
            ? '离线演示模式没有联网核查：已定位这一步的原句' + (fromMaterial.length ? '，并标出原文写明的版本或环境' : '') + '。连接知更服务器后，会检索官方资料核对它在你的环境里是否仍然适用。'
            : '离线演示模式没有联网核查：已定位这条事实性说法的原句。连接知更服务器后，会检索权威资料核对。',
          evidence: [], alternativeEvidence: [], query: shorten((material?.title ? material.title + ' ' : '') + c.text, 40), execution: { status: 'not_run' }
        });
      }
      const expectedFormat = group.some(m => TUTORIAL_RE.test(m.text)) ? 'procedure' : 'explanation';
      topics.push({ id: topicId, title: question, question, expectedFormat, materialIds: group.map(m => m.id), items, sections, originGroups });
      // 直接回答：每篇材料取最相关的一句，原句照录
      const best = [];
      for (const m of group) { const top = answerPool.filter(p => p.materialId === m.id).sort((a, b) => b.score - a.score)[0]; if (top) best.push(top); }
      best.sort((a, b) => b.score - a.score);
      const answerParts = best.slice(0, 2);
      const solutionId = 'off-sol-' + ti;
      solutions.push({
        id: solutionId, topicId, mode: 'source_grounded_reviewed', basis: 'source_grounded',
        sourceReview: { scope: 'source_semantics', verdict: 'supported', solutionId },
        title: question, answer: answerParts.map(p => p.text).join(answerParts.length > 1 ? '\n' : ''), status: 'unverified', grounding: { status: 'supported' },
        sourceParagraphIds: paragraphIds, citations: answerParts.map(p => ({ materialId: p.materialId, quote: p.text })),
        evidence: [], checkIds: [], conditions: environment ? [environment] : [], missingInformation: [], steps: []
      });
    });
    if (!topics.length) throw Error('没有找到可以定位的句子，请补充更完整的正文。');
    const needsEnv = !environment && checks.some(c => c.type === 'tutorial');
    notices.unshift('离线演示模式：没有连接知更服务器，本轮只按原文逐句定位、分组和标出待核原句，没有调用模型，也没有联网核查。');
    notices.push('部署 server.js 并配置模型与知乎开放平台密钥后，可生成综合解释，并用知乎搜索与全网搜索核对关键论断。');
    return {
      schemaVersion: 2, pipelineRevision: OFFLINE_REVISION, mode: 'offline',
      topics, checks, solutions, sourceDocuments: [],
      question: needsEnv ? '这组收藏里有操作步骤；判断它在你那里是否适用，需要知道你实际使用的软件版本或设备。' : '',
      candidates: [], notices,
      coverage: {
        materials: materials.map(m => ({ id: m.id, title: m.title, status: '已按所提交正文逐句定位（离线）' })),
        totalChecks: checks.length, checkedChecks: 0, pendingChecks: checks.length, resolvedChecks: 0, unverifiedChecks: 0, exhaustive: false
      },
      generatedAt: C.now()
    };
  }

  function followupOffline(input) {
    const materials = C.arr(input?.materials).filter(m => C.text(m?.text).trim());
    const question = C.text(input?.question).trim();
    if (!materials.length) return { status: 'insufficient', contextScope: 'originals', paragraphs: [], clarification: '这个主题缺少可回查的原文。' };
    const focus = grams(question);
    const scored = [];
    for (const m of materials) sentenceSpans(m.text).forEach((sp, i, all) => {
      if (sp.text.length < 6) return;
      const hit = overlapScore(focus, sp.text);
      if (hit > 0) scored.push({ m, text: sp.text, score: hit * 3 + sentenceScore(sp.text, focus, i, all.length) * 0.2 });
    });
    scored.sort((a, b) => b.score - a.score);
    const picked = [];
    for (const s of scored) { if (picked.length >= 2) break; if (!picked.some(p => p.text === s.text)) picked.push(s); }
    if (!picked.length || picked[0].score < 0.8) {
      return { status: 'insufficient', contextScope: 'originals', paragraphs: [], clarification: '没有在这个主题的原文里找到和问题直接相关的句子。可以换个关键词，或连接知更服务器后让模型结合原文回答。', notice: '离线演示模式：只在本机原文中检索，不调用模型。' };
    }
    return {
      status: 'answered', contextScope: 'originals',
      paragraphs: picked.map(p => ({ text: p.text, citations: [{ kind: 'original', materialId: p.m.id, title: p.m.title, url: p.m.url || '', quote: p.text }] })),
      clarification: '', notice: '离线演示模式：以上是从这个主题的原文中检索到的最相关原句，没有经过模型综合。'
    };
  }

  // ------------------------------------------------------------------
  // 代码沙箱（Web Worker）
  // ------------------------------------------------------------------
  const BLOCKED = ['fetch', 'XMLHttpRequest', 'WebSocket', 'EventSource', 'importScripts', 'indexedDB', 'caches', 'BroadcastChannel', 'WebTransport', 'Worker', 'SharedWorker', 'navigator', 'location', 'Request', 'Response'];
  function runSandboxed(input, signal) {
    const code = C.text(input?.code);
    const expected = input?.expectedOutput;
    const environment = '浏览器隔离沙箱（Web Worker：无网络、无页面与存储访问，3 秒超时）';
    const finish = (status, output, reason) => ({ status, output, environment, engine: 'Worker', finishedAt: C.now(), reason });
    if (typeof Worker === 'undefined' || typeof Blob === 'undefined') return Promise.resolve(finish('unsupported', '', '此浏览器不支持隔离沙箱，未运行任何代码。'));
    const prelude = `'use strict';(function(){const names=${JSON.stringify(BLOCKED)};for(let o=self;o;o=Object.getPrototypeOf(o)){for(const n of names){try{if(Object.prototype.hasOwnProperty.call(o,n))delete o[n];}catch(e){}}}for(const n of names){try{Object.defineProperty(self,n,{value:undefined,writable:false,configurable:false});}catch(e){}}})();
const __logs=[];const __fmt=v=>{if(typeof v==='string')return v;try{return JSON.stringify(v);}catch(e){return String(v);}};
const __console={log:(...a)=>{__logs.push(a.map(__fmt).join(' '));if(__logs.length>500)throw new Error('输出超过 500 行，已停止。');}};
self.onerror=function(m){postMessage({ok:false,output:__logs.join('\\n'),error:String(m)});return true;};
try{(function(console,self,globalThis,postMessage,close){"use strict";\n`;
    const epilogue = `\n})(__console,undefined,undefined,undefined,undefined);postMessage({ok:true,output:__logs.join('\\n')});}catch(e){postMessage({ok:false,output:__logs.join('\\n'),error:(e&&e.message)||String(e)});}`;
    return new Promise(resolve => {
      let worker, url;
      const cleanup = () => { try { worker?.terminate(); } catch {} if (url) URL.revokeObjectURL(url); };
      try {
        url = URL.createObjectURL(new Blob([prelude + code + epilogue], { type: 'text/javascript' }));
        worker = new Worker(url);
      } catch (e) { cleanup(); resolve(finish('unsupported', '', '浏览器拒绝创建隔离沙箱，未运行任何代码：' + (e.message || e))); return; }
      const timer = setTimeout(() => { cleanup(); resolve(finish('timeout', '', '超过 3 秒仍未结束，已强制停止（可能有死循环）。')); }, 3000);
      signal?.addEventListener?.('abort', () => { clearTimeout(timer); cleanup(); resolve(finish('cancelled', '', '已取消运行。')); }, { once: true });
      worker.onmessage = e => {
        clearTimeout(timer); cleanup();
        const data = e.data || {};
        if (!data.ok) return resolve(finish('error', [data.output, data.error].filter(Boolean).join('\n'), '运行出现语法或运行时异常。'));
        const output = String(data.output || '');
        if (expected === undefined) return resolve(finish('completed', output, '已记录输出（未设预期标准）。'));
        const pass = output.replace(/\r\n/g, '\n').trim() === String(expected).replace(/\r\n/g, '\n').trim();
        resolve(finish(pass ? 'passed' : 'failed', output, pass ? '实际输出与预期一致。' : '实际输出与预期不一致。'));
      };
      worker.onerror = e => { e.preventDefault?.(); clearTimeout(timer); cleanup(); resolve(finish('error', String(e.message || '代码无法运行'), '运行出现语法或运行时异常。')); };
    });
  }

  // ------------------------------------------------------------------
  // 本机存储：离线分析进度、本机模拟云空间与分享
  // ------------------------------------------------------------------
  const store = {
    get(key) { try { return JSON.parse(localStorage.getItem(key) || 'null'); } catch { return null; } },
    set(key, value) { try { localStorage.setItem(key, JSON.stringify(value)); return true; } catch { return false; } },
    remove(key) { try { localStorage.removeItem(key); } catch {} }
  };
  const randomHex = bytes => { const a = new Uint8Array(bytes); if (root.crypto?.getRandomValues) root.crypto.getRandomValues(a); else a.forEach((_, i) => { a[i] = Math.floor(Math.random() * 256); }); return [...a].map(b => b.toString(16).padStart(2, '0')).join(''); };
  const ANALYSIS_KEY = 'zhigeng-offline-analysis-v1:';
  function offlineError(message, code = 'OFFLINE') { const e = Error(message); e.code = code; return e; }

  // ------------------------------------------------------------------
  // 传输层
  // ------------------------------------------------------------------
  let mode = 'offline', serverStatus = null, probePromise = null;
  const apiUrl = path => (API_BASE || '') + path;
  function probe() {
    if (probePromise) return probePromise;
    probePromise = (async () => {
      const canReach = API_BASE ? /^https?:/i.test(API_BASE) : /^https?:$/.test(location.protocol);
      if (!canReach) return mode;
      try {
        const controller = new AbortController();
        const timer = setTimeout(() => controller.abort(), 4000);
        const r = await fetch(apiUrl('/api/status'), { cache: 'no-store', headers: { Accept: 'application/json' }, signal: controller.signal, credentials: API_BASE ? 'include' : 'same-origin' });
        clearTimeout(timer);
        if (r.ok && (r.headers.get('content-type') || '').includes('json')) {
          const json = await r.json();
          if (json && json.server === 'zhigeng') { serverStatus = json; mode = 'server'; }
        }
      } catch { /* 没有服务器 */ }
      return mode;
    })();
    return probePromise;
  }
  function offlineStatus() {
    return {
      server: 'local', transport: 'offline', pipelineRevision: OFFLINE_REVISION, modelConfigured: false, zhihuConfigured: false,
      modelProvider: '离线逐句定位', model: 'offline-extractive', officialLookup: false, articleImport: false, configuredOnly: false, healthVerified: false,
      budget: { ready: true, enabled: false, quota: null },
      capabilities: { knowledgeCheck: false, tutorialCheck: false, followup: true, execution: ['javascript-sandbox'], zhihuSearch: false, zhihuHot: false, zhihuQuestionAnswers: false, zhihuCollectionSync: false, zhihuOAuth: false, liukanshanEmbedded: false, storage: 'current-browser', cloudSync: 'local-only', readOnlyShare: 'local-only', analysisResume: true, knowledgeNodes: true }
    };
  }
  function status() {
    if (mode !== 'server') return offlineStatus();
    const s = { ...serverStatus, transport: 'server' };
    if (!s.modelConfigured) s.pipelineRevision = OFFLINE_REVISION;
    return s;
  }
  async function serverCall(path, input, signal, options = {}) {
    const method = options.method || (input ? 'POST' : 'GET');
    const headers = { Accept: 'application/json', ...(options.headers || {}) };
    if (options.token) headers['X-Zhigeng-Token'] = options.token;
    let body;
    if (input && !['GET', 'DELETE'].includes(method)) { headers['Content-Type'] = 'application/json'; body = JSON.stringify(input); }
    let res;
    try { res = await fetch(apiUrl(path), { method, headers, body, signal, credentials: API_BASE ? 'include' : 'same-origin' }); }
    catch (e) { if (signal?.aborted) throw Error('本次操作已取消。'); throw offlineError('无法连接知更服务器：' + (e.message || '网络错误') + '。输入与草稿仍保留，可稍后重试。', 'NETWORK'); }
    const raw = await res.text();
    let data = null;
    try { data = raw ? JSON.parse(raw) : null; } catch { /* 非 JSON */ }
    if (!res.ok) {
      const gateway = !data && [502, 503, 504].includes(res.status);
      const err = Error(data?.error?.message || data?.message || (gateway ? '云端服务暂时没有响应（HTTP ' + res.status + '）。输入与草稿仍保留，可稍后重试。' : '服务器返回 HTTP ' + res.status));
      err.code = data?.error?.code || data?.code || (gateway ? 'GATEWAY' : ''); err.status = res.status;
      if (data?.partialResult) err.partialResult = data.partialResult;
      throw err;
    }
    return data;
  }
  function sleep(ms, signal) {
    return new Promise((resolve, reject) => {
      if (signal?.aborted) return reject(Error('本次操作已取消。'));
      const onAbort = () => { clearTimeout(timer); reject(Error('本次操作已取消。')); };
      const timer = setTimeout(() => { signal?.removeEventListener?.('abort', onAbort); resolve(); }, ms);
      signal?.addEventListener?.('abort', onAbort, { once: true });
    });
  }
  // 逐步分析：整理 → 检索 → 核查，每一步都是一次独立、无状态的请求。
  // 云函数实例之间不共享内存、单次请求有时长上限，逐步调用比一次长请求或后台任务可靠。
  // 核查步骤失败时，仍用已整理好的问题卡生成结果，并如实标出「核查未完成」。
  async function serverAnalyzeSteps(input, signal) {
    const base = { ...(input || {}) };
    const organized = await serverCall('/api/analyze/organize', base, signal);
    const selected = (organized.allClaims || []).filter(c => (organized.selectedIds || []).includes(c.id));
    let retrieval = { sources: [], perClaim: {}, stopped: '', notices: [] };
    if (selected.length || !serverStatus?.zhihuConfigured) {
      try { retrieval = await serverCall('/api/analyze/retrieve', { claims: selected, environment: base.environment || '' }, signal); }
      catch (e) {
        if (signal?.aborted) throw e;
        retrieval = { sources: [], perClaim: {}, stopped: e.message || '检索失败', notices: ['检索依据没有完成：' + (e.message || '网络错误') + '。关键论断保留为「本轮未核查」。'] };
      }
    }
    const review = {
      ...base, stage1: organized.stage1, allClaims: organized.allClaims, selectedIds: organized.selectedIds,
      retrieval: { sources: retrieval.sources || [], perClaim: retrieval.perClaim || {}, stopped: retrieval.stopped || '' },
      notices: [...(organized.notices || []), ...(retrieval.notices || [])], truncatedIds: organized.truncatedIds || []
    };
    try { return await serverCall('/api/analyze/review', review, signal); }
    catch (e) {
      if (signal?.aborted || ['RATE_LIMITED', 'DAILY_BUDGET_EXHAUSTED', 'BAD_STAGE'].includes(e.code)) throw e;
      // 核查步骤超时或出错：不再调用模型，只汇总问题卡与原文引用
      return serverCall('/api/analyze/review', { ...review, skipModel: true, skipReason: e.message || '核查步骤没有响应' }, signal);
    }
  }
  // 长分析走异步：服务器先回 202 和 requestId，这里轮询进度，直到拿到结果或明确的失败原因。
  // 这样即使云端网关对单个请求有超时限制，分析也不会被中途切断。
  async function serverAnalyze(path, input, signal, options = {}) {
    const first = await serverCall(path, input, signal, { ...options, headers: { Prefer: 'respond-async' } });
    if (!first || first.accepted !== true || !first.requestId) return first; // 已完成的结果，或不支持异步的旧服务器
    const id = first.requestId, started = Date.now();
    const cancel = () => {
      try {
        fetch(apiUrl('/api/analysis-cancel'), { method: 'POST', headers: { 'Content-Type': 'application/json', Accept: 'application/json' }, body: JSON.stringify({ requestId: id }), keepalive: true, credentials: API_BASE ? 'include' : 'same-origin' }).catch(() => {});
      } catch { /* 取消请求失败不影响前端停止等待 */ }
    };
    signal?.addEventListener?.('abort', cancel, { once: true });
    let delay = 1200, misses = 0;
    try {
      for (;;) {
        await sleep(delay, signal);
        delay = Math.min(4000, delay + 400);
        let state;
        try { state = await serverCall('/api/analysis-state?requestId=' + encodeURIComponent(id), null, signal); misses = 0; }
        catch (e) {
          if (signal?.aborted) throw e;
          if (['NETWORK', 'GATEWAY', 'RATE_LIMITED'].includes(e.code) && ++misses < 8) continue; // 短暂断网或网关抖动：继续等
          throw e;
        }
        if (state?.status === 'completed' && state.result) return state.result;
        if (state?.status === 'failed') {
          const err = Error(state.error?.message || '分析没有完成。');
          err.code = state.error?.code || 'ANALYSIS_FAILED';
          if (state.partialResult) err.partialResult = state.partialResult;
          throw err;
        }
        if (Date.now() - started > 20 * 60 * 1000) {
          const err = Error('分析超过 20 分钟仍未完成，已停止等待。输入与草稿仍保留，可稍后重试。');
          err.code = 'ANALYSIS_TIMEOUT';
          throw err;
        }
      }
    } finally { signal?.removeEventListener?.('abort', cancel); }
  }
  async function offlineCall(path, input, signal, options = {}) {
    await new Promise(r => setTimeout(r, 120));
    if (signal?.aborted) throw Error('本次操作已取消。');
    const route = path.split('?')[0];
    if (route === '/api/analyze') {
      const result = analyzeOffline(input);
      if (input?.requestId) store.set(ANALYSIS_KEY + input.requestId, { status: 'completed', result, expiresAt: Date.now() + 864e5 });
      return result;
    }
    if (route === '/api/analysis-state') {
      const id = new URLSearchParams(path.split('?')[1] || '').get('requestId') || '';
      const saved = store.get(ANALYSIS_KEY + id);
      if (!saved || saved.expiresAt < Date.now()) { if (saved) store.remove(ANALYSIS_KEY + id); throw offlineError('没有找到这次分析的本机记录。', 'ANALYSIS_STATE_NOT_FOUND'); }
      if (saved.result?.pipelineRevision !== OFFLINE_REVISION) throw offlineError('分析规则已更新。', 'ANALYSIS_VERSION_CHANGED');
      return { status: 'completed', result: saved.result, resumable: false, expiresAt: new Date(saved.expiresAt).toISOString() };
    }
    if (route === '/api/followup') return followupOffline(input);
    if (route === '/api/import') throw offlineError(mode === 'server' ? '服务器暂时无法读取网页。请把正文粘贴到下方文本框。' : '离线演示模式不能读取网页链接（需要知更服务器）。请把正文粘贴到下方文本框后再分析。');
    if (route === '/api/sources' || route.startsWith('/api/zhihu/')) throw offlineError('离线演示模式不能调用知乎开放平台检索。部署 server.js 并配置 ZHIHU_ACCESS_SECRET 后可用；现在也可以把官方资料的正文作为一篇材料手动粘贴进来。', 'ZHIHU_NOT_CONFIGURED');
    if (route === '/api/sync') {
      const key = 'zhigeng-local-cloud-v2:';
      const method = options.method || (input ? 'POST' : 'GET');
      if (method === 'POST') {
        const accessCode = randomHex(32);
        const space = { revision: 0, snapshot: { schemaVersion: 2, revision: 0, notes: [], trash: [], folders: [] }, updatedAt: C.now(), expiresAt: new Date(Date.now() + 30 * 864e5).toISOString(), storage: 'local-only' };
        store.set(key + accessCode, space);
        return { accessCode, ...space };
      }
      const space = options.token ? store.get(key + options.token) : null;
      if (!space) throw offlineError('恢复码在此浏览器无效。' + (mode === 'server' ? '当前线上部署的云空间只保存在本机浏览器' : '离线演示模式的云空间只保存在本机') + '，不能跨设备。', 'SYNC_NOT_FOUND');
      if (method === 'PUT') {
        if (Number(input?.expectedRevision) !== space.revision) throw offlineError('云端已有更新。', 'SYNC_CONFLICT');
        const next = { ...space, revision: space.revision + 1, snapshot: input.snapshot, updatedAt: C.now(), expiresAt: new Date(Date.now() + 30 * 864e5).toISOString() };
        store.set(key + options.token, next);
        return next;
      }
      if (method === 'DELETE') { store.remove(key + options.token); return { deleted: true }; }
      return space;
    }
    if (route === '/api/share') {
      const key = 'zhigeng-local-share-v2';
      const map = store.get(key) || {};
      const method = options.method || (input ? 'POST' : 'GET');
      if (method === 'POST') {
        const token = randomHex(16);
        map[token] = { token, article: input.article, expiresAt: new Date(Date.now() + 7 * 864e5).toISOString(), readOnly: true, localOnly: true };
        store.set(key, map);
        return map[token];
      }
      if (method === 'DELETE') { delete map[options.token]; store.set(key, map); return { deleted: true }; }
      const rec = map[options.token];
      if (!rec || new Date(rec.expiresAt).getTime() < Date.now()) throw offlineError('没有找到这份分享。' + (mode === 'server' ? '当前线上部署的分享链接' : '离线演示模式的分享链接') + '只能在创建它的浏览器里打开。', 'SHARE_NOT_FOUND');
      return rec;
    }
    throw offlineError('离线演示模式暂不支持这个接口：' + route);
  }
  async function call(path, input, signal, options = {}) {
    await probe();
    const route = path.split('?')[0];
    if (route === '/api/execute') return runSandboxed(input, signal);
    if (route === '/api/status') return status();
    if (mode === 'server') {
      if ((route === '/api/analyze' || route === '/api/followup' || route === '/api/analysis-state') && !serverStatus?.modelConfigured) return offlineCall(path, input, signal, options);
      if (route === '/api/analyze' && serverStatus?.analysisSteps) return serverAnalyzeSteps(input, signal);
      if (route === '/api/analyze' && serverStatus?.asyncAnalysis) return serverAnalyze(path, input, signal, options);
      // 云函数部署不提供跨实例存储：云空间与分享只保存在当前浏览器
      if ((route === '/api/sync' || route === '/api/share') && serverStatus?.capabilities?.cloudSync === 'local-only') return offlineCall(path, input, signal, options);
      return serverCall(path, input, signal, options);
    }
    return offlineCall(path, input, signal, options);
  }

  function info() {
    const s = status();
    const online = mode === 'server';
    return {
      mode, online, status: s,
      modelReady: online && Boolean(s.modelConfigured),
      zhihuReady: online && Boolean(s.zhihuConfigured),
      label: !online ? '离线演示模式' : s.modelConfigured && s.zhihuConfigured ? '已连接 · 模型与知乎开放平台' : s.modelConfigured ? '已连接 · 模型（未配知乎开放平台）' : s.zhihuConfigured ? '已连接 · 知乎开放平台（未配模型）' : '已连接 · 未配置密钥'
    };
  }
  function followupNotice() {
    const i = info();
    return i.modelReady ? `发送时会把这个主题引用的原文和最近对话交给 ${i.status.modelProvider || '服务器接入的模型'}（在服务器调用，密钥不在浏览器）。对话仅保存在此浏览器。` : '离线演示模式：只在这个主题的收藏原文里检索最相关的原句，不调用模型。对话仅保存在此浏览器。';
  }

  // 重新读取服务器状态（例如服务状态弹窗里显示本站今日调用次数）；失败时保留原状态。
  async function refreshStatus() {
    await probe();
    if (mode !== 'server') return status();
    try {
      const r = await fetch(apiUrl('/api/status'), { cache: 'no-store', headers: { Accept: 'application/json' }, credentials: API_BASE ? 'include' : 'same-origin' });
      if (r.ok) { const json = await r.json(); if (json && json.server === 'zhigeng') serverStatus = json; }
    } catch { /* 网络抖动时沿用上次状态 */ }
    return status();
  }

  root.ZhigengTransport = { call, probe, status, refreshStatus, info, followupNotice, OFFLINE_REVISION };
  root.ZhigengOffline = { analyze: analyzeOffline, followup: followupOffline, splitSentences, sentenceSpans, clusterMaterials, sharedPassage, detectConditions, grams, jaccard, runSandboxed };
})(typeof globalThis !== 'undefined' ? globalThis : this);
