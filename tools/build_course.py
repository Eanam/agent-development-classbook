#!/usr/bin/env python3
"""Build the registered course lessons into Classbook. Requires Markdown (requirements.txt)."""
from pathlib import Path
import hashlib, html, json, re, subprocess, sys
import markdown
ROOT = Path(__file__).resolve().parents[1]
SITE = ROOT / 'classbook'
source = (ROOT / '01.md').read_text()
version = hashlib.sha256(source.encode()).hexdigest()[:16]
parts = re.split(r'^### ', source.split('## 正文内容\n',1)[1].split('## 思考题',1)[0], flags=re.M)[1:]
questions = re.findall(r'^\d+\. (.+)$', source.split('## 思考题',1)[1].split('## 你的反馈',1)[0], re.M)
assert len(parts)==5 and len(questions)==3, 'Source structure changed; review the mapping before rebuilding.'
cfg=json.loads((SITE/'classbook.json').read_text());cfg.update(lang='zh-CN',key='eanam-agent-development-v1')
unit=cfg['units'][0];unit['blurb']='控制权、工具反馈、受控循环与首课作答'
(SITE/'classbook.json').write_text(json.dumps(cfg,ensure_ascii=False,indent=2)+'\n')
keys=['模型是否参与决定执行路径，是区分三种设计的关键。','模型提出动作，运行时校验并执行，工具返回结果。','工具结果必须进入下一次决策。','停止与暂停条件由程序落实。','用可核验的成功标准约束任务。']
sections=[]
for i,part in enumerate(parts):
 title,body=part.split('\n',1)
 content=markdown.markdown(body,extensions=['tables','fenced_code'])
 if i==2:
  content+='<div class="stage" data-widget="agentTrace"></div>'
 sections.append(f'<section class="lesson" data-title="{html.escape(title)}" data-short="{html.escape(title)}" data-badge="CONCEPT" data-time="3 min" data-level="Beginner" data-sub="{keys[i]}"><aside class="side-src" hidden><div class="s-text"><p>以录音转写生成待办为例，观察系统如何从回答走向执行。</p></div><div class="s-key">{keys[i]}</div><ul class="s-learn"><li>能用自己的话解释本节机制</li></ul></aside><div class="prose">{content}</div></section>')
form='<form id="learning-feedback"><p>答案自动保存在当前浏览器。完成后提交给导师分析；提交不代表已经掌握。</p>'
for i,q in enumerate(questions,1):
 form+=f'<fieldset><legend>思考题 {i}</legend><p>{html.escape(q)}</p><label for="answer-{i}">你的答案</label><textarea id="answer-{i}" name="q{i}" rows="7" required maxlength="12000"></textarea><label for="confidence-{i}">答题信心</label><select id="confidence-{i}" name="confidence{i}"><option value="unsure">不确定</option><option value="partial">部分理解</option><option value="confident">有信心</option></select><label for="help-{i}">作答过程</label><select id="help-{i}" name="help{i}"><option value="independent">独立作答</option><option value="notes">参考教材或提示</option><option value="solution">看过答案后修改</option></select></fieldset>'
form+='''<label for="feedback-text">困惑、技术栈与课程调整建议</label><textarea id="feedback-text" name="feedback" rows="5" maxlength="12000"></textarea><label for="issue-repo">反馈仓库（owner/repo）</label><input id="issue-repo" name="repo" placeholder="owner/repo" autocomplete="off"><p>点击后进入 GitHub，请检查正文再发布。答案会对该仓库有访问权限的人可见。</p><p id="draft-status" role="status" aria-live="polite"></p><div class="feedback-actions"><button type="submit" class="btn go">生成反馈 Issue</button><button type="button" id="download-feedback" class="btn">下载反馈 JSON</button><button type="button" id="new-submission" class="btn">开始一次新作答</button></div><a id="issue-link" hidden target="_blank" rel="noopener noreferrer">前往 GitHub 发布反馈</a><p id="submission-status" role="status" aria-live="polite"></p></form>'''
sections.append('<section class="lesson" data-title="作答与反馈" data-short="作答与反馈" data-badge="PRACTICE" data-time="15 min" data-level="Beginner" data-sub="用答案暴露理解，交给导师调整下一课。"><aside class="side-src" hidden><div class="s-text"><p>请先独立作答，再决定是否回看教材。</p></div><div class="s-key">作答提供掌握证据，阅读进度只是浏览记录。</div><ul class="s-learn"><li>完成三道题并说明困惑</li></ul></aside><div class="prose">'+form+'</div></section>')
folder=SITE/unit['folder'];(folder/'content.html').write_text('\n'.join(sections))
meta={'schema_version':1,'course_id':'agent-development','lesson_id':'01','content_version':version,'questions':[{'id':f'q{i}','prompt':q} for i,q in enumerate(questions,1)]}
(folder/'lesson-meta.js').write_text('window.LESSON_META = '+json.dumps(meta,ensure_ascii=False)+';\n')
(SITE/'home.html').write_text('''<section class="prose" style="max-width:850px;margin:40px auto;padding:24px"><p>AGENT DEVELOPMENT · BLOOMTUTOR × CLASSBOOK</p><h1>从回答走向执行</h1><p>先理解模型、工具与运行时如何配合，再构建自己的 Agent。</p><p>当前开放第一课，预计阅读 15 分钟。完成三道思考题后，将答案和困惑提交给导师，再调整下一课。</p><p><a class="btn go" href="01.%20从回答到执行/index.html">开始第一课 →</a> <a href="01.%20从回答到执行/index.html#s6">继续作答</a></p><h2>学习方法</h2><ol><li>阅读五个小节，逐步观察工具反馈轨迹。</li><li>独立作答并记录信心，答案保存在当前浏览器。</li><li>提交 GitHub Issue，回到 Codex 同步反馈。</li></ol><p>侧栏进度表示浏览过的页面，不表示已通过掌握评估。</p><h2>课程来源</h2><p>教材由 BloomTutor 按学习目标生成，源文件为 Agent开发/01.md。网页基于 Classbook 开源引擎；互动轨迹与反馈组件为本地扩展。</p></section>''')
# Keep the existing first-lesson paths and form names so saved drafts survive.
# Additional lessons use the same trusted-source renderer and legacy feedback fields.
course = json.loads((ROOT / 'course.json').read_text())
for lesson in course['lessons']:
 if lesson['id'] == '01':
  continue
 src = (ROOT / lesson['source']).read_text()
 lid = lesson['id']
 heading = src.splitlines()[0].removeprefix('# ')
 name = heading.split(' · ', 1)[-1]
 target = SITE / lid
 target.mkdir(exist_ok=True)
 body = src.split('## 思考题', 1)[0]
 blocks = re.split(r'^#{2,3} ', body, flags=re.M)[1:]
 rendered = []
 for block in blocks:
  title, text = block.split('\n', 1)
  if not text.strip():
   continue
  rendered.append(f'<section class="lesson" data-title="{html.escape(title, quote=True)}" data-short="{html.escape(title, quote=True)}" data-badge="CONCEPT" data-time="" data-level="" data-sub="{html.escape(title, quote=True)}"><div class="prose">{markdown.markdown(text, extensions=["tables", "fenced_code"])}</div></section>')
 qs = re.findall(r'^\d+\. (.+)$', src.split('## 思考题', 1)[1].split('## 你的反馈', 1)[0], re.M)
 assert qs, f'No questions in {lid}'
 # Reuse the existing, tested field names and controls; replace only fieldsets.
 fields = []
 for i, question in enumerate(qs, 1):
  template = re.search(r'<fieldset>.*?</fieldset>', form, re.S).group()
  template = template.replace(html.escape(questions[0]), html.escape(question))
  template = template.replace('思考题 1', f'思考题 {i}')
  for prefix in ['answer-', 'confidence-', 'help-', 'q', 'confidence', 'help']:
   template = template.replace(f'{prefix}1"', f'{prefix}{i}"')
  fields.append(template)
 new_form = re.sub(r'<fieldset>.*</fieldset>', lambda _: ''.join(fields), form, flags=re.S)
 rendered.append('<section class="lesson" data-title="作答与反馈" data-short="作答与反馈" data-badge="PRACTICE" data-time="" data-level="" data-sub="独立作答，由导师评估"><div class="prose">' + new_form + '</div></section>')
 (target / 'content.html').write_text('\n'.join(rendered))
 (target / 'widgets.js').write_text('// No additional widgets for this lesson.\n')
 meta2 = {'schema_version': 1, 'course_id': course['course_id'], 'lesson_id': lid, 'content_version': hashlib.sha256(src.encode()).hexdigest()[:16], 'questions': [{'id': f'q{i}', 'prompt': q} for i, q in enumerate(qs, 1)]}
 (target / 'lesson-meta.js').write_text('window.LESSON_META = ' + json.dumps(meta2, ensure_ascii=False) + ';\n')
 cfg['units'] = [u for u in cfg['units'] if u['id'] != lid]
 cfg['units'].append({'id': lid, 'name': name, 'part': '', 'color': '#477a60', 'status': 'ready', 'folder': lid, 'blurb': 'PR 审查、工具协议与反馈循环'})
cfg['subtitle'] = '从运行机制到工具调用'
cfg['description'] = '学习 Agent 控制权、工具协议与反馈循环，独立作答并提交学习反馈。'
(SITE / 'classbook.json').write_text(json.dumps(cfg, ensure_ascii=False, indent=2) + '\n')
home = (SITE / 'home.html').read_text()
home = home.replace('当前开放第一课，预计阅读 15 分钟。完成三道思考题后，将答案和困惑提交给导师，再调整下一课。', '当前开放两课：第 01 课理解运行机制，第 02 课围绕 PR 审查学习工具协议与反馈循环。完成思考题后提交给导师评估。')
home += '<section class="prose" style="max-width:850px;margin:24px auto;padding:24px"><h2>第 02 课</h2><p>先复盘上一课，再学习 PR 审查的工具协议、反馈路径与超时处理。</p><a class="btn go" href="02/index.html">学习第二课 →</a></section>'
(SITE / 'home.html').write_text(home)
subprocess.run([sys.executable,str(SITE/'build.py')],check=True)
print('Content version:',version)

# Derive the home lesson list from the registered units.
home = (SITE / 'home.html').read_text()
home = home[:home.index('<h2>第 02 课</h2>')].rsplit('<section', 1)[0] if '<h2>第 02 课</h2>' in home else home
home = home.replace('当前开放两课：第 01 课理解运行机制，第 02 课围绕 PR 审查学习工具协议与反馈循环。', f'当前开放 {len(course["lessons"])} 课，包含运行机制、工具协议与 Node.js 模拟运行时实践。')
links = ''.join(f'<li><a href="{html.escape(u["folder"], quote=True)}/index.html">{html.escape(u["id"])} · {html.escape(u["name"])}</a></li>' for u in cfg['units'])
(SITE / 'home.html').write_text(home + '<section class="prose" style="max-width:850px;margin:24px auto;padding:24px"><h2>课程目录</h2><ol>' + links + '</ol></section>')
subprocess.run([sys.executable, str(SITE / 'build.py')], check=True)
