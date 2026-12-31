import sys,tempfile,subprocess,json
from pathlib import Path
init=Path(__file__).resolve().with_name('init.py')
with tempfile.TemporaryDirectory() as d:
 p=Path(d)/'中文 project'
 p.mkdir()
 def run(*a,fail=False):
  r=subprocess.run([sys.executable,'-B','-X','utf8',*a],capture_output=True)
  assert bool(r.returncode)==fail,(a,r.stdout,r.stderr)
  return r.stdout.decode()
 run(init,p,'--dry-run')
 assert not list(p.iterdir())
 run(init,p)
 run(init,p)
 assert (p/'AGENTS.md').read_text('utf8').count('<!--')==1
 q=Path(d)/'existing';q.mkdir()
 ag=q/'AGENTS.md';ag.write_bytes(b'preserve\r\n')
 run(init,q)
 assert ag.read_bytes().startswith(b'preserve\r\n')
 base=q/'.project';m=base/'manage.py';s=base/'state.json'
 data=json.loads(s.read_bytes())
 def save():s.write_text(json.dumps(data),'utf8')
 row=dict(id='T1',kind='task',title='demo',status='active',next='test')
 data.update(items=[row],focus='T1');save()
 run(m,'health',fail=True);run(m,'sync');run(m,'health')
 assert 'demo' in run(m,'resume') and 'demo' in run(m,'search','Demo')
 run(m,'checkpoint','save')
 assert json.loads(next((base/'history').glob('*')).read_bytes())['state']==data
 data['items'].append(row);save();run(m,'sync',fail=True)
 data['items'].pop();data['focus']='';row.update(status='accepted',evidence='test');save();run(m,'sync',fail=True)
 row.update(feedback='confirmed');save();run(m,'sync');run(m,'health')
 b=base/'STATUS.md';b.write_text('manual','utf8');run(m,'sync',fail=True)
 assert b.read_text()=='manual'
 r=Path(d)/'conflict';(r/'.project').mkdir(parents=True);run(init,r,fail=True)
 assert not (r/'AGENTS.md').exists()
 import hashlib
 def patch(rows,actor='a',fail=False,rev=None):
  file=Path(d)/'patch.json'
  file.write_text(json.dumps(dict(items=rows)),encoding='utf8')
  run(m,'apply',file,'--actor',actor,'--rev',rev or hashlib.sha256(s.read_bytes()).hexdigest(),fail=fail)
 base=p/'.project';m=base/'manage.py';s=base/'state.json'
 first=hashlib.sha256(s.read_bytes()).hexdigest()
 task=dict(id='A',title='input',kind='task',status='active',scope=['src'],next='try')
 patch([task])
 patch([dict(id='A',title='take')],'b',True)
 patch([dict(task,id='B',scope=['src/a'])],'b',True)
 patch([dict(task,id='B',scope=['docs'])],'b',True,first)
 patch([dict(task,id='B',scope=['docs'])],'b')
 patch([dict(id='A',depends=['A'])],fail=True)
 patch([dict(id='A',status='done',evidence='test')])
 assert 'input' in run(m,'archive')
 patch([dict(id='A',title='edit')],fail=True)
 run(m,'health')
 print('PASS')