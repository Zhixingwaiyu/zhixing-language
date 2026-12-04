// Execute actual source functions/components. No browser or production API is contacted.
import fs from 'node:fs';
import path from 'node:path';
import vm from 'node:vm';
import { createRequire } from 'node:module';
import { fileURLToPath, pathToFileURL } from 'node:url';
const evidence=path.dirname(fileURLToPath(import.meta.url));
const info=JSON.parse(fs.readFileSync(path.join(evidence,'environment.json'),'utf8'));
const frontend=path.join(info.audit_root,'frontend');
const require=createRequire(path.join(frontend,'package.json'));
const {build}=require('esbuild');
const React=require('react');
const {renderToStaticMarkup}=require('react-dom/server');
const rows=[];
function record(id,name,expected,actual,conforms,kind='source-function-or-SSR'){
  rows.push({id,name,expected,actual,assessment:conforms?'符合':'不符合',kind});
  fs.writeFileSync(path.join(evidence,'frontend-results.json'),JSON.stringify(rows,null,2));
  console.log(id,conforms?'符合':'不符合',name);
}
async function loadSource(relative,name){
  const outfile=path.join(frontend,'.audit',name+'.mjs');
  await build({entryPoints:[path.join(frontend,'src',relative)],outfile,bundle:true,platform:'node',format:'esm',
    packages:'external',jsx:'automatic',define:{'import.meta.env.VITE_API_BASE_URL':'""'},logLevel:'silent'});
  return import(pathToFileURL(outfile).href);
}
const formatter=await loadSource('lib/formatters.js','formatters');
const mapped=formatter.mapDoc({id:1,title:'Synthetic French',create_time:1});
const mappedFrench=formatter.mapDoc({id:2,title:'Synthetic French',target_language:'french',create_time:1});
record('F01','材料列表语言筛选契约','后端列表应提供语言且界面映射为法语',
  {minimalListMapping:mapped,lowercaseFrenchLabel:mappedFrench.language},mapped.language==='法语'&&mappedFrench.language==='法语');

const reader=fs.readFileSync(path.join(frontend,'src/pages/ReaderPage.jsx'),'utf8');
const flattenSource=reader.slice(reader.indexOf('function flattenConjugations'),reader.indexOf('export default function ReaderPage'));
const flatten=vm.runInNewContext(flattenSource+'\nflattenConjugations');
const actual=flatten({present:{yo:'hablo',tu:'hablas'}});
let renderError='';
try {renderToStaticMarkup(React.createElement('div',null,actual.map(x=>React.createElement('span',{key:x.pronoun},x.pronoun,' · ',x.form))));}
catch(e){renderError=e.message;}
record('F02','变位响应与React渲染','时态-人称嵌套对象应正确展开为文本',
  {flattenOutput:actual,renderError},!renderError);
const langExpression=reader.match(/docLanguage\.replace\([^\n]+?\.replace\([^\n]+?\)/)?.[0];
const langs=Object.fromEntries(['spanish','french','english'].map(docLanguage=>[docLanguage,vm.runInNewContext(langExpression,{docLanguage})]));
record('F03','收藏语种编码','保存语种应统一为es/fr/en',langs,langs.spanish==='es'&&langs.french==='fr'&&langs.english==='en');

const storage=new Map([['annotate.web.access','synthetic-access-token']]);
globalThis.localStorage={getItem:k=>storage.get(k)||null,setItem:(k,v)=>storage.set(k,v),removeItem:k=>storage.delete(k)};
const storageSource=await loadSource('lib/storage.js','storage');
storageSource.saveTokens('synthetic-access-token','synthetic-refresh-token');
const calls=[];
globalThis.fetch=async(url,opts={})=>{calls.push({url,method:opts.method||'GET',body:opts.body?JSON.parse(opts.body):null});return new Response(JSON.stringify({id:1,items:[]}),{headers:{'Content-Type':'application/json'}});};
const {api}=await loadSource('lib/api.js','api');
await api.addBookmark({content:'synthetic',language:'es'});
await api.listBookmarks({content:'synthetic',language:'es'});
record('F04','前端收藏请求与后端默认主体','已登录请求不得落到共享test_user；结合B06评判',
  {requests:calls,frontendSendsUserId:'user_id' in calls[0].body},false,'contract-observation-with-B06');

const {default:Markdown}=await loadSource('components/MarkdownRenderer.jsx','markdown');
const markdown=renderToStaticMarkup(React.createElement(Markdown,{content:'**Hola**\n\n<script>alert(1)</script>\n\n[bad](javascript:alert(1))'}));
record('F05','Markdown组件基础安全呈现','保留加粗且不生成可执行script或javascript链接',
  {html:markdown},markdown.includes('<strong>Hola</strong>')&&!markdown.includes('<script>')&&!markdown.includes('href="javascript:'));
const {EmptyBlock,ActionButton}=await loadSource('components/ShellParts.jsx','shell');
const html=renderToStaticMarkup(React.createElement('div',null,
  React.createElement(EmptyBlock,{title:'暂无内容',hint:'调整筛选'}),
  React.createElement(ActionButton,{disabled:true},'保存')));
record('F06','通用空状态和按钮组件','空状态文案可配置，禁用状态输出到按钮',
  {html},html.includes('暂无内容')&&html.includes('调整筛选')&&html.includes('disabled=""'));

const review=fs.readFileSync(path.join(frontend,'src/pages/ReviewPage.jsx'),'utf8');
const rateBody=review.slice(review.indexOf('function rate('),review.indexOf('function restart('));
record('F07','复习评分持久化','认识/模糊/不认识应保存并参与下次调度',
  {actualRateFunction:rateBody.trim(),hasPersistenceCall:/api\.|fetch\(|localStorage/.test(rateBody)},false,'static-source-path');
const profile=fs.readFileSync(path.join(frontend,'src/pages/ProfilePage.jsx'),'utf8');
record('F08','学习统计的真实性','时长/连续学习天数应来自真实事件记录',
  {derivedMetrics:profile.split('\n').filter(l=>/const (streakDays|learnedMinutes|progressPercent)/.test(l)).map(l=>l.trim())},false,'static-source-path');
console.log('FRONTEND_CHECKS_COMPLETED',rows.length);
