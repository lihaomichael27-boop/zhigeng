// 模型 JSON 修补的单元测试：node tests/json-repair.test.js
// 从 server.js 里取出 repairJson 单独运行（不启动服务器）。
const fs = require('fs');
const path = require('path');
const src = fs.readFileSync(path.join(__dirname, '..', 'server.js'), 'utf8');
const m = src.match(/function repairJson\(src\) \{[\s\S]*?\n\}\n/);
if (!m) { console.error('FAIL 没有在 server.js 里找到 repairJson'); process.exit(1); }
const text = v => (v == null ? '' : String(v));
const repairJson = new Function('text', m[0] + '\nreturn repairJson;')(text);

const cases = [
  ['正文里未转义的英文引号', '{"a": "他说"注意"就行", "b": 1}', { a: '他说"注意"就行', b: 1 }],
  ['字符串里的裸换行和多余逗号', '{"a": "第一行\n第二行", "b": [1,2,],}', { a: '第一行\n第二行', b: [1, 2] }],
  ['命令里的引号', '{"q": "pip install -i "https://x" pkg"}', { q: 'pip install -i "https://x" pkg' }],
  ['字符串里的 ,} 不被改动', '{"ok": "保留 ,} 字样", "n": [ {"x": 1}, ]}', { ok: '保留 ,} 字样', n: [{ x: 1 }] }],
  ['非法转义保留原文（正则、路径）', '{"a": "用 \\d+ 匹配，路径 C:\\Users"}', { a: '用 \\d+ 匹配，路径 C:\\Users' }],
  ['英文引号后面紧跟英文逗号', '{"a": "回答说"yes", 结果不行", "b": 2}', { a: '回答说"yes", 结果不行', b: 2 }],
  ['正文里像键的引号', '{"a": "格式写成"key": 值", "b": 1}', { a: '格式写成"key": 值', b: 1 }],
  ['字符串里的控制字符', '{"a": "x\u0001y"}'.replace('\\u0001', '\u0001'), { a: 'x\u0001y' }],
  ['合法 JSON 原样保留', '{"a":"正常","b":"也正常","c":[1,{"d":"e"}]}', { a: '正常', b: '也正常', c: [1, { d: 'e' }] }]
];
let failed = 0;
for (const [name, input, expected] of cases) {
  let got;
  try { got = JSON.parse(repairJson(input)); } catch (e) { got = 'ERR ' + e.message; }
  const ok = JSON.stringify(got) === JSON.stringify(expected);
  if (!ok) failed++;
  console.log((ok ? 'PASS ' : 'FAIL ') + name + (ok ? '' : '  — ' + JSON.stringify(got)));
}
console.log(`\n${cases.length - failed}/${cases.length} 项通过`);
process.exit(failed ? 1 : 0);
