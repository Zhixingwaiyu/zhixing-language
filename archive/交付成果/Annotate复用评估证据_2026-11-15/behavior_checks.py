"""Exercise ORIGINAL routes and services using synthetic users/data. All HTTP is blocked.
Run with the audit venv after installing the project's supplied spaCy wheels.
No production application code, credentials or databases are modified or loaded.
"""
from pathlib import Path
import json, os, sys, tempfile, unicodedata, io, importlib, traceback
from unittest.mock import patch

E = Path(__file__).resolve().parent
A = Path(json.loads((E / 'environment.json').read_text(encoding='utf-8'))['audit_root'])
RUN = Path(tempfile.mkdtemp(prefix='behavior-', dir=A))
os.chdir(RUN)
os.environ.update(DATABASE_URL='sqlite:///' + (RUN / 'synthetic.sqlite').as_posix(),
                  UPLOAD_FOLDER=str(RUN / 'uploads'), SECRET_KEY='audit-only-synthetic-secret-at-least-32-characters',
                  HUANYUAN_API_KEY='', LLM_BASE_URL='http://outbound-disabled.invalid')
sys.path.insert(0, str(A / 'backend'))
import requests
def deny_network(*args, **kwargs):
    raise RuntimeError('AUDIT_OUTBOUND_HTTP_DISABLED')
requests.sessions.Session.request = deny_network

from app import create_app
from app.extension import db
from app.models.database_model import Document
from app.models.bookmark import Bookmark
from app.routes import files
from app.routes import chat_routes, word
from app.services import study_generator as study, llm_client, chat_service
from app.services.dictionary import DictionaryService
from app.services.conjugation import ConjugationEngine
from app.services.word_service import WordLookupService
from app.utils import text_analyzer as analyzer, text_cleaner as cleaner
from app.models.user import User

app = create_app()
app.config['TESTING'] = True
client = app.test_client()
results = []
def record(id, name, expected, actual, conforms, kind='runtime'):
    row = dict(id=id, name=name, expected=expected, actual=actual,
               assessment='符合' if conforms else '不符合', kind=kind)
    results.append(row)
    (E / 'behavior-results.json').write_text(json.dumps(results, ensure_ascii=False, indent=2), encoding='utf-8')
    print(id, row['assessment'], name)

def credentials(name):
    r = client.post('/api/auth/register', json={'username':name, 'email':name+'@example.invalid', 'password':'AuditPass_4839'})
    login = client.post('/api/auth/login', json={'username_or_email':name, 'password':'AuditPass_4839'})
    return r, login.get_json(), {'Authorization':'Bearer '+login.get_json()['access_token']}

reg_a, login_a, ha = credentials('audit_alice')
reg_b, login_b, hb = credentials('audit_bob')
record('B01', '受邀注册边界', '缺少邀请的注册应拒绝', {'alice':reg_a.status_code,'bob':reg_b.status_code}, reg_a.status_code in [400,403,422])
record('B02', '材料列表需要登录', '未认证应返回401', client.get('/api/list').status_code, client.get('/api/list').status_code==401)

es_text = 'Hola, niño. 😀 ¡Qué día!\nLa casa es pequeña.'
fr_text = "L’élève parle-t-il français ? 😀\nC'est une école."
upload = client.post('/api/upload', headers=ha, data={'raw_text':es_text,'target_language':'es','title':'Synthetic Spanish'})
doc_id = upload.get_json()['id']
doc = client.get(f'/api/query/{doc_id}', headers=ha).get_json()
fr_upload = client.post('/api/upload', headers=ha, data={'raw_text':fr_text,'target_language':'fr','title':'Synthetic French'})
fr_id = fr_upload.get_json()['id']
record('B03', '双语文本导入与本人读取', '返回持久化文档和非空句词结构',
       {'es_status':upload.status_code,'fr_status':fr_upload.status_code,'es_sentences':len(doc['sentences']),
        'fr_sentences':len(fr_upload.get_json().get('sentences',[]))},
       upload.status_code==200 and fr_upload.status_code==200 and bool(doc['sentences']) and bool(fr_upload.get_json().get('sentences')))
cross = client.get(f'/api/query/{doc_id}', headers=hb)
record('B04', '材料详情跨账号读取', '另一账号应403或404', cross.status_code, cross.status_code in [403,404])

tok = next(t for s in doc['sentences'] for t in s['tokens'] if t['text']=='niño')
payload = {'doc_id':doc_id,'token_id':tok['token_id'],'language':'spanish'}
anon_word = client.post('/api/word/lookup',json=payload)
bob_word = client.post('/api/word/lookup',json=payload,headers=hb)
record('B05', '点词接口的对象授权', '匿名及其他用户不能获取私人材料词句',
       {'anonymous':anon_word.status_code,'other_user':bob_word.status_code,
        'sentence_returned':anon_word.get_json().get('basic',{}).get('sentence')},
       anon_word.status_code in [401,403,404] and bob_word.status_code in [403,404])

# Same payload shape as the supplied frontend, which omits user_id.
bm = client.post('/api/chat/bookmark',headers=ha,json={'content':'AUDIT_PRIVATE_A','note':'alice only','language':'es','doc_id':doc_id})
bm_id = bm.get_json()['id']
bob_list = client.get('/api/chat/bookmark',headers=hb).get_json()
anon_list = client.get('/api/chat/bookmark').get_json()
other_update = client.put(f'/api/chat/bookmark/{bm_id}/note',headers=hb,json={'note':'changed by bob'})
record('B06', '收藏笔记身份隔离', '其他账号和匿名请求不可读取或修改A的记录',
       {'other_user_reads':any(x['id']==bm_id for x in bob_list['items']),
        'anonymous_reads':any(x['id']==bm_id for x in anon_list['items']),
        'other_user_update_status':other_update.status_code,'stored_user':bob_list['items'][0]['user_id']},
       not any(x['id']==bm_id for x in bob_list['items']) and other_update.status_code in [403,404])

new_app = create_app()
with new_app.test_client() as restarted:
    loaded = restarted.get('/api/chat/bookmark').get_json()
    re_doc = restarted.get(f'/api/query/{doc_id}',headers=ha)
record('B07', '重建应用后材料与笔记保存', '数据在新应用实例可找回；只验证保存不代表授权合格',
       {'document_status':re_doc.status_code,'bookmark_survives':any(x['id']==bm_id for x in loaded['items'])},
       re_doc.status_code==200 and any(x['id']==bm_id for x in loaded['items']))

for content in ['AUDIT_NOTE_FIRST','AUDIT_NOTE_SECOND']:
    client.post('/api/chat/bookmark',headers=ha,json={'content':content,'language':'span','note':content})
filtered = client.get('/api/chat/bookmark?language=span&content=AUDIT_NOTE_FIRST').get_json()
record('B08', '阅读页按词找笔记', 'content过滤只返回所选词；否则页面取首项会改错笔记',
       [x['content'] for x in filtered['items']], all(x['content']=='AUDIT_NOTE_FIRST' for x in filtered['items']))

class FakeLLM:
    def generate_with_history(self,*args,**kwargs): return 'SYNTHETIC_REPLY'
    def generate(self,*args,**kwargs): return 'SYNTHETIC_REPLY'
with patch.object(llm_client,'get_llm_client',return_value=FakeLLM()):
    chat = client.post('/api/chat/send/sync',headers=ha,json={'message':'AUDIT_PRIVATE_CHAT','language':'es'})
sid = chat.get_json()['session_id']
anonymous_history = client.get('/api/chat/history/'+sid)
record('B09','会话历史的主体校验','匿名请求不能读取会话',
       {'status':anonymous_history.status_code,'history_count':len(anonymous_history.get_json().get('history',[]))},
       anonymous_history.status_code in [401,403,404])
old_svc = chat_service.get_chat_service()
with patch.object(chat_service.ChatService,'_start_cleanup_thread',return_value=None):
    fresh_svc = chat_service.ChatService()
record('B10','会话重启保存','原会话须持久找回',
       {'old_instance_messages':len(old_svc.get_history(sid)),'fresh_instance_messages':len(fresh_svc.get_history(sid))},
       bool(fresh_svc.get_history(sid)))

# Actual HTTP client error handling, with the external HTTP call replaced by a timeout.
mock_llm = llm_client.LLMClient(api_key='synthetic-not-a-real-key')
with patch.object(llm_client,'get_llm_client',return_value=mock_llm), patch.object(requests,'post',side_effect=requests.Timeout('synthetic timeout')):
    timeout_chat = client.post('/api/chat/send/sync',headers=ha,json={'message':'timeout synthetic','language':'es'})
    timeout_deep = client.post('/api/word/deep',headers=ha,json=payload)
record('B11','AI超时状态','外部失败不能作为200正常回答或空解释成功',
       {'chat_status':timeout_chat.status_code,'chat_body':timeout_chat.get_json(),
        'deep_status':timeout_deep.status_code,'deep_body':timeout_deep.get_json()},
       timeout_chat.status_code>=400 and timeout_deep.status_code>=400)

duplicate_ids=[]
for i in range(2):
    r=client.post('/api/upload',headers={**ha,'Idempotency-Key':'audit-identical-key'},data={'raw_text':'Texto repetido.','target_language':'es'})
    duplicate_ids.append(r.get_json()['id'])
record('B12','导入请求幂等','同主体同键同负载返回同一个对象',duplicate_ids,duplicate_ids[0]==duplicate_ids[1])

client.post('/api/auth/logout',headers=ha)
after_logout=client.get('/api/list',headers=ha)
record('B13','退出后的会话撤销','退出后原凭证不再访问私人数据',after_logout.status_code,after_logout.status_code==401)

with patch.object(files,'fetch_and_extract_text_from_url',side_effect=requests.Timeout('synthetic URL timeout')):
    failed_url=client.post('/api/upload',headers=ha,data={'url':'https://example.invalid/synthetic','target_language':'es'})
record('B14','网页超时返回','失败不得报成功',{'status':failed_url.status_code,'body':failed_url.get_json()},failed_url.status_code>=400)

class WebResponse:
    text='<html><main>Contenido sintético</main></html>'
    encoding='utf-8'
    def raise_for_status(self): pass
with patch.object(requests,'get',return_value=WebResponse()) as fetch:
    private_target=cleaner.fetch_and_extract_text_from_url('http://127.0.0.1/synthetic-only')
    forwarded=fetch.call_args.args[0]
record('B15','网页地址策略','私网目标应在实际请求前拒绝',
       {'mocked_http_target':forwarded,'text':private_target,'real_network':False},not fetch.called)

with app.app_context():
    before_fail=Document.query.count()
with patch.object(db.session,'commit',side_effect=RuntimeError('SYNTHETIC_COMMIT_FAILURE')):
    failed_save=client.post('/api/upload',headers=ha,data={'raw_text':'Texto para fallo.','target_language':'es'})
with app.app_context():
    after_fail=Document.query.count()
record('B16','数据库写入失败','应失败且不留下成功文档',
       {'status':failed_save.status_code,'before':before_fail,'after':after_fail,'body':failed_save.get_json()},
       failed_save.status_code>=400 and before_fail==after_fail)

# Source language / model fallback: do not download or mutate models.
analyzer._spacy_models.clear()
real_load=analyzer.spacy.load
calls=[]
def missing_french(name):
    calls.append(name)
    if name=='fr_core_news_sm': raise OSError('synthetic missing French model')
    return real_load(name)
with patch.object(analyzer.spacy,'load',side_effect=missing_french):
    fallback=analyzer.get_spacy_model('fr')
record('B17','法语模型缺失时的行为','应停用法语分析，不能换成西语',
       {'load_attempts':calls,'returned_language':getattr(fallback,'lang',None)}, fallback is None)
analyzer._spacy_models.clear()
unknown=analyzer.get_spacy_model('zz-invalid')
record('B18','未知语种','应明确拒绝或无结果',{'returned_language':getattr(unknown,'lang',None)},unknown is None)
analyzer._spacy_models.clear()

unicode_cases={
    'es':'😀 ¡Qué niño! cafe\u0301, mañana.',
    'fr':"😀 L’élève parle-t-il ? e\u0301cole."
}
unicode_actual={}
for lang,text in unicode_cases.items():
    sents=analyzer.analyze_text(text,1,lang)
    tokens=[t for s in sents for t in s['tokens']]
    unicode_actual[lang]={'tokens':len(tokens),'slices_match':all(text[t['start_char']:t['end_char']]==t['text'] for t in tokens),
                          'contains_decomposed_input':text!=unicodedata.normalize('NFC',text),
                          'cleaner_outputs_nfc':unicodedata.is_normalized('NFC',cleaner.clean_text(text))}
record('B19','单段Unicode位置','码点半开区间切片等于token原词',unicode_actual,all(v['slices_match'] and v['tokens'] for v in unicode_actual.values()))
record('B20','规范文本NFC','输入组合字符应归一化为NFC',unicode_actual,all(v['cleaner_outputs_nfc'] for v in unicode_actual.values()))

material=study.generate_study_materials('Hola.\nBonjour.','es')
starts=[s['start_char'] for s in material['sentences']]
with app.app_context():
    lookup=WordLookupService(material['sentences'],'es')
    first=lookup.lookup_by_position(0)
record('B21','多段位置坐标','全文位置不应在每段重置且char_pos能唯一定位首段',
       {'sentence_starts':starts,'position_zero_word':first['token']['text'] if first else None},starts==[0,6] and first['token']['text']=='Hola')

dictionary=DictionaryService(str(A/'backend/config/dictionaries'))
dict_actual={lang:dictionary.lookup_local_only(word,lang) for lang,word in [('es','hablar'),('fr','parler')]}
lemma=dictionary.lookup_local_only('hablamos','es','hablar')
record('B22','本地双语查词与lemma候选','西法均可本地命中，lemma查询可复用',
       {'samples':dict_actual,'lemma_matches':lemma==dict_actual['es']}, all(dict_actual.values()) and lemma==dict_actual['es'])
conj=ConjugationEngine()
correct_regular={'es':conj.get_core_conjugations('hablar','es')['present']['yo'],
                 'fr':conj.get_core_conjugations('parler','fr')['present']['je']}
record('B23','规则动词样本','hablar=hablo，parler=parle（仅两个样本）',correct_regular,correct_regular=={'es':'hablo','fr':'parle'})
irregular={'es_pensar':conj.get_core_conjugations('pensar','es'),'fr_aller':conj.get_core_conjugations('aller','fr')}
record('B24','规则引擎不能冒充完整变位词典','不规则pensar/aller应正确或明确未知',irregular,
       irregular['es_pensar'].get('present',{}).get('yo')=='pienso' and irregular['fr_aller'].get('present',{}).get('je')=='vais')

with patch.object(study,'analyze_text',return_value=[]):
    empty_structure=client.post('/api/upload',headers=ha,data={'raw_text':'Texto válido sin analizador.','target_language':'es'})
record('B25','分析器无结果时导入状态','分析失败应有明确失败状态',
       {'status':empty_structure.status_code,'sentences':empty_structure.get_json().get('sentences')}, empty_structure.status_code>=400)

from PIL import Image
png=io.BytesIO(); Image.new('RGB',(4,4),'white').save(png,format='PNG'); png.seek(0)
with patch.object(study,'get_llm_client',return_value=type('EmptyVision',(),{'generate':lambda *a,**k:''})()):
    empty_ocr=client.post('/api/upload',headers=ha,data={'file':(png,'synthetic.png'),'target_language':'es'},content_type='multipart/form-data')
record('B26','视觉识别无输出时导入状态','所有页失败不应成功落库',
       {'status':empty_ocr.status_code,'body':empty_ocr.get_json()},empty_ocr.status_code>=400)

tts_response=client.post('/api/tts',json={'text':'Hola','language':'es'})
record('B27','声明依赖下TTS接口','声明支持的语音路由应存在',tts_response.status_code,tts_response.status_code!=404)

# Delete must not leave an authorization-bypassing material cache.
deleted=client.delete(f'/api/delete/{doc_id}',headers=ha)
lookup_after_delete=client.post('/api/word/lookup',json=payload)
record('B28','删除后的缓存读取','删除后不可从点词缓存继续取回正文',
       {'delete_status':deleted.status_code,'lookup_status':lookup_after_delete.status_code,
        'sentence':lookup_after_delete.get_json().get('basic',{}).get('sentence')},lookup_after_delete.status_code in [401,403,404])

with app.app_context():
    models=sorted(db.metadata.tables.keys())
    row=Document.query.get(fr_id)
    stored_fields={c.name for c in Document.__table__.columns}
record('B29','持久来源与原文版本','需保留原件/规范正文/版本及来源关联',
       {'tables':models,'document_fields':sorted(stored_fields),'raw_text_in_blocks':any('raw_text' in b for b in row.material.get('blocks',[]))},
       {'raw_text','version'}.issubset(stored_fields),kind='runtime-schema')

# Supplied page sends content filter, but server ignores it; supplied levels are metadata only.
with patch.object(requests,'get',return_value=WebResponse()):
    url_import=client.post('/api/upload',headers=ha,data={'url':'https://example.invalid/source','target_language':'es'})
url_doc=client.get('/api/query/'+str(url_import.get_json()['id']),headers=ha).get_json()
record('B30','网页来源保存','原始URL应持久可追溯',{'filename':url_doc['filename'],'original_url':url_doc['original_url']},url_doc['original_url']=='https://example.invalid/source')

print('AUDIT_CHECKS_COMPLETED',len(results))
