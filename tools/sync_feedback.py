#!/usr/bin/env python3
"""Read-only GitHub feedback importer. Never grades, posts, closes, or executes issue text."""
import argparse, datetime, hashlib, json, re, subprocess
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
REPO_RE=re.compile(r'[A-Za-z0-9][A-Za-z0-9-]*/[A-Za-z0-9_.-]+\Z')

def validate(p):
    if not isinstance(p,dict) or p.get('schema_version')!=1 or p.get('course_id')!='agent-development' or p.get('lesson_id')!='01':
        raise ValueError('Unsupported course, lesson or schema')
    if not re.fullmatch(r'[A-Za-z0-9-]{8,100}',str(p.get('submission_id',''))):raise ValueError('Invalid submission ID')
    if not re.fullmatch(r'[a-f0-9]{16}',str(p.get('content_version',''))):raise ValueError('Invalid content version')
    answers=p.get('answers')
    if not isinstance(answers,list) or len(answers)!=3:raise ValueError('Expected three answers')
    if {a.get('question_id') for a in answers if isinstance(a,dict)}!={'q1','q2','q3'}:raise ValueError('Invalid question IDs')
    for a in answers:
        if not isinstance(a.get('answer'),str) or not a['answer'].strip() or len(a['answer'])>12000:raise ValueError('Invalid answer')
        if a.get('confidence') not in ['unsure','partial','confident'] or a.get('assistance') not in ['independent','notes','solution']:raise ValueError('Invalid answer metadata')
    if not isinstance(p.get('feedback'),str) or len(p['feedback'])>12000:raise ValueError('Invalid feedback')
    return p

def api(path):
    result=subprocess.run(['gh','api',path],check=True,capture_output=True,text=True)
    return json.loads(result.stdout)

def import_record(payload,origin,out):
    p=validate(payload)
    identity=hashlib.sha256(json.dumps(p,sort_keys=True,ensure_ascii=False).encode()).hexdigest()
    dest=out/(p['submission_id']+'.json');out.mkdir(parents=True,exist_ok=True)
    if dest.exists():
        old=json.loads(dest.read_text())
        if old['payload_sha256']!=identity:raise ValueError('Submission ID reused with modified content; create a new submission instead')
        print('Already imported:',dest.name);return
    record={'status':'pending_review','imported_at':datetime.datetime.now(datetime.timezone.utc).isoformat(),'origin':origin,'payload_sha256':identity,'payload':p}
    # Exclusive creation avoids overwriting simultaneous imports.
    with dest.open('x') as f:json.dump(record,f,ensure_ascii=False,indent=2);f.write('\n')
    print('Imported for review:',dest)

def main():
    ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('--repo');ap.add_argument('--author',default='Eanam');ap.add_argument('--file',type=Path);ap.add_argument('--issue',type=int,help='Provenance for a manually downloaded attachment');ap.add_argument('--output',type=Path,default=ROOT/'feedback/inbox');a=ap.parse_args()
    if a.repo and not REPO_RE.fullmatch(a.repo):ap.error('Expected owner/repo')
    if a.file:
        import_record(json.loads(a.file.read_text()),{'type':'manual-file','file':a.file.name,'repo':a.repo,'issue':a.issue,'author_verified':False},a.output);return
    if not a.repo:ap.error('--repo is required unless --file is used')
    errors=0;page=1
    while True:
        issues=api(f'repos/{a.repo}/issues?state=all&per_page=100&page={page}')
        for issue in issues:
            body=issue.get('body') or ''
            if 'pull_request' in issue or issue['user']['login'].lower()!=a.author.lower():continue
            if '<!-- bloom-feedback:attachment:v1 -->' in body:
                print(f'Attachment requires manual download and --file import: {issue["html_url"]}');continue
            if not body.startswith('<!-- bloom-feedback:v1 -->'):continue
            try:
                matches=re.findall(r'^```json\s*\n(.*?)\n```\s*$',body,re.M|re.S)
                if len(matches)!=1:raise ValueError('Expected exactly one JSON payload')
                import_record(json.loads(matches[0]),{'type':'github-issue','repo':a.repo,'number':issue['number'],'url':issue['html_url'],'author':issue['user']['login'],'issue_updated_at':issue['updated_at']},a.output)
            except (ValueError,KeyError,TypeError) as exc:errors+=1;print(f'Rejected issue #{issue["number"]}: {exc}')
        if len(issues)<100:break
        page+=1
    if errors:raise SystemExit(1)
if __name__=='__main__':main()
