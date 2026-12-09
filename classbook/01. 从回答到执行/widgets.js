window.SYMBOLS = {};
(() => {
 const W=window.WIDGETS=window.WIDGETS||{};
 W.agentTrace=root=>{
  const states=[['模型','检索项目','search_project("录音助手")'],['工具','返回观察','发现 P1 与 P2 两个项目'],['模型','暂停询问','信息不足：应该选择哪个项目？'],['用户','补充信息','选择团队生产项目 P2'],['运行时','校验与执行','校验 create_task 的参数和写入权限'],['工具','返回结果','task_id = T7，保存成功'],['模型','汇报结果','根据工具证据给出任务标识']];
  UI.head(root,'逐步观察 · 谁在决定，谁在执行？');
  const panel=document.createElement('div');panel.className='trace-panel';root.append(panel);
  const anim=UI.player(root,{steps:states.length-1,autoplay:false,loop:false,label:k=>`第 ${k+1} / ${states.length} 步`,on:k=>{
   const state=states[Math.round(k)];panel.replaceChildren();
   for(const text of state){const p=document.createElement('p');p.textContent=text;panel.append(p);}
  }});
  root._redraw=()=>anim.render();
 };
})();
