"""v51：知乎链接读不到正文 → 走知乎开放平台取摘要。
服务器为遵守平台规则不抓取知乎网页。点「读取正文」时：
- 知乎回答链接：用链接里的问题编号取「同一问题下的回答」摘要，并预先勾好这一条；
- 知乎问题链接：列出这个问题下的回答摘要，勾选要整理的几条；
- 知乎专栏文章：开放平台不能按链接读取，提示用标题检索或直接粘贴正文。
勾选后替换编辑页里的这个链接材料。去掉 build_html.py 里 import v51_zhihulink 那两行即可撤回。
"""


def rep(s, old, new, count=1):
    n = s.count(old)
    assert n == count, (n, old[:120])
    return s.replace(old, new)


FUNCS = r'''
  // v51：知乎链接 → 开放平台摘要
  function zhihuLinkInfo(u){
    try{
      const x=new URL(String(u||'').trim());
      if(!/(^|\.)zhihu\.com$/i.test(x.hostname))return null;
      const qa=x.pathname.match(/\/question\/(\d+)(?:\/answer\/(\d+))?/);
      if(qa)return {kind:qa[2]?'answer':'question',questionId:qa[1],answerId:qa[2]||''};
      if(/^zhuanlan\./i.test(x.hostname)||/^\/p\/\d+/.test(x.pathname))return {kind:'article'};
      return {kind:'other'};
    }catch{return null;}
  }
  function openZhihuLink(u,opt={}){
    const z=zhihuLinkInfo(u);if(!z)return false;
    const base={purpose:opt.purpose||'new',materialId:opt.materialId||''};
    if(z.kind==='answer'||z.kind==='question')openZhihuSearch({...base,questionId:z.questionId,scope:'question',pick:z.answerId?'/answer/'+z.answerId:'',note:z.kind==='answer'?'知乎网页不能直接抓取。已通过知乎开放平台取这个问题下的回答摘要，并勾好了你给的这条回答。':'知乎网页不能直接抓取。下面是这个问题下的回答摘要，勾选要整理的几条。'});
    else openZhihuSearch({...base,note:z.kind==='article'?'知乎专栏文章不能直接抓取，开放平台也不能按链接读取。输入文章标题检索它的摘要，或者复制正文直接粘贴。':'这个知乎页面不能直接抓取。输入标题检索它的摘要，或者复制正文直接粘贴。'});
    return true;
  }
'''


def apply(s):
    s = rep(s, '\n  function openZhihuSearch(', FUNCS + '\n  function openZhihuSearch(')
    s = rep(s, "function openZhihuSearch({query='',purpose='new',noteId='',questionId=''}={}){",
            "function openZhihuSearch({query='',purpose='new',noteId='',questionId='',scope='',pick='',note='',materialId=''}={}){")
    # 说明放在弹窗最上面
    s = rep(s, "openModal('去知乎找同题回答',`<p class=\"zg-muted\">用知乎开放平台检索",
            "openModal('去知乎找同题回答',`${note?`<p class=\"zg-alert\">${safe(note)}</p>`:''}<p class=\"zg-muted\">用知乎开放平台检索")
    # 预选范围、记住要勾选的回答；问题范围不需要检索词也自动检索
    s = rep(s, "    modalState={type:'zhihu-search',purpose,noteId,results:[],query:q,questionId};\n    if(q.length>=2)setTimeout(()=>runZhihuSearch(),0);",
            "    modalState={type:'zhihu-search',purpose,noteId,results:[],query:q,questionId,pick,materialId};\n    if(scope){const sel=modal.querySelector('#zg-zs-scope');if(sel&&[...sel.options].some(o=>o.value===scope))sel.value=scope;}\n    if(q.length>=2||(scope==='question'&&questionId))setTimeout(()=>runZhihuSearch(),0);\n    else setTimeout(()=>modal.querySelector('#zg-zs-query')?.focus(),0);")
    s = rep(s, "      ctx.results=C.arr(r.items).filter(it=>it.summary||it.url);",
            "      ctx.results=C.arr(r.items).filter(it=>it.summary||it.url);\n      ctx.pickHit=Boolean(ctx.pick)&&ctx.results.some(it=>(it.url||'').includes(ctx.pick));\n      if(ctx.pick&&!ctx.pickHit&&ctx.results.length)setTimeout(()=>notify('开放平台返回的回答里没有找到这一条，下面是同一问题下的其他回答。'),0);")
    s = rep(s, "<input type=\"checkbox\" data-zs-pick=\"${idx}\" ${idx<2?'checked':''}>",
            "<input type=\"checkbox\" data-zs-pick=\"${idx}\" ${(ctx.pickHit?(it.url||'').includes(ctx.pick):idx<2)?'checked':''}>")
    # 在编辑页里：用所选摘要替换这个知乎链接材料
    s = rep(s, "    const note=ctx.noteId?state.notes.find(n=>n.id===ctx.noteId):null;\n    closeModal();",
            "    const note=ctx.noteId?state.notes.find(n=>n.id===ctx.noteId):null;\n    closeModal();\n    if(ctx.purpose==='editor'&&editor){const at=editor.materials.findIndex(m=>m.id===ctx.materialId);if(at>=0)editor.materials.splice(at,1,...materials);else editor.materials.push(...materials);editor.selected=[...new Set([...editor.selected.filter(id=>id!==ctx.materialId),...materials.map(m=>m.id)])];persistDraft();render();const nx=editor.materials.find(m=>editor.selected.includes(m.id)&&zhihuLinkInfo(m.url)&&!C.text(m.text).trim());if(nx){notify('已替换。接着处理下一个知乎链接。');setTimeout(()=>openZhihuLink(nx.url,{purpose:'editor',materialId:nx.id}),400);return;}return notify('已用知乎开放平台的 '+materials.length+' 份摘要替换这个链接，可以开始整理。');}")
    # 「读取正文」遇到知乎链接时改走开放平台
    # 单篇读取知乎链接 → 弹窗；「全部读取」时先读其他链接，已有摘要的知乎材料跳过，没有正文的再弹窗
    s = rep(s, "async function readMaterials(ids){if(job)return;",
            "async function readMaterials(ids){if(job)return;const ms=ids.map(id=>editor?.materials.find(m=>m.id===id)).filter(Boolean),zh=ms.filter(m=>zhihuLinkInfo(m.url));if(!zh.length)return readMaterialsRaw(ids);const need=zh.find(m=>ids.length===1||!String(m.text||'').trim()),rest=ms.filter(m=>!zh.includes(m)).map(m=>m.id);if(rest.length)await readMaterialsRaw(rest);if(need)openZhihuLink(need.url,{purpose:'editor',materialId:need.id});else if(!rest.length)notify('这些知乎内容已是开放平台摘要，不需要再读取。');}\n  async function readMaterialsRaw(ids){if(job)return;")
    return s
