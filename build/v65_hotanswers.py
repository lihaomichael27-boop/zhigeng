"""v65：同一问题下的高赞回答。

知识节点卡和结果页的「知识节点」条上多一个「知乎高赞回答」：
- 笔记里有知乎问题／回答链接：用知乎开放平台的「问题下的回答」接口，列出同一问题下其他作者的回答；
- 没有（专栏文章、粘贴的正文）：用问题标题在知乎站内搜索相关回答，并提醒先看是否对题。
都按赞同数从高到低排（前 3 条直接显示，其余收在「再看 N 条」里）。每条可以：
- 收藏：放进这篇笔记所在的收藏夹，之后在首页整理核查；
- 补进这个知识节点：作为新的来源加进这篇笔记，重新整理后参与判断（有机会从「草稿」升到「可靠结论」）。
离线、或服务器没接通这个接口时，如实说明，不显示任何模拟结果。
去掉 build_html.py 里 import v65_hotanswers 那两行即可撤回。
"""
import sys


def rep(s, old, new, count=1):
    n = s.count(old)
    if n != count:
        sys.exit(f"v65 anchor {n} != {count}: {old[:90]!r}")
    return s.replace(old, new)


FUNCS = r'''  // v65：同一问题下的高赞回答（知乎开放平台「问题下的回答」，按赞同数排序）
  let hotAns=null;
  function hotAnswersBtn(note,index){return note&&!note.demo?button('知乎高赞回答','hot-answers',`data-note-id="${safe(note.id)}" data-index="${index}"`,'text'):'';}
  function hotVotes(n){n=Number(n)||0;return n>=10000?(Math.round(n/1000)/10)+' 万':String(n);}
  function hotAnswerId(u){return String(u||'').match(/answer\/(\d+)/)?.[1]||'';}
  function hotSame(a,b){if(!a||!b)return false;if(a===b)return true;const x=hotAnswerId(a);return Boolean(x)&&x===hotAnswerId(b);}
  function hotCollected(url){return lib.items.some(it=>hotSame(it.url,url))||state.notes.some(n=>!n.demo&&C.arr(n.materials).some(m=>hotSame(m.url,url)));}
  async function openHotAnswers(noteId,index){
    const note=state.notes.find(n=>n.id===noteId);if(!note)return notify('没有找到这篇笔记，请刷新页面后再试。');
    const topic=C.arr(note.live?.topics)[index]||null,qid=zhihuQuestionIds(note)[0]||'';
    const i=ZhigengTransport.info(),cap=i.status?.capabilities||{},label=C.text(topic?C.questionLabel(topic):note.title).replace(/[？?]\s*$/,'').slice(0,100);
    const byQuestion=Boolean(qid&&cap.zhihuQuestionAnswers),title=byQuestion?'同一问题下的高赞回答':'知乎上相关的高赞回答';
    if(!i.online||!i.zhihuReady||!(byQuestion||cap.zhihuSearch)){openModal(title,`<p class="zg-alert">${i.online?'服务器还没有接通知乎开放平台的检索接口，暂时查不到。':'当前是离线演示模式，不能调用知乎开放平台。'}这里不会显示任何模拟结果。</p>`,button('关闭','modal-close'));return;}
    if(!byQuestion&&label.length<2)return notify('这张卡还没有问题标题，没法检索。');
    if(job)return notify('当前任务正在运行，请先等它完成。');
    openModal(title,`<p class="zg-muted">${byQuestion?(topic?'「'+safe(label)+'」':'这个问题')+'下其他作者的回答，按赞同数从高到低排。':'用「'+safe(label)+'」在知乎搜索相关的回答，按赞同数从高到低排。它们不一定是同一个问题下的回答，收藏前先看一眼是否对题。'}</p><div id="zg-modal-job"></div><div id="zg-hot-ans" aria-live="polite"></div>`,button('关闭','modal-close'),true);
    hotAns={noteId,index,qid,byQuestion,items:[],cached:false};modalState={type:'hot-answers',noteId,index};
    const task=startJob(byQuestion?'正在读取同一问题下的回答':'正在知乎搜索相关回答');
    try{
      const r=await api(byQuestion?'/api/zhihu/question-answers?questionId='+encodeURIComponent(qid):'/api/zhihu/search?scope=zhihu&count=10&q='+encodeURIComponent(label),null,task.controller.signal);
      if(job!==task||modalState?.type!=='hot-answers')return;endJob(task);
      const own=C.arr(note.materials).map(m=>m.url).filter(Boolean);
      hotAns.items=C.arr(r.items).filter(it=>it&&it.url&&/(^|\.)zhihu\.com$/i.test(it.host||(()=>{try{return new URL(it.url).hostname;}catch{return '';}})())&&!own.some(u=>hotSame(u,it.url))).sort((a,b)=>(Number(b.voteUpCount)||0)-(Number(a.voteUpCount)||0)).slice(0,10);
      hotAns.cached=Boolean(r.cached);paintHotAnswers();
    }catch(e){if(job===task){endJob(task);modalError(e.message||'读取失败，请稍后再试。');}}
  }
  function hotAnswerItem(it,idx){
    const done=hotCollected(it.url);
    return `<li class="zg-hot-ans"><span class="zg-hot-ans-rank" aria-hidden="true">${idx+1}</span><div class="zg-hot-ans-body"><h4>${link(it.title||'知乎回答',it.url)||safe(it.title||'知乎回答')}</h4><p class="zg-hot-ans-meta"><span class="zg-hot-ans-votes">赞同 ${safe(hotVotes(it.voteUpCount))}</span>${[it.author&&('作者 '+it.author),it.editTime].filter(Boolean).map(x=>'<span>'+safe(x)+'</span>').join('')}</p>${it.summary?`<p class="zg-hot-ans-sum">${safe(jClip(it.summary,120))}</p>`:''}<div class="zg-hot-ans-acts">${done?'<span class="zg-hot-ans-done">已在收藏里</span>':button('收藏','hot-answer-save',`data-i="${idx}"`,'secondary')}${button('补进这个知识节点','hot-answer-add',`data-i="${idx}"`,'text')}</div></div></li>`;
  }
  function paintHotAnswers(){
    const box=modal.querySelector('#zg-hot-ans');if(!box||!hotAns)return;
    const list=hotAns.items;
    if(!list.length){box.innerHTML=hotAns.byQuestion?'<p>这个问题下暂时没有别的回答可以推荐。</p>':'<p>知乎上暂时没有搜到相关的回答，可以在「去知乎找同题回答」里换个说法再搜。</p>';return;}
    const top=list.slice(0,3).map(hotAnswerItem).join(''),rest=list.slice(3).map((it,i)=>hotAnswerItem(it,i+3)).join('');
    box.innerHTML=`<ol class="zg-hot-ans-list">${top}</ol>${rest?`<details class="zg-hot-ans-more"><summary>再看 ${list.length-3} 条</summary><ol class="zg-hot-ans-list">${rest}</ol></details>`:''}<p class="zg-muted zg-hot-ans-note">来自知乎开放平台：${hotAns.byQuestion?'同一问题下的回答摘要':'知乎站内搜索的摘要'}，不是全文。「收藏」放进这篇笔记所在的收藏夹，之后可以整理核查；「补进这个知识节点」把它作为新的来源，和原来的收藏一起重新整理。${hotAns.cached?'命中 5 分钟缓存，没有重复消耗额度。':''}</p>`;
  }
  function hotAnswerSave(idx){
    const it=hotAns?.items?.[idx],note=state.notes.find(n=>n.id===hotAns?.noteId);if(!it||!note)return;
    if(hotCollected(it.url)){paintHotAnswers();return notify('这篇已经在收藏里了。');}
    const target=note.folder||'我的收藏',items=libAdd([{u:it.url,k:libLinkKind(it.url)}],target);if(!items.length)return;
    if(it.title){items[0].title=libClip(it.title,48);libSave();}
    paintHotAnswers();notify('已收藏到「'+target+'」。回到首页点「整理核查」，就能核对它。');
  }
  function hotAnswerAdd(idx){
    const it=hotAns?.items?.[idx],note=state.notes.find(n=>n.id===hotAns?.noteId);if(!it||!note)return;
    const m=C.material({id:C.id(),title:it.title,url:it.url,author:it.author,publishedAt:it.editTime||'',text:it.summary||'',origin:'zhihu-open-platform',reading:{status:it.summary?'excerpt':'provided',complete:false,contentScope:'excerpt',notices:['来自知乎开放平台「问题下的回答」的摘要片段，不是全文；可补全文后重新整理。'],retrievedAt:C.now()},readingConfirmed:Boolean(it.summary)});
    closeModal();
    if(!openEditor(note,[m]))return;
    editor.selected=[...new Set([...editor.selected,m.id])];persistDraft();render();
    notify('已把这条回答补进来。点「分析、整理并核查」后，它会作为新的来源参与判断。');
  }
'''

CSS = r'''
<style id="zg-v65">
/* === v65：同题高赞回答 === */
.zg-hot-ans-list{list-style:none;margin:6px 0 0;padding:0;display:flex;flex-direction:column}
.zg-hot-ans{display:flex;gap:14px;padding:16px 0;border-top:1px solid var(--zg-line)}
.zg-hot-ans:first-child{border-top:0}
.zg-hot-ans-rank{flex:none;width:24px;font:700 22px/1.3 var(--zg-serif);color:var(--zg-blue)}
.zg-hot-ans-body{flex:1;min-width:0;display:flex;flex-direction:column;gap:6px}
.zg-hot-ans-body h4{margin:0;font-size:16px;line-height:1.55}
.zg-hot-ans-body h4 a{color:var(--zg-ink);text-decoration:none}
.zg-hot-ans-body h4 a:hover{color:var(--zg-blue);text-decoration:underline;text-underline-offset:3px}
.zg-hot-ans-meta{margin:0;display:flex;flex-wrap:wrap;gap:4px 14px;font-size:13px;color:var(--zg-muted)}
.zg-hot-ans-votes{font-weight:600;color:var(--zg-ink)}
.zg-hot-ans-sum{margin:0;font-family:var(--zg-serif);font-size:15px;line-height:1.75;color:var(--zg-text)}
.zg-hot-ans-acts{display:flex;flex-wrap:wrap;align-items:center;gap:8px 16px;margin-top:2px}
.zg-hot-ans-acts .zg-btn{min-height:40px}
.zg-hot-ans-done{display:inline-flex;align-items:center;min-height:40px;font-size:14px;color:var(--zg-green)}
.zg-hot-ans-more>summary{display:inline-flex;align-items:center;min-height:40px;cursor:pointer;font-size:14px;color:var(--zg-blue)}
.zg-hot-ans-note{margin-top:12px;font-size:13px}
</style>
'''


def apply(s):
    s = rep(s, "  function topicNodeStrip(note,topic,index){", FUNCS + "  function topicNodeStrip(note,topic,index){")
    s = rep(s, "<div class=\"zg-actions\">${primaryBtn}${sourceBtn}", "<div class=\"zg-actions\">${primaryBtn}${sourceBtn}${hotAnswersBtn(note,index)}")
    s = rep(s, "${!n.demo&&n.level&&n.objectType==='question_card'&&n.potentialSourceCount<2?button('去知乎找同题回答','zhihu-second',`data-note-id=\"${safe(n.noteId)}\" data-index=\"${n.topicIndex}\"`,'text'):''}",
            "${!n.demo&&n.level&&n.objectType==='question_card'&&n.potentialSourceCount<2?button('去知乎找同题回答','zhihu-second',`data-note-id=\"${safe(n.noteId)}\" data-index=\"${n.topicIndex}\"`,'text'):''}${!n.demo&&n.objectType==='question_card'?hotAnswersBtn(state.notes.find(x=>x.id===n.noteId),n.topicIndex):''}")
    s = rep(s, "      if(action==='zhihu-second')return secondSource(el.dataset.noteId,Number(el.dataset.index));",
            "      if(action==='zhihu-second')return secondSource(el.dataset.noteId,Number(el.dataset.index));\n"
            "      if(action==='hot-answers')return openHotAnswers(el.dataset.noteId,Number(el.dataset.index));\n"
            "      if(action==='hot-answer-save')return hotAnswerSave(Number(el.dataset.i));\n"
            "      if(action==='hot-answer-add')return hotAnswerAdd(Number(el.dataset.i));")
    return rep(s, '</head>', CSS + '</head>')
