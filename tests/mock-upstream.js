/*
 * 测试用的上游替身：模拟知乎开放平台（搜索 / 全网搜索 / 热榜 / 问题回答 / 额度）与 OpenAI 兼容的模型接口。
 * 只用于本地联调与自动化测试；返回内容固定，便于断言。启动：node tests/mock-upstream.js [端口]
 */
'use strict';
const http = require('node:http');
const port = Number(process.argv[2] || 9911);
const log = [];
const chatLog = [];

const PANDAS_DOC = 'Removal of prior version deprecations/changes. Removed deprecated Series.append(), DataFrame.append(), use concat() instead (GH 35407).';
const searchItems = query => {
  if (/quota-test/.test(query)) return null;
  if (/pandas|append|concat/i.test(query)) return [
    { Title: 'What’s new in 2.0.0 (April 3, 2023)', Url: 'https://pandas.pydata.org/docs/whatsnew/v2.0.0.html', AuthorName: 'pandas', ContentText: PANDAS_DOC.replace('DataFrame.append()', '<em>DataFrame.append()</em>'), ContentType: 'web', VoteUpCount: 0, EditTime: 1680480000 },
    { Title: 'pandas 2.0 之后 append 不能用了怎么办？', Url: 'https://www.zhihu.com/question/600000001/answer/600000002', AuthorName: '数据分析小站', ContentText: '升级到 pandas 2.0 后 df.append 会报 AttributeError，改成 pd.concat([df, row_df], ignore_index=True) 就行，循环里先攒到列表再合并更快。', ContentType: 'answer', ContentID: '600000002', VoteUpCount: 321, CommentCount: 12, EditTime: 1700000000 },
    { Title: 'pandas.concat — pandas documentation', Url: 'https://pandas.pydata.org/docs/reference/api/pandas.concat.html', AuthorName: '', ContentText: 'Concatenate pandas objects along a particular axis.', ContentType: 'web' }
  ];
  return [
    { Title: '「' + query + '」的一条知乎回答', Url: 'https://www.zhihu.com/question/600000010/answer/600000011', AuthorName: '答主甲', ContentText: '关于' + query + '，我的经验是先确认版本，再按官方文档操作。', ContentType: 'answer', VoteUpCount: 10 },
    { Title: '「' + query + '」的另一条回答', Url: 'https://www.zhihu.com/question/600000010/answer/600000012', AuthorName: '答主乙', ContentText: '不同版本的做法不一样，' + query + '要看具体环境。', ContentType: 'answer', VoteUpCount: 5 }
  ];
};

function sentences(text) { return text.split(/(?<=[。！？!?])/).map(s => s.trim()).filter(s => s.length >= 8); }

function stage1(user) {
  const mats = [...user.matchAll(/\[材料 (M\d+)\]\n标题：(.*)\n[\s\S]*?正文：\n<<<\n([\s\S]*?)\n>>>/g)].map(m => ({ alias: m[1], title: m[2], text: m[3] }));
  const goal = /用户这次想了解：(.*)/.exec(user)?.[1] || '';
  const items = mats.map(m => ({ materialId: m.alias, quote: sentences(m.text)[0] || m.text.slice(0, 40) }));
  const claims = [];
  mats.forEach(m => sentences(m.text).forEach(s => {
    if (/append|concat|Shift/.test(s) && claims.length < 3) claims.push({ id: 'c' + (claims.length + 1), topicId: 't1', materialId: m.alias, quote: s, claim: s, type: 'tutorial', kind: 'procedure', requiredConditions: ['version'], searchQuery: 'pandas DataFrame.append removed concat', officialHosts: ['pandas.pydata.org'] });
  }));
  claims.push({ id: 'c9', topicId: 't1', materialId: mats[0].alias, quote: '这句话在原文里不存在，用来测试引文校验', claim: '编造的原句', type: 'knowledge', kind: 'fact', searchQuery: 'x', officialHosts: [] });
  if (user.includes('无论断测试')) claims.length = 0; // 模拟模型漏掉 claims
  return {
    topics: [{
      id: 't1', question: (goal && !goal.startsWith('（') ? goal.replace(/[？?]$/, '') : mats[0].title) + '？', expectedFormat: 'procedure', materialIds: mats.map(m => m.alias), items,
      originGroups: [{ materialIds: mats.map(m => m.alias), relation: 'unconfirmed', reason: '' }],
      sections: [{ heading: '版本变化与改写', paragraphs: mats.map(m => ({ text: sentences(m.text)[0] || m.text.slice(0, 60), citations: [{ materialId: m.alias, quote: (sentences(m.text)[0] || m.text.slice(0, 40)).replace(/，/g, ',') }] })) }]
    }],
    claims, question: ''
  };
}

// 单独的论断提取（整理结果漏掉 claims 时服务端会再调用一次）
function claimsOnly(user) {
  const mats = [...user.matchAll(/\[材料 (M\d+)\]\n标题：(.*)\n[\s\S]*?正文：\n<<<\n([\s\S]*?)\n>>>/g)].map(m => ({ alias: m[1], text: m[3] }));
  const claims = [];
  mats.forEach(m => sentences(m.text).slice(0, 2).forEach(s => claims.push({ id: 'k' + (claims.length + 1), materialId: m.alias, quote: s, claim: s, type: 'knowledge', kind: 'fact', requiredConditions: [], searchQuery: s.slice(0, 30), officialHosts: [] })));
  return { claims };
}

function stage3(user) {
  const claimsJson = user.split('需要核查的论断与检索到的资料片段：\n')[1] || '[]';
  const claims = JSON.parse(claimsJson);
  const topics = JSON.parse(/问题卡与收藏原句：\n([\s\S]*?)\n\n需要核查/.exec(user)[1]);
  const checks = claims.map((c, i) => {
    const doc = c.sources.find(s => /Removed deprecated/.test(s.quote));
    if (doc && i === 0) return { id: c.id, status: 'supported', applicability: 'applicable', condition: 'pandas 2.0 及以上', evaluatedEnvironment: 'pandas 2.2', missingConditions: [], reason: '官方发行说明写明已移除 DataFrame.append，应改用 concat。', evidence: [{ sourceId: doc.id, quote: 'Removed deprecated Series.append(), DataFrame.append(), use concat() instead' }], alternative: '', alternativeEvidence: [] };
    if (doc) return { id: c.id, status: 'adjust', applicability: 'not_applicable', condition: 'pandas 2.0 及以上', reason: '模型给出了资料里不存在的引文，应被降级。', evidence: [{ sourceId: doc.id, quote: '这段引文并不在资料片段里' }], alternative: '改用 concat', alternativeEvidence: [] };
    return { id: c.id, status: 'unverified', applicability: 'unverified', reason: '资料不足。', evidence: [] };
  });
  const firstDoc = claims.flatMap(c => c.sources).find(s => /Removed deprecated/.test(s.quote));
  const q = topics[0].quotes[0];
  return {
    checks,
    solutions: [{
      id: 'sol1', topicId: topics[0].id, title: '改用 pd.concat 合并数据行', answer: 'pandas 2.0 起 DataFrame.append 已移除，把 df.append(row) 改写为 pd.concat([df, row_df], ignore_index=True)。', status: 'supported',
      citations: [{ materialId: q.materialId, quote: q.quote }], evidence: firstDoc ? [{ sourceId: firstDoc.id, quote: 'use concat() instead' }] : [], checkIds: [checks[0]?.id].filter(Boolean),
      conditions: ['pandas 2.0 及以上'], missingInformation: [],
      steps: [{ title: '替换 append', instruction: '把 df.append(row) 改为 pd.concat([df, row_df], ignore_index=True)。', expectedResult: '不再出现 AttributeError。', condition: 'pandas 2.0 及以上', status: 'supported', citations: [], evidence: firstDoc ? [{ sourceId: firstDoc.id, quote: 'use concat() instead' }] : [], checkIds: [] }]
    }]
  };
}

function followup(user) {
  const m = /\[材料 (M\d+)\] .*\n<<<\n([\s\S]*?)\n>>>/.exec(user);
  const s = sentences(m[2]);
  return { status: 'answered', paragraphs: [{ text: '原文建议：' + (s[s.length - 1] || s[0]), citations: [{ kind: 'original', materialId: m[1], quote: s[s.length - 1] || s[0] }] }], clarification: '', notice: '' };
}

const server = http.createServer((req, res) => {
  const url = new URL(req.url, 'http://x');
  let body = '';
  req.on('data', c => { body += c; });
  req.on('end', async () => {
    log.push({ method: req.method, path: url.pathname, query: Object.fromEntries(url.searchParams), auth: req.headers.authorization || '', oauthToken: req.headers['x-oauth-token'] || '', ts: req.headers['x-request-timestamp'] || '' });
    const json = (status, obj) => { res.writeHead(status, { 'Content-Type': 'application/json' }); res.end(JSON.stringify(obj)); };
    if (url.pathname === '/__log') return json(200, log);
    if (url.pathname === '/__chatlog') return json(200, chatLog);
    if ((url.pathname === '/access_token' || url.pathname === '/oauth/token') && req.method === 'POST') {
      const form = new URLSearchParams(body);
      const appId = form.get('app_id') || form.get('client_id');
      const appKey = form.get('app_key') || form.get('client_secret');
      if (form.get('code') !== 'good-code' || appId !== 'app-id' || appKey !== 'app-key' || form.get('grant_type') !== 'authorization_code') {
        return json(400, { error: 'invalid_grant' });
      }
      return json(200, { access_token: 'user-token-1', token_type: 'Bearer', expires_in: 3600 });
    }
    if (url.pathname.startsWith('/api/v1/')) {
      const okBearer = req.headers.authorization === 'Bearer test-secret';
      const oauthHdr = req.headers['x-oauth-token'];
      const okOAuth = !oauthHdr || oauthHdr === 'user-token-1';
      if (!okBearer || !okOAuth || !/^\d{10}$/.test(req.headers['x-request-timestamp'] || '')) return json(401, { Code: 20001, Message: 'invalid access secret or oauth token' });
    }
    if (url.pathname === '/api/v1/user/favlists' || url.pathname === '/api/v1/user/favorites/lists') {
      return json(200, { Code: 0, Data: { Items: [{ FavlistUrlToken: 'fav-python', UrlToken: 'fav-python', Title: 'Python 学习', ItemCount: 2 }, { FavlistUrlToken: 'fav-design', UrlToken: 'fav-design', Title: '设计参考', ItemCount: 1 }] } });
    }
    if (url.pathname === '/api/v1/user/favlist_contents' || url.pathname === '/api/v1/user/favorites/items') {
      const token = url.searchParams.get('FavlistUrlToken') || url.searchParams.get('UrlToken');
      if (token !== 'fav-python') return json(200, { Code: 0, Data: { Items: [], Paging: { IsEnd: true } } });
      return json(200, { Code: 0, Data: { Items: [
        { Content: { Title: 'pandas 2.0 之后 append 不能用了怎么办？', Url: 'https://www.zhihu.com/question/600000001/answer/600000002', AuthorName: '数据分析小站', ContentText: '升级到 pandas 2.0 后 df.append 会报 AttributeError，改成 pd.concat 就行。', ContentType: 'answer' } },
        { Content: { Title: '列表推导式怎么写更清楚？', Url: 'https://www.zhihu.com/question/600000020/answer/600000021', AuthorName: '答主丙', ContentText: '先写清楚循环，再改写成推导式。', ContentType: 'answer' } }
      ], Paging: { IsEnd: true, NextOffset: 0 } } });
    }
    if (url.pathname === '/api/v1/user/collections') {
      return json(200, { Code: 0, Data: { Items: [
        { Content: { Title: 'pandas 2.0 之后 append 不能用了怎么办？', Url: 'https://www.zhihu.com/question/600000001/answer/600000002', AuthorName: '数据分析小站', ContentText: '升级到 pandas 2.0 后 df.append 会报 AttributeError，改成 pd.concat 就行。', ContentType: 'answer' } }
      ], Paging: { IsEnd: true, NextOffset: 0 } } });
    }
    if (url.pathname === '/api/v1/content/zhihu_search' || url.pathname === '/api/v1/content/global_search') {
      const q = url.searchParams.get('Query') || '';
      if (q === 'ratelimit-test' && !globalThis.__rlSeen) { globalThis.__rlSeen = true; return json(200, { Code: 429, Message: 'rate limit exceeded' }); }
      const items = searchItems(q);
      if (!items) return json(200, { Code: 30001, Message: 'quota exceeded for today' });
      const filtered = url.pathname.endsWith('global_search') ? items : items.filter(it => it.Url.includes('zhihu.com'));
      return json(200, { Code: 0, Message: 'success', Data: { Items: filtered.slice(0, Number(url.searchParams.get('Count')) || 10) } });
    }
    if (url.pathname === '/api/v1/content/hot_list') return json(200, { Code: 0, Data: { Total: 3, Items: [{ Title: 'pandas 2.0 升级后旧代码大量报错，该怎么迁移？', Url: 'https://www.zhihu.com/question/600000001', Summary: '热议' }, { Title: '如何看待 AI 编程助手普及？', Url: 'https://www.zhihu.com/question/600000003', Summary: '' }, { Title: '地铁线路图为什么不按真实比例画？', Url: 'https://www.zhihu.com/question/600000004', Summary: '' }] } });
    if (url.pathname === '/api/v1/content/question_answers') {
      // 与真实开放平台一致：必须传 QuestionUrl=完整问题链接
      if (!/^https:\/\/www\.zhihu\.com\/question\/\d+$/.test(url.searchParams.get('QuestionUrl') || '')) return json(200, { Code: 40001, Message: 'QuestionUrl must be a valid Zhihu question URL' });
      // 真实接口的回答条目不带标题
      return json(200, { Code: 0, Data: { Items: searchItems('同一问题').map(({ Title, ...rest }) => rest) } });
    }
    // 与真实开放平台返回的结构一致（2026-11 实测）：Data 是各接口额度的数组
    if (url.pathname === '/api/v1/quota') return json(200, { Code: 0, Data: [{ APIID: 'global_search', APIName: '全网搜索', TotalQuota: 5000, TotalUsed: 15, RemainingQuota: 4985 }, { APIID: 'zhihu_search', APIName: '知乎搜索', TotalQuota: 5000, TotalUsed: 10, RemainingQuota: 4990 }, { APIID: 'hot_list', APIName: '热榜', TotalQuota: 100, TotalUsed: 1, RemainingQuota: 99 }] });
    if (url.pathname.endsWith('/chat/completions') && req.method === 'POST') {
      if (req.headers.authorization !== 'Bearer test-key') return json(401, { error: { message: 'bad key' } });
      const payload = JSON.parse(body);
      chatLog.push({ model: payload.model, thinking: payload.thinking || null, reasoning_effort: payload.reasoning_effort || null, response_format: payload.response_format || null, fixing: String(payload.messages[0].content).includes('JSON 修复器') });
      const system = payload.messages[0].content, user = payload.messages[1].content;
      if (user.includes('慢速测试')) await new Promise(r => setTimeout(r, 4000)); // 用于测试取消与异步轮询
      let out;
      // 「坏格式测试」第二步：服务端请模型只修格式，这里返回上一次的正确内容
      if (system.includes('JSON 修复器')) return json(200, { choices: [{ finish_reason: 'stop', message: { role: 'assistant', content: JSON.stringify(globalThis.__lastGood || {}) } }] });
      if (system.includes('收藏整理引擎')) out = stage1(user);
      else if (system.includes('核查引擎')) out = stage3(user);
      else if (system.includes('追问助手')) out = followup(user);
      else if (system.includes('论断提取器')) out = claimsOnly(user);
      else out = {};
      // 「双重编码测试」：模拟模型把 JSON 再包成字符串返回
      // 「坏格式测试」：属性之间少了逗号，本地修补救不回来
      if (user.includes('坏格式测试')) { globalThis.__lastGood = out; return json(200, { choices: [{ finish_reason: 'stop', message: { role: 'assistant', content: JSON.stringify(out).replace(/","/, '" "') } }] }); }
      const content = user.includes('双重编码测试') ? JSON.stringify(JSON.stringify(out)) : '```json\n' + JSON.stringify(out) + '\n```';
      return json(200, { choices: [{ finish_reason: 'stop', message: { role: 'assistant', content } }] });
    }
    json(404, { Code: 404, Message: 'not found' });
  });
});
server.listen(port, '127.0.0.1', () => console.log('mock upstream on', port));
