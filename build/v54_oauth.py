"""v54：知乎账号 OAuth 登录与收藏夹/近期收藏导入体验升级。

- 首页添加收藏区下方状态栏直接露出知乎授权与导入入口：
  - 已配 OAuth 但未授权：显示「连接知乎账号导入收藏」按钮。
  - 已通过 OAuth 授权：显示「已连接知乎账号」徽标、「从知乎收藏夹导入」和「退出授权」。
  - 仅配 Access Secret 未配 OAuth：显示快捷「从知乎收藏夹导入」入口。
- 收藏夹导入弹窗支持同时读取「近期收藏」与各个收藏夹，支持字符串游标分页（NextOffset），并可随时退出知乎授权。
- 服务状态弹窗与回跳提示条（#zhihu-folder / #zhihu-folder-auth-failed）同步反映当前授权状态与排障说明。
去掉 build_html.py 里 import v54_oauth 那两行即可撤回。
"""


def rep(s, old, new, count=1):
    n = s.count(old)
    assert n == count, (n, old[:120])
    return s.replace(old, new)


OLD_FOLDERS = r'''  async function openZhihuFolders(onImport){
    folderImport={onImport,lists:[],items:[],token:'',title:'',paging:null};
    openModal('从知乎收藏夹导入',`<div id="zg-zf-body"><p class="zg-muted" role="status">正在读取你的知乎收藏夹…</p></div>`,button('取消','modal-close')+button('导入所选内容','zf-import','','primary'),true);
    try{const r=await api('/api/zhihu/favorites/lists');if(!folderImport)return;folderImport.lists=C.arr(r.items);paintFolders();}catch(e){paintFolderError(e);}
  }
  function paintFolderError(e){const body=modal.querySelector('#zg-zf-body');if(!body)return;body.innerHTML=`<p class="zg-alert">${safe(e.message||'读取失败。')}</p>${e.code==='ZHIHU_OAUTH_REQUIRED'?button('连接知乎账号','zf-connect','','primary'):''}<p class="zg-muted">也可以直接粘贴正文，或用「去知乎找同题回答」取得检索摘要。</p>`;}
  function paintFolders(){const body=modal.querySelector('#zg-zf-body'),f=folderImport;if(!body||!f)return;body.innerHTML=f.lists.length?`<p>选择一个收藏夹：</p><div class="zg-menu">${f.lists.map(l=>button(safe(l.title)+(l.count?' · '+l.count+' 条':''),'zf-folder',`data-token="${safe(l.token)}" data-title="${safe(l.title)}"`)).join('')}</div>`:'<p>接口没有返回收藏夹。</p>';}
  async function loadFolderItems(token,title,more=false){
    const f=folderImport;if(!f||!token)return;
    if(!more){f.items=[];f.token=token;f.title=title||'知乎收藏夹';f.paging=null;}
    const body=modal.querySelector('#zg-zf-body');if(body&&!more)body.innerHTML='<p class="zg-muted" role="status">正在读取收藏内容…</p>';
    try{
      const offset=more?(f.paging?.nextOffset??f.items.length):0;
      const r=await api('/api/zhihu/favorites/items?token='+encodeURIComponent(token)+'&offset='+offset+'&limit=20');
      if(folderImport!==f)return;
      f.items=[...f.items,...C.arr(r.items)];f.paging=r.paging||null;
      const box=modal.querySelector('#zg-zf-body');
      if(box)box.innerHTML=`<p><strong>${safe(f.title)}</strong> · 勾选要整理的内容（接口返回的摘要，不是全文）</p><div class="zg-zhihu-results">${f.items.map((it,idx)=>`<label class="zg-zhihu-result"><input type="checkbox" data-zf-pick="${idx}" ${idx<5?'checked':''}><div><h4>${it.url?link(it.title,it.url):safe(it.title)}</h4><p>${safe(it.summary||'（没有摘要，导入后请补正文）')}</p><p class="zg-zhihu-meta">${[it.author,it.contentType,it.editTime].filter(Boolean).map(safe).join(' · ')}</p></div></label>`).join('')}</div><div class="zg-actions">${f.paging&&!f.paging.isEnd?button('加载更多','zf-more','','text'):''}${button('返回收藏夹列表','zf-back','','text')}</div>`;
    }catch(e){paintFolderError(e);}
  }
  function importFolderItems(){
    const f=folderImport;if(!f?.items?.length)return modalError('请先选择收藏夹并勾选内容。');
    const picked=[...modal.querySelectorAll('[data-zf-pick]:checked')].map(el=>f.items[Number(el.dataset.zfPick)]).filter(Boolean);
    if(!picked.length)return modalError('请至少勾选一条。');
    const materials=picked.map(it=>({id:C.id(),title:it.title,url:it.url,author:it.author,publishedAt:it.editTime||'',text:it.summary||'',origin:'zhihu-favorites',reading:{status:it.summary?'excerpt':'provided',complete:false,contentScope:'excerpt',notices:['来自知乎收藏夹接口的摘要片段，不是全文。']}}));
    const onImport=f.onImport;folderImport=null;closeModal();onImport({name:f.title||'知乎收藏夹',materials});
  }
  window.ZhigengNativeFolder={open:({onImport})=>openZhihuFolders(onImport)};'''

NEW_FOLDERS = r'''  function zhihuAuthBar(){
    const i=ZhigengTransport.info(),st=i.status||{},cap=st.capabilities||{};
    if(!i.online)return '';
    if(cap.zhihuOAuth&&!st.zhihuAuthorized){
      return button('连接知乎账号导入收藏','zf-connect','','secondary zg-zf-btn');
    }
    if(cap.zhihuOAuth&&st.zhihuAuthorized){
      const openBtn=cap.zhihuCollectionSync?button('从知乎收藏夹导入','zf-open','','secondary zg-zf-btn'):'';
      return `<span class="zg-zf-pill">已连接知乎账号</span>${openBtn}${button('退出授权','zf-logout','','text zg-zf-out')}`;
    }
    if(cap.zhihuCollectionSync){
      return button('从知乎收藏夹导入','zf-open','','text zg-zf-out');
    }
    return '';
  }
  function zhihuHashAlert(){
    if(location.hash==='#zhihu-folder'){
      const authed=Boolean(ZhigengTransport.info().status?.zhihuAuthorized);
      const msg=authed?'已连接知乎账号，请选择要导入的收藏夹或近期收藏。':'已返回知更，请选择知乎收藏夹继续。';
      return `<p class="zg-alert" role="status">${msg}</p>`;
    }
    if(location.hash==='#zhihu-folder-auth-failed'){
      return '<p class="zg-alert" role="status">知乎授权未完成（请确认知乎账号已实名认证并绑定手机号，且回调地址配置一致），可以重新连接或手动粘贴内容。</p>';
    }
    return '';
  }
  async function logoutZhihu(){
    try{await api('/api/zhihu/logout',{});}catch{/* 忽略网络抖动 */}
    statusInfo=await ZhigengTransport.refreshStatus();
    if(folderImport){folderImport=null;closeModal();}
    if(location.hash==='#zhihu-folder'||location.hash==='#zhihu-folder-auth-failed'){
      history.replaceState(null,'',location.pathname+location.search);
    }
    render();notify('已退出知乎账号授权。');
  }
  async function openZhihuFolders(onImport){
    folderImport={onImport,lists:[],items:[],token:'',title:'',paging:null};
    const foot=button('取消','modal-close')+button('导入所选内容','zf-import','','primary');
    openModal('从知乎收藏夹导入','<div id="zg-zf-body"><p class="zg-muted" role="status">正在读取你的知乎收藏夹…</p></div>',foot,true);
    try{
      const r=await api('/api/zhihu/favorites/lists');
      if(!folderImport)return;
      folderImport.lists=C.arr(r.items);paintFolders();
    }catch(e){paintFolderError(e);}
  }
  function paintFolderError(e){
    const body=modal.querySelector('#zg-zf-body');if(!body)return;
    const needAuth=e.code==='ZHIHU_OAUTH_REQUIRED';
    body.innerHTML=`<p class="zg-alert">${safe(e.message||'读取失败。')}</p>`
      +(needAuth?`<div class="zg-actions">${button('连接知乎账号','zf-connect','','primary')}</div>`:'')
      +'<p class="zg-muted">也可以直接粘贴正文，或用「去知乎找同题回答」取得检索摘要。</p>';
  }
  function paintFolders(){
    const body=modal.querySelector('#zg-zf-body'),f=folderImport;if(!body||!f)return;
    const authed=Boolean(ZhigengTransport.info().status?.zhihuAuthorized);
    const bar=authed?`<div class="zg-zf-authbar"><span>已通过知乎账号授权读取个人收藏</span>${button('退出授权','zf-logout','','text zg-zf-out')}</div>`:'';
    const recentBtn=button('近期收藏（按最近收藏顺序查看）','zf-recent','','secondary');
    const listHtml=f.lists.length
      ?`<p>选择一个收藏夹，或直接查看近期收藏：</p><div class="zg-menu">${recentBtn}${f.lists.map(l=>button(safe(l.title)+(l.count?' · '+l.count+' 条':''),'zf-folder',`data-token="${safe(l.token)}" data-title="${safe(l.title)}"`)).join('')}</div>`
      :`<p>暂未返回收藏夹列表，可以先查看近期收藏：</p><div class="zg-menu">${recentBtn}</div>`;
    body.innerHTML=bar+listHtml;
  }
  function paintPickedItems(f){
    const box=modal.querySelector('#zg-zf-body');if(!box)return;
    const rows=f.items.map((it,idx)=>{
      const meta=[it.author,it.contentType,it.editTime].filter(Boolean).map(safe).join(' · ');
      return `<label class="zg-zhihu-result"><input type="checkbox" data-zf-pick="${idx}" ${idx<5?'checked':''}><div><h4>${it.url?link(it.title,it.url):safe(it.title)}</h4><p>${safe(it.summary||'（没有摘要，导入后请补正文）')}</p><p class="zg-zhihu-meta">${meta}</p></div></label>`;
    }).join('');
    const moreBtn=f.token!=='__recent__'&&f.paging&&!f.paging.isEnd?button('加载更多','zf-more','','text'):'';
    box.innerHTML=`<p><strong>${safe(f.title)}</strong> · 勾选要整理的内容（接口返回的摘要，不是全文）</p>`
      +(rows?`<div class="zg-zhihu-results">${rows}</div>`:'<p class="zg-muted">这里还没有可导入的收藏内容。</p>')
      +`<div class="zg-actions">${moreBtn}${button('返回收藏夹列表','zf-back','','text')}</div>`;
  }
  async function loadRecentFavorites(){
    const f=folderImport;if(!f)return;
    f.items=[];f.token='__recent__';f.title='近期收藏';f.paging=null;
    const body=modal.querySelector('#zg-zf-body');
    if(body)body.innerHTML='<p class="zg-muted" role="status">正在读取近期收藏…</p>';
    try{
      const r=await api('/api/zhihu/favorites/recent?limit=20');
      if(folderImport!==f)return;
      f.items=C.arr(r.items);f.paging=r.paging||null;
      paintPickedItems(f);
    }catch(e){paintFolderError(e);}
  }
  async function loadFolderItems(token,title,more=false){
    const f=folderImport;if(!f||!token)return;
    if(!more){f.items=[];f.token=token;f.title=title||'知乎收藏夹';f.paging=null;}
    const body=modal.querySelector('#zg-zf-body');
    if(body&&!more)body.innerHTML='<p class="zg-muted" role="status">正在读取收藏内容…</p>';
    try{
      const offset=more?(f.paging?.nextOffset??f.items.length):0;
      const qs='token='+encodeURIComponent(token)+'&offset='+encodeURIComponent(String(offset))+'&limit=20';
      const r=await api('/api/zhihu/favorites/items?'+qs);
      if(folderImport!==f)return;
      f.items=[...f.items,...C.arr(r.items)];f.paging=r.paging||null;
      paintPickedItems(f);
    }catch(e){paintFolderError(e);}
  }
  function importFolderItems(){
    const f=folderImport;if(!f?.items?.length)return modalError('请先选择收藏夹并勾选内容。');
    const picked=[...modal.querySelectorAll('[data-zf-pick]:checked')].map(el=>f.items[Number(el.dataset.zfPick)]).filter(Boolean);
    if(!picked.length)return modalError('请至少勾选一条。');
    const materials=picked.map(it=>({
      id:C.id(),title:it.title,url:it.url,author:it.author,publishedAt:it.editTime||'',
      text:it.summary||'',origin:'zhihu-favorites',
      reading:{status:it.summary?'excerpt':'provided',complete:false,contentScope:'excerpt',notices:['来自知乎收藏夹接口的摘要片段，不是全文。']}
    }));
    const onImport=f.onImport;folderImport=null;closeModal();
    onImport({name:f.title||'知乎收藏夹',materials});
  }
  window.ZhigengNativeFolder={open:({onImport})=>openZhihuFolders(onImport)};'''

OLD_ALERT = (
    "const alerts=location.hash==='#zhihu-folder'"
    "?'<p class=\"zg-alert\" role=\"status\">已返回知更，请选择知乎公开收藏夹继续。</p>'"
    ":location.hash==='#zhihu-folder-auth-failed'"
    "?'<p class=\"zg-alert\" role=\"status\">知乎授权未完成，可以重新连接或手动添加。</p>':'';"
)

OLD_CLICK = (
    "      if(action==='zf-connect'){"
    "location.href=(document.querySelector('meta[name=\"zhigeng-api-base\"]')?.content||'')"
    ".replace(/\\/+$/,'')+'/auth/zhihu/start';return;}"
)

NEW_CLICK = (
    "      if(action==='zf-open'&&window.ZhigengNativeFolder)"
    "return window.ZhigengNativeFolder.open({onImport:acceptNativeFolder});\n"
    "      if(action==='zf-recent')return loadRecentFavorites();\n"
    "      if(action==='zf-logout')return logoutZhihu();\n"
    + OLD_CLICK
)

CSS = r'''
<style id="zg-v54">
/* === v54：知乎 OAuth 登录与收藏导入状态栏 === */
.zg-lib-status{display:flex;align-items:center;flex-wrap:wrap;gap:8px}
.zg-zf-pill{display:inline-flex;align-items:center;gap:6px;padding:4px 12px;min-height:32px;border-radius:999px;font-size:12px;font-weight:600;border:1px solid #c5d8fb;background:var(--zg-blue-bg);color:var(--zg-blue);white-space:nowrap}
.zg-zf-pill::before{content:"";width:7px;height:7px;border-radius:50%;background:currentColor;flex-shrink:0}
.zg-zf-btn{min-height:32px!important;padding:4px 12px!important;border-radius:999px!important;font-size:12.5px!important}
.zg-zf-out{min-height:32px!important;padding:4px 8px!important;font-size:12.5px!important}
.zg-zf-authbar{display:flex;align-items:center;justify-content:space-between;gap:8px;flex-wrap:wrap;padding:8px 12px;margin:0 0 12px;border-radius:8px;background:var(--zg-blue-bg);color:var(--zg-blue);font-size:13px}
</style>
'''


def apply(s):
    s = rep(
        s,
        "${item(Boolean(i.online&&cap.zhihuOAuth),'知乎账号授权（OAuth）')}",
        "${item(Boolean(i.online&&cap.zhihuOAuth),'知乎账号授权（OAuth'+(st.zhihuAuthorized?' · 已连接':'')+'）')}",
    )
    s = rep(s, OLD_FOLDERS, NEW_FOLDERS)
    s = rep(
        s,
        '<div class="zg-lib-status">${statusChip()}</div>',
        '<div class="zg-lib-status">${statusChip()}${zhihuAuthBar()}</div>',
    )
    s = rep(s, OLD_ALERT, 'const alerts=zhihuHashAlert();', count=2)
    s = rep(s, OLD_CLICK, NEW_CLICK)
    s = rep(s, '</head>', CSS + '</head>')
    return s
