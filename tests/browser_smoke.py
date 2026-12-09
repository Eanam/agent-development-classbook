"""Run with Playwright/Chromium installed; no live Issue is created."""
from pathlib import Path
import functools,http.server,json,re,threading,urllib.parse
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1]
handler=functools.partial(http.server.SimpleHTTPRequestHandler,directory=str(ROOT/'classbook'))
server=http.server.ThreadingHTTPServer(('127.0.0.1',0),handler);threading.Thread(target=server.serve_forever,daemon=True).start()
base=f'http://127.0.0.1:{server.server_port}/'
try:
 with sync_playwright() as p:
  browser=p.chromium.launch();page=browser.new_page(viewport={'width':1440,'height':1000});errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
  page.goto(base);page.get_by_role('link',name='开始第一课 →').click();page.wait_for_timeout(300)
  page.evaluate("location.hash='#s3'");page.wait_for_timeout(300)
  assert page.locator('.trace-panel').inner_text().strip()
  page.screenshot(path='/tmp/agent-course-desktop.png',full_page=True)
  page.evaluate("location.hash='#s6'");page.wait_for_timeout(300)
  for i in range(1,4):page.locator(f'#answer-{i}').fill('测试答案：控制权与工具反馈 ` ``` <script>，不是实际学习记录。')
  page.locator('#feedback-text').fill('测试反馈');page.reload();page.wait_for_timeout(300)
  assert page.locator('#answer-1').input_value().startswith('测试答案')
  page.get_by_role('button',name='生成反馈 Issue').click()
  href=page.locator('#issue-link').get_attribute('href');assert href.startswith('https://github.com/Eanam/agent-development-classbook/issues/new?')
  body=urllib.parse.parse_qs(urllib.parse.urlparse(href).query)['body'][0]
  payload=json.loads(re.search(r'```json\n(.*?)\n```',body,re.S).group(1));assert payload['answers'][0]['answer'].endswith('不是实际学习记录。')
  import importlib.util
  spec=importlib.util.spec_from_file_location('sync',ROOT/'tools/sync_feedback.py');sync=importlib.util.module_from_spec(spec);spec.loader.exec_module(sync);sync.validate(payload)
  first_id=payload['submission_id'];page.get_by_role('button',name='生成反馈 Issue').click();assert first_id in page.locator('#issue-link').get_attribute('href')
  with page.expect_download() as d:page.locator('#download-feedback').click()
  exported=json.loads(Path(d.value.path()).read_text());assert exported['submission_id']==first_id
  page.locator('#answer-1').fill('长答案测试'*2000)
  with page.expect_download():page.get_by_role('button',name='生成反馈 Issue').click()
  body=urllib.parse.parse_qs(urllib.parse.urlparse(page.locator('#issue-link').get_attribute('href')).query)['body'][0];assert 'attachment:v1' in body
  page.set_viewport_size({'width':380,'height':850});page.wait_for_timeout(200)
  assert page.evaluate('document.documentElement.scrollWidth <= innerWidth+1'), 'Horizontal overflow'
  page.screenshot(path='/tmp/agent-course-mobile.png',full_page=True)
  assert not errors,errors
  browser.close();print('PASS: trace, draft restore, JSON roundtrip, stable ID, long-answer fallback, 380px layout, no JS errors')
finally:server.shutdown()
