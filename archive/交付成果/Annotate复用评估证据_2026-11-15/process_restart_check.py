"""Two separate Python processes, one synthetic database, no external HTTP."""
from pathlib import Path
import json, os, subprocess, sys, tempfile

E = Path(__file__).resolve().parent
A = Path(json.loads((E / 'environment.json').read_text(encoding='utf-8'))['audit_root'])

if len(sys.argv) == 1:
    run = Path(tempfile.mkdtemp(prefix='restart-', dir=A))
    logs = []
    for stage in ['write', 'read']:
        result = subprocess.run([sys.executable, str(Path(__file__).resolve()), stage, str(run)], capture_output=True, text=True, encoding='utf-8', errors='replace', env={**os.environ, 'PYTHONIOENCODING':'utf-8'})
        logs.append(f'PROCESS {stage}: returncode={result.returncode}\n{result.stdout}\n{result.stderr}')
        if result.returncode:
            (E / 'process-restart.log').write_text('\n'.join(logs), encoding='utf-8')
            raise SystemExit(result.returncode)
    (E / 'process-restart.log').write_text('\n'.join(logs), encoding='utf-8')
    result = json.loads((run / 'result.json').read_text(encoding='utf-8'))
    (E / 'process-restart-results.json').write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding='utf-8')
    print(json.dumps(result, ensure_ascii=False))
    raise SystemExit(0)

stage, run = sys.argv[1], Path(sys.argv[2])
os.chdir(run)
os.environ.update(DATABASE_URL='sqlite:///' + (run / 'synthetic.sqlite').as_posix(), UPLOAD_FOLDER=str(run / 'uploads'), SECRET_KEY='audit-only-synthetic-secret-at-least-32-characters', HUANYUAN_API_KEY='', LLM_BASE_URL='http://outbound-disabled.invalid')
sys.path.insert(0, str(A / 'backend'))
import requests
def deny_network(*a, **kw):
    raise RuntimeError('AUDIT_OUTBOUND_HTTP_DISABLED')
requests.sessions.Session.request = deny_network
from unittest.mock import patch
from app import create_app
from app.services import llm_client
app = create_app()
client = app.test_client()
if stage == 'write':
    reg = client.post('/api/auth/register', json={'username':'restart_synthetic','email':'restart@example.invalid','password':'AuditPass_4839'})
    assert reg.status_code == 201
    login = client.post('/api/auth/login', json={'username_or_email':'restart_synthetic','password':'AuditPass_4839'}).get_json()
    headers = {'Authorization':'Bearer '+login['access_token']}
    material = client.post('/api/upload', headers=headers, data={'raw_text':'Hola, mundo.','target_language':'es','title':'RESTART_SYNTHETIC'}).get_json()
    bookmark = client.post('/api/chat/bookmark', headers=headers, json={'content':'RESTART_NOTE','note':'synthetic note','doc_id':material['id'],'language':'es'}).get_json()
    class FakeLLM:
        def generate_with_history(self, *a, **kw):
            return 'SYNTHETIC_REPLY'
    with patch.object(llm_client, 'get_llm_client', return_value=FakeLLM()):
        chat = client.post('/api/chat/send/sync', headers=headers, json={'message':'synthetic restart message','language':'es'}).get_json()
    history = client.get('/api/chat/history/'+chat['session_id']).get_json()['history']
    assert len(history) == 2
    (run / 'state.json').write_text(json.dumps({'headers':headers,'doc_id':material['id'],'bookmark_id':bookmark['id'],'session_id':chat['session_id'],'writer_pid':os.getpid(),'history_before':len(history)}), encoding='utf-8')
    print('SYNTHETIC_WRITE_COMPLETED')
else:
    state = json.loads((run / 'state.json').read_text(encoding='utf-8'))
    material = client.get(f"/api/query/{state['doc_id']}", headers=state['headers'])
    bookmarks = client.get('/api/chat/bookmark', headers=state['headers']).get_json()['items']
    history = client.get('/api/chat/history/'+state['session_id']).get_json()['history']
    rows = [
        {'id':'R01','name':'独立进程重启后材料找回','assessment':'符合' if material.status_code==200 else '不符合','actual':{'status':material.status_code}},
        {'id':'R02','name':'独立进程重启后笔记找回','assessment':'符合' if any(x['id']==state['bookmark_id'] and x['note']=='synthetic note' for x in bookmarks) else '不符合','actual':{'matching_note':any(x['id']==state['bookmark_id'] and x['note']=='synthetic note' for x in bookmarks)}},
        {'id':'R03','name':'独立进程重启后会话找回','assessment':'符合' if len(history)==state['history_before'] else '不符合','actual':{'before':state['history_before'],'after':len(history)}}]
    (run / 'result.json').write_text(json.dumps({'writer_pid':state['writer_pid'],'reader_pid':os.getpid(),'same_database':True,'method':'two sequential independent Python processes; normal exit; original Flask routes via test client; no HTTP server or forced termination','checks':rows}, ensure_ascii=False, indent=2), encoding='utf-8')
    print('SYNTHETIC_READ_COMPLETED')
