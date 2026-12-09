"""Offline regression tests for the feedback trust and deduplication boundary."""
import copy, importlib.util, json, tempfile, unittest
from pathlib import Path
from unittest.mock import patch
spec=importlib.util.spec_from_file_location('sync',Path(__file__).resolve().parents[1]/'tools/sync_feedback.py');sync=importlib.util.module_from_spec(spec);spec.loader.exec_module(sync)
def payload():
    return {'schema_version':1,'course_id':'agent-development','lesson_id':'01','content_version':'a'*16,'submission_id':'test-submission-123','answers':[{'question_id':f'q{i}','answer':'用于测试的答案，不是用户作答','confidence':'unsure','assistance':'independent'} for i in range(1,4)],'feedback':''}
class FeedbackTests(unittest.TestCase):
    def test_dedup_and_modified_rejection(self):
        with tempfile.TemporaryDirectory() as d:
            p=payload();sync.import_record(p,{},Path(d));sync.import_record(p,{},Path(d));self.assertEqual(len(list(Path(d).iterdir())),1)
            p['feedback']='changed'
            with self.assertRaises(ValueError):sync.import_record(p,{},Path(d))
    def test_invalid_schema_answers_and_id(self):
        for mutate in [lambda p:p.update(course_id='other'),lambda p:p.update(submission_id='../escape'),lambda p:p['answers'][0].update(answer=''),lambda p:p['answers'][0].update(question_id='q3'),lambda p:p['answers'][0].update(assistance='fake')]:
            p=payload();mutate(p)
            with self.assertRaises(ValueError):sync.validate(p)
    def test_github_author_filter_and_pr_filter(self):
        p=payload();body='<!-- bloom-feedback:v1 -->\n\n```json\n'+json.dumps(p)+'\n```\n'
        base={'body':body,'user':{'login':'Eanam'},'html_url':'https://github.com/example/course/issues/1','number':1,'updated_at':'2026-12-09T00:00:00Z'}
        foreign=copy.deepcopy(base);foreign['user']['login']='someone-else';foreign['number']=2
        pr={**base,'pull_request':{},'number':3}
        with tempfile.TemporaryDirectory() as d,patch.object(sync,'api',return_value=[foreign,pr,base]),patch('sys.argv',['sync','--repo','example/course','--output',d]):
            sync.main();records=list(Path(d).glob('*.json'));self.assertEqual(len(records),1);self.assertEqual(json.loads(records[0].read_text())['origin']['number'],1)
if __name__=='__main__':unittest.main()
