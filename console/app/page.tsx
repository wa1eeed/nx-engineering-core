"use client"
import LiveOffice from './LiveOffice'
import {ThinkingLoader} from './vendor/affectui/thinking-loader-clean'
import {useState,useEffect} from 'react'
import {LayoutDashboard,Users,ClipboardCheck,BookOpen,Flag,History,Plus,ArrowUpLeft,X,Search,RefreshCw,ChevronLeft,Building2,CheckCircle2,GitBranch,Download,Settings} from 'lucide-react'
import {roles,skills,sources,plan,flows} from './catalog.json'
const roleTitles:Record<string,string>={'technical-lead':'قائد التقنية','product-manager':'مدير المنتج','software-architect':'معماري البرمجيات','ui-ux-designer':'تجربة المستخدم','creative-director':'المدير الإبداعي','frontend-engineer':'هندسة الواجهات','backend-engineer':'هندسة الخلفية','database-engineer':'قواعد البيانات','cybersecurity-engineer':'الأمن السيبراني','devops-engineer':'تشغيل الأنظمة','qa-engineer':'ضمان الجودة','code-reviewer':'مراجعة الكود','documentation-engineer':'التوثيق الهندسي','mcp-architect':'هندسة MCP','government-integration-specialist':'الربط الحكومي','enterprise-ux':'تجربة الأنظمة','mobile-ux':'تجربة الجوال','design-system-engineer':'نظام التصميم','motion-designer':'تصميم الحركة','design-reviewer':'جودة التصميم','landing-designer':'صفحات التسويق'}
const names=roles.map(r=>roleTitles[r.id]||r.title)
const titles=['سجل الفريق','تهيئة المشاريع','فهم بنية المشروع','تغطية المعايير','سجل المراجعات','مراقبة فحوصات المركز','مراقبة المشاريع','إعادة التحقق','استلام مزودي الذكاء','التحقق من الهوية','تشغيل الوكلاء','ميزانية النماذج','اللوحة السحابية','إدارة التحديثات','مراقبة الوكلاء','تقييم الخبراء','نظام التصميم','الامتثال','المراجعة الأمنية','صلاحيات MCP','التشغيل والتعافي','تجربة IBP','التحسين المستمر','التوثيق','اعتماد الإطلاق']
const tabs=['نظرة عامة','مراقبة الوكلاء','المهام','فريق الخبراء','خطة الإطلاق','مكتبة المعرفة','سجل الأحداث','مشاريعنا','الإعدادات وربط MCP']
const icons=[LayoutDashboard,Building2,ClipboardCheck,Users,Flag,BookOpen,History,GitBranch,Settings]
const navOrder=[0,7,1,2,3,4,5,6]
const routes=['overview','office','tasks','experts','roadmap','knowledge','events','projects','settings']
const intros=['حالة المنظومة ومشاريعها وخبرائها في لمحة، وكل إجراء رئيسي من هنا.','مراقبة الوكلاء: حضور الخبراء وخطوط عملهم لحظة بلحظة من السجل.','كل مهمة مسندة لخبير، بحالتها ودليلها، قابلة للبحث والتصفية.','فريق الخبراء: تخصص كل خبير وسجله وأداؤه من عمله الفعلي.','خطة إطلاق المنظومة ومراحلها وحالة كل مرحلة.','المعايير والمهارات ومصادر التصميم التي يعمل بها الخبراء.','سجل أحداث المنظومة كاملاً بترتيبه الزمني.','كل مشاريع NX: ربط الريبو، طلب خدمة من الخبراء، ومتابعة التقدم.','موصلات MCP وصلاحياتها وتعليمات تشغيلها.']
const states:any={queued:"في الانتظار",waiting:'بانتظار المرحلة السابقة',running:"قيد التنفيذ",open:'مسندة',review:'للمراجعة',blocked:'متوقفة',done:'منجزة',Ready:'متحقق',Partial:'جزئي',Planned:'مخطط'}
const next:any={running:[],queued:[],waiting:['open','blocked'],open:['review','blocked'],review:['done','blocked','open'],blocked:['open'],done:['open']}
const role=(id:string)=>names[roles.findIndex(r=>r.id===id)]||id
const repo='https://github.com/wa1eeed/nx-engineering-core'
type Row={mode:string,provider?:string,project:string,title:string,expert:string,state:string,note:string,stamp:number,seq:number,task:string,pipeline?:string,stage?:number,flow?:string,routing?:any,managed?:boolean,request_head?:boolean,executor_name?:string,executor_id?:string,claim_until?:number,evidence?:string,brief?:string,design_policy?:any,design_review?:any,acceptance_brief?:any,acceptance_gate?:any,acceptance?:any,instruction_snapshot?:any}
const gateLabels:Record<string,string>={planned:'معايير القبول جاهزة',blocked:'الدليل ناقص أو الهدف غير مؤكد',passed:'دليل التنفيذ مقبول',passed_pre_deploy:'تم التحقق قبل النشر',awaiting_deployment_verification:'بانتظار التحقق بعد النشر',deployment_verified:'تم تسجيل تحقق ما بعد النشر'}
const learningFields=[['owner_summary','ما المقترح؟'],['why','لماذا نحتاجه؟'],['where','أين سيطبق؟'],['acceptance_effect','ماذا يحدث عند الاعتماد؟'],['evidence','الدليل']]
const learningComplete=(v:any)=>learningFields.every(([key])=>typeof v[key]==='string'&&v[key].trim())&&Boolean(v.source)
const isWorking=(r:Row,now:number)=>r.managed&&r.state==='running'&&typeof r.claim_until==='number'&&r.claim_until>now
const flowName=(v:string)=>({journey:'رحلة المستخدم',enterprise:'تصميم الأنظمة',office:'مراقبة الوكلاء',mobile:'تطبيقات الجوال',landing:'التصميم التسويقي',mcp:'تكامل MCP',release:'التشغيل والإطلاق','government-integration':'ربط حكومي',transaction:'عمليات تجارية',security:'الأمن السيبراني',database:'قواعد البيانات',documentation:'التوثيق',engineering:'التطوير الهندسي',triage:'تقييم الطلب','project-intelligence':'فهم المشروع (قراءة فقط)'} as any)[v]||v
function Desk({i,active}:{i:number,active:boolean}){
 const col=['#1baf93','#6479e0','#dc8e46','#a67bd9','#34668a','#aa647f'][i%6]
 const skin=['#e8a679','#b97451','#eac5a1','#967054','#d49a76'][i%5]
 const hair=['#252f42','#43342d','#423e47','#24272c'][i%4]
 return <svg viewBox="0 0 220 142" aria-hidden="true">
 <path d="M5 86L102 38L216 91L119 141Z" fill="#c4dfd7"/>
 <path d="M23 71v24l90 41v-22m0 22l83-41V70" fill="#4e8279"/>
 <path d="M20 74l82-41 98 39-84 46Z" fill="#fff6de" stroke="#c89d66" strokeWidth="2"/>
 <rect x="78" y="20" width="57" height="55" rx="18" fill="#23465a"/>
 <path d="M72 67 Q76 32 100 35Q130 35 132 66L113 80Z" fill={col}/>
 <circle cx="99" cy="30" r="19" fill={skin}/>
 <path d="M80 35 Q69 7 96 6 Q123 4 118 32L111 21Q99 29 86 23L84 35" fill={hair}/>
 <path d="M92 34h3m11 0h3" stroke="#293047" strokeWidth="3"/>
 <path d="M95 42q5 3 9 0" stroke="#673e35" fill="none"/>
 <path className={active?"typing-hands":""} d="M80 66l9 9m32-10l-7 10" stroke={skin} strokeWidth="9" strokeLinecap="round"/>
 <path d="M101 78l51-23v34l-51 24Z" fill="#28445b" stroke="#173346" strokeWidth="3"/>
 <path className={active?"screen-activity":""} d="M109 84l33-16m-33 22l20-10m-20 17l28-14" stroke={active?'#70f1bd':'#80a0ac'} strokeWidth="3"/>
 <path d="M42 72Q22 34 51 58Q59 28 64 61L51 75" fill="#459179"/>
 <path d="M40 66h23l-4 15H44Z" fill="#d78a59"/>
 {i%3===0?<g><path d="M153 61l19-9 18 9-18 9Z" fill="#fff" stroke="#9cacaf"/><path d="M160 61l12-6m-8 10l12-6" stroke="#6f94a0" strokeWidth="2"/></g>:i%3===1?<g><rect x="161" y="55" width="18" height="30" rx="4" fill="#2b4558"/><rect x="164" y="59" width="12" height="21" rx="2" fill="#b4dcd4"/></g>:<g><path d="M164 62l19 9-13 8-19-9Z" fill="#a4c8dc"/><path d="M158 66l15 7" stroke="#fff" strokeWidth="2"/></g>}
 {active&&<g className="desk-activity"><circle cx="151" cy="31" r="7" fill="#4ce9ad"/><circle cx="151" cy="31" r="3" fill="#fff"/></g>}
 </svg>
}
function ExpertGuide({expert}:{expert:any}){
 const [lang,Lang]=useState('ar'),[editing,Editing]=useState(false),[en,En]=useState(expert.guide),[ar,Ar]=useState(expert.guide_ar),[reason,Reason]=useState(''),[items,Items]=useState<any[]>([]),[selected,Selected]=useState<any>(null),[confirmed,Confirmed]=useState(false),[busy,Busy]=useState(false),[msg,Msg]=useState('')
 async function reload(){const r=await fetch('/api/expert-guides',{cache:'no-store'});if(!r.ok)throw Error('تعذر تحميل المقترحات');const list=await r.json();Items(list.filter((x:any)=>x.expert===expert.id));return list}
 useEffect(()=>{reload().catch(e=>Msg(e.message))},[expert.id])
 async function submit(data:any){Busy(true);Msg('');try{const r=await fetch('/api/expert-guides',{method:'POST',headers:{'Content-Type':'application/json','X-NX':'console'},body:JSON.stringify(data)});const j=await r.json();if(!r.ok)throw Error(j.error||'تعذر حفظ المقترح');await reload();Selected(j);Confirmed(false);Editing(false);Msg(j.status==='draft'?'حفظت المسودة. لا تغير تعليمات التشغيل.':j.status==='accepted-for-pr'?'تم اعتماد إعداد PR للمراجعة فقط.':'تم استبعاد المقترح.')}catch(e){Msg(e instanceof Error?e.message:'تعذر الحفظ')}finally{Busy(false)}}
 return <div className="expert-guide"><div className="guide-head"><h3>تعليمات الخبير</h3><span className="badge">v{expert.version}</span></div><div className="guide-lang" role="group" aria-label="لغة التعليمات"><button type="button" aria-pressed={lang==='ar'} onClick={()=>Lang('ar')}>العربية</button><button type="button" aria-pressed={lang==='en'} onClick={()=>Lang('en')}>English</button></div>
 {!expert.translation_current&&<p role="alert">الترجمة تحتاج مراجعة؛ تغير المصدر الإنجليزي.</p>}
 <h4>التعليمات التخصصية المعتمدة في هذا الإصدار</h4><pre dir={lang==='ar'?'rtl':'ltr'}>{lang==='ar'?expert.guide_ar:expert.guide}</pre>
 <details><summary>تعليمات NX المشتركة المضافة عند التنفيذ</summary><pre dir={lang==='ar'?'rtl':'ltr'}>{lang==='ar'?expert.policy_ar:expert.policy_en}</pre></details>
 <details><summary>معيار تقييم الخبير</summary><p dir="ltr">{expert.evaluation.scenario} — {expert.evaluation.criterion}</p><p>يضاف سياق المشروع والمهارات ومعايير قبول المهمة عند الاستلام.</p></details>
 <button type="button" className="primary" onClick={()=>{Editing(!editing);Selected(null);En(expert.guide);Ar(expert.guide_ar);Reason('')}}>{editing?'إغلاق المحرر':'اقترح تحديث التعليمات'}</button>
 {editing&&<form className="guide-editor" onSubmit={e=>{e.preventDefault();submit({action:'create',expert:expert.id,base_hash:expert.guide_hash,base_policy_hash:expert.policy_hash,english:en,arabic:ar,reason})}}><label>التعليمات الإنجليزية المرجعية<textarea dir="ltr" required maxLength={18000} value={en} onChange={e=>En(e.target.value)}/></label><label>التعليمات العربية المطابقة<textarea dir="rtl" required maxLength={18000} value={ar} onChange={e=>Ar(e.target.value)}/></label><label>سبب التحديث والنتيجة المتوقعة<textarea required maxLength={1600} value={reason} onChange={e=>Reason(e.target.value)}/></label><small>يحفظ المقترح في قاعدة بيانات خاصة. لا يغير تعليمات التشغيل أو الريبو مباشرة.</small><button className="primary" disabled={busy}>حفظ مسودة</button></form>}
 <h4>سجل مقترحات التعليمات</h4>{items.length?items.map(x=><button className="guide-item" key={x.id} onClick={()=>{Selected(x);Confirmed(false);Editing(false)}}><span>{x.reason}</span><span className="badge">{({draft:'مسودة','accepted-for-pr':'معتمد لإعداد PR',dismissed:'مستبعد'} as any)[x.status]}</span></button>):<p>لا مقترحات مسجلة.</p>}
 {selected&&<div className="guide-review"><h4>مراجعة المقترح</h4><p>{selected.reason}</p><details open><summary>النسخة العربية المقترحة</summary><pre dir="rtl">{selected.arabic}</pre></details><details><summary>النسخة الإنجليزية المقترحة</summary><pre dir="ltr">{selected.english}</pre></details><p>المصدر: v{selected.base_version} · اعتماد المقترح يسمح بإعداد PR واختباره فقط.</p>{selected.status==='draft'&&<><label><input type="checkbox" checked={confirmed} onChange={e=>Confirmed(e.target.checked)}/> راجعت النسختين وتطابق معناهما؛ أوافق على إعداد PR فقط.</label><button disabled={!confirmed||busy} className="primary" onClick={()=>submit({action:'accept',id:selected.id,confirmed})}>اعتماد لإعداد PR</button><button disabled={busy} onClick={()=>submit({action:'dismiss',id:selected.id})}>استبعاد</button></>}</div>}
 {msg&&<p role="status">{msg}</p>}</div>
}
export default function Page(){
 const [tab,T]=useState(1),[rows,R]=useState<Row[]>([]),[modal,M]=useState<any>(null),[q,Q]=useState(''),[filter,F]=useState(''),[project,P]=useState(''),[error,E]=useState(''),[busy,B]=useState(false),[connected,C]=useState(false)
 const [cfg,K]=useState<any>({projects:{},providers:[],profiles:[]}),[mode,A]=useState('service'),[live,L]=useState(false),[seen,S]=useState(0),[now,N]=useState(Date.now()),[perf,PF]=useState<any[]>([]),[toast,TO]=useState(''),[newToken,NT]=useState<any>(null),[palette,PA]=useState(false),[pq,PQ]=useState('')
 const [contexts,Contexts]=useState<Record<string,any>>({})
 const [networkOnline,NetworkOnline]=useState(typeof navigator==='undefined'||navigator.onLine)
 const [floorWide,FloorWide]=useState(false),[visiblePage,VisiblePage]=useState(true),[focus,Focus]=useState(''),[learning,Learn]=useState<any[]>([]),[draftId,DraftId]=useState(()=>crypto.randomUUID())
 async function refresh(){try{const r=await fetch('/api/tasks',{cache:'no-store'});if(r.status===401){location.assign('/login');return}if(!r.ok)throw Error();R(await r.json());C(true);E('');fetch('/api/experts',{cache:'no-store'}).then(x=>x.ok?x.json():[]).then(PF).catch(()=>{});fetch('/api/project-contexts',{cache:'no-store'}).then(x=>x.ok?x.json():{}).then(Contexts).catch(()=>{});fetch('/api/learning',{cache:'no-store'}).then(x=>x.ok?x.json():[]).then(Learn).catch(()=>{});fetch('/api/config',{cache:'no-store'}).then(x=>x.ok?x.json():null).then(x=>x&&K(x)).catch(()=>{})}catch{C(false);E('تعذر الاتصال بسجل الخادم. حدّث الصفحة.')}}
 useEffect(()=>{
 const feed=new EventSource('/api/events')
 const beat=()=>{if(!navigator.onLine)return;L(true);S(Date.now());N(Date.now())};feed.onmessage=()=>{beat();refresh()};feed.addEventListener('beat',()=>{beat();refresh()})
 feed.onerror=()=>L(false)
 const offline=()=>{NetworkOnline(false);L(false)};const online=()=>{NetworkOnline(true);refresh()};addEventListener('offline',offline);addEventListener('online',online)
 fetch('/api/config').then(r=>r.json()).then(K).catch(()=>E("تعذر تحميل الإعدادات"))
 const fromHash=()=>{const i=routes.indexOf(location.hash.replace('#/',''));if(i>=0){T(i);Q('');F('');M(null);requestAnimationFrame(()=>scrollTo({top:(window.history.state&&window.history.state.nxY)||0}))}}
 fromHash();addEventListener('hashchange',fromHash);addEventListener('popstate',fromHash)
 let scrollTick=false;const onScroll=()=>{if(!scrollTick){scrollTick=true;requestAnimationFrame(()=>{window.history.replaceState({nxY:scrollY},'');scrollTick=false})}}
 addEventListener('scroll',onScroll,{passive:true})
 const visibility=()=>VisiblePage(!document.hidden);visibility();document.addEventListener('visibilitychange',visibility);refresh();const tick=setInterval(()=>N(Date.now()),5000);const key=(e:KeyboardEvent)=>{if((e.ctrlKey||e.metaKey)&&e.key.toLowerCase()==='k'){e.preventDefault();PA(v=>!v)}};addEventListener('keydown',key)
 return ()=>{feed.close();removeEventListener('offline',offline);removeEventListener('online',online);clearInterval(tick);document.removeEventListener('visibilitychange',visibility);removeEventListener('keydown',key);removeEventListener('hashchange',fromHash);removeEventListener('popstate',fromHash);removeEventListener('scroll',onScroll)}
 },[])
 const dialogOpen=Boolean(modal||palette)
 useEffect(()=>{
   if(!dialogOpen)return
   const prior=document.activeElement as HTMLElement|null
   const dialog=document.querySelector<HTMLElement>('[role="dialog"]')
   if(!dialog)return
   const first=()=>Array.from(dialog.querySelectorAll<HTMLElement>('button:not(:disabled),a[href],input:not(:disabled),select:not(:disabled),textarea:not(:disabled),summary')).filter(x=>x.getClientRects().length)
   const initial=first()[0];initial?.focus()
   const trap=(e:KeyboardEvent)=>{if(e.key==='Escape'){M(null);PA(false);return}if(e.key!=='Tab')return;const children=first();if(!children.length)return;const a=children[0],b=children[children.length-1];if(e.shiftKey&&document.activeElement===a){e.preventDefault();b.focus()}else if(!e.shiftKey&&document.activeElement===b){e.preventDefault();a.focus()}}
   document.addEventListener('keydown',trap)
   return()=>{document.removeEventListener('keydown',trap);if(prior?.isConnected)prior.focus()}
 },[dialogOpen])
 const current=rows.filter((r,i)=>rows.findIndex(x=>x.task===r.task)===i)
 const list=current.filter(r=>!project||r.project===project)
 const match=(v:string)=>v.toLowerCase().includes(q.trim().toLowerCase())
 function go(t:number){T(t);Q('');F('');M(null);if(location.hash!=='#/'+routes[t])location.hash='#/'+routes[t];scrollTo({top:0})}
 function notify(msg:string){TO(msg);setTimeout(()=>TO(''),3600)}
 async function save(data:any){B(true);try{let res=await fetch('/api/tasks',{method:'POST',headers:{'Content-Type':'application/json','X-NX':'console'},body:JSON.stringify(data)});const out=await res.json();if(!res.ok)throw Error(typeof out.error==='string'?out.error:'تعذر الحفظ');if(data.mode==='service'){P(data.project);go(1);Focus(out.pipeline);DraftId(crypto.randomUUID());notify('تم توزيع الطلب. ينتظر استلام منفذ MCP.')}else{go(2);notify('تم الحفظ في سجل المنظومة')}await refresh()}catch(e){E(e instanceof Error?'تعذر الحفظ: '+e.message:'تعذر الحفظ. تحقق من آخر تعديل.')}finally{B(false)}}
 async function verifyDeployment(task:Row,form:FormData){B(true);try{const res=await fetch('/api/acceptance',{method:'POST',headers:{'Content-Type':'application/json','X-NX':'console'},body:JSON.stringify({task:task.task,seq:task.seq,artifact:{environment:form.get('environment'),url:form.get('url'),revision:form.get('revision'),observed:form.get('observed')==='yes',evidence:form.get('evidence')}})});const out=await res.json();if(!res.ok)throw Error(typeof out.error==='string'?out.error:'تعذر تسجيل التحقق');await refresh();notify('تم تسجيل إفادة تحقق المالك بعد النشر')}catch(e){E(e instanceof Error?e.message:'تعذر تسجيل التحقق')}finally{B(false)}}
 async function reviewLearning(id:string,status:string){B(true);try{const r=await fetch('/api/learning',{method:'POST',headers:{'Content-Type':'application/json','X-NX':'console'},body:JSON.stringify({id,status})});if(!r.ok)throw Error();await refresh();M(null);notify(status==='accepted-for-pr'?'اعتمدت المقترح لإعداد PR، لم ينشر بعد':'تم استبعاد المقترح')}catch{E('تعذر حفظ قرار المعرفة')}finally{B(false)}}
 async function saveMcp(data:any){B(true);try{let res=await fetch('/api/mcp-providers',{method:'POST',headers:{'Content-Type':'application/json','X-NX':'console'},body:JSON.stringify(data)});if(!res.ok)throw Error();const out=await res.json();if(out.created)NT(out.created);const c=await (await fetch('/api/config')).json();K(c);notify('تم تحديث مزودي MCP')}catch{E('تعذر حفظ مزود MCP. تحقق من الاسم.')}finally{B(false)}}
 async function saveProject(data:any){B(true);try{let res=await fetch('/api/projects',{method:'POST',headers:{'Content-Type':'application/json','X-NX':'console'},body:JSON.stringify(data)});if(!res.ok)throw Error();K(await res.json());E('');notify('تم حفظ ربط المشروع')}catch{E('تعذر حفظ المشروع. تحقق من المعرف وملف المشروع ورابط الريبو.')}finally{B(false)}}
 function task(r:Row){return <button className="line" key={r.task} onClick={()=>M({r})}><div><b>{r.title}</b><small>{r.project} · {role(r.expert)}</small></div><span className={r.state}>{states[r.state]}</span><ChevronLeft size={16}/></button>}
 function history(data:Row[]){return data.map(r=><div className="log" key={r.task+r.seq}><b>{r.title} · {states[r.state]}</b><small>{role(r.expert)} · {new Date(r.stamp).toLocaleString('ar-SA-u-ca-gregory',{timeZone:'Asia/Riyadh'})}</small>{r.note}</div>)}
 function person(i:number){M({i})}
 function add(i=0,title='',m='service'){A(m);M({add:true,i,title,requestId:crypto.randomUUID()})}
 const visible=list.filter(r=>(!filter||filter===r.state||(filter==='active'&&r.state!=='done'))&&match(r.title+r.project+role(r.expert)))
 const selected=modal?.i===undefined?null:roles[modal.i]
 const r=modal?.r&&current.find(v=>v.task===modal.r.task)
 const badge=(s:string)=><span className={s}>{states[s]}</span>
 const stale=!networkOnline||!live||!seen||now-seen>35000
 const staleTask=(r:Row)=>r.state!=='done'&&now-r.stamp>86400000
 const perfOf=(id:string)=>perf.find((x:any)=>x.expert===id)
 const presence:any={working:'يعمل الآن',review:'بانتظار مراجعة',blocked:'متوقف',assigned:'مسندة إليه مهمة',idle:'متاح'}
 const ago=(ms:number)=>{const m=Math.max(0,Math.round((now-ms)/60000));return m<1?'الآن':m<60?`قبل ${m} دقيقة`:m<1440?`قبل ${Math.round(m/60)} ساعة`:`قبل ${Math.round(m/1440)} يوم`}
 const cycle=(ms:any)=>ms==null?'لا مهام منجزة بعد':ms<3600000?`${Math.max(1,Math.round(ms/60000))} دقيقة`:ms<86400000?`${(ms/3600000).toFixed(1)} ساعة`:`${(ms/86400000).toFixed(1)} يوم`
 function roadmap(short=false){return plan.map(([id,name,status,owner,test],i)=>{if(short?![8,9,10,12].includes(i):((filter&&filter!==status)||!match(titles[i]+name+id+owner)))return null
 return <button className="line" key={id} onClick={()=>M({test,title:titles[i],id,owner,status})}><em>{id}</em><div><b>{titles[i]}</b><small>{role(owner)}</small></div>{badge(status)}<ChevronLeft size={15}/></button>})}
 function requestForm(compact=false){
   return <form key={compact?draftId:modal?.requestId} className={compact?'request-composer':'request-form'} onSubmit={e=>{e.preventDefault();const form=Object.fromEntries(new FormData(e.currentTarget));const note=String(form.note||'').trim();const title=String(form.title||'').trim()||Array.from(note.replace(/\s+/g,' ')).slice(0,120).join('');if(!note||!title){E('اكتب النتيجة التي تريدها.');return}const {verify_after_deploy,...fields}=form;save({...fields,...(verify_after_deploy==='yes'?{deployment_required:true}:{}),title,note,mode:'service',idempotency_key:modal?.requestId||draftId})}}>
     <label>المشروع<select name="project" required defaultValue={project&&cfg.projects[project]?.repo?project:(cfg.projects['nx-core']?.repo?'nx-core':'')}>
       <option value="">اختر المشروع</option>{Object.entries(cfg.projects).filter(([,v]:any)=>v.repo).map(([id,v]:any)=><option value={id} key={id}>{id}</option>)}
     </select></label>
     <label className="owner-goal">وش تبي الفريق يسوي؟<textarea name="note" required maxLength={3000} rows={compact?3:5} placeholder="مثلا: حسّنوا تجربة لوحة المسوقين" defaultValue={modal?.title||''}/><small>اكتب النتيجة فقط، حتى 3000 حرف. يولّد النظام عنوانا مختصرا (120 حرف) ويحفظ طلبك بالكامل.</small></label>
     <div className="brief-preview"><CheckCircle2 size={17}/><div><b>إحاطة هندسية تلقائية مع الطلب</b><p>سياق المشروع ومعاييره، اختيار الخبراء والمهارات والمصادر، التحقق من الهدف قبل التعديل، الاختبارات والتوثيق ودليل الإنجاز. لا تحتاج تكرارها.</p></div></div>
     <details className="request-advanced"><summary>خيارات اختيارية: عنوان أو رابط السطح المستهدف</summary><label>عنوان مختصر (حتى 120 حرفا)<input name="title" maxLength={120} placeholder="يؤخذ تلقائيا من طلبك"/></label><label>السطح أو الصفحة (اختياري)<input name="surface_hint" maxLength={200} placeholder="مثلا: بوابة المسوق، وليست لوحة الإدارة"/></label><label>رابط للتحقق (اختياري)<input name="target_url" type="url" maxLength={500} dir="ltr" placeholder="https://…"/></label><label>بيئة التحقق<select name="target_environment" defaultValue=""><option value="">يحددها سياق المهمة</option><option value="staging">Staging</option><option value="production">Production</option></select></label><label><span><input type="checkbox" value="yes" name="verify_after_deploy"/> أريد متابعة تحقق النسخة بعد النشر</span></label><details className="reuse-options"><summary>إعادة استخدام شيء من مشروع آخر (اختياري)</summary><label>المشروع المرجعي — للقراءة فقط<select name="source_project" defaultValue=""><option value="">لا مصدر محدد</option>{Object.entries(cfg.projects).filter(([,v]:any)=>v.repo).map(([id])=><option key={id} value={id}>{id}</option>)}</select></label><label>نوع الأصل<select name="asset_type" defaultValue=""><option value="">اختر النوع عند تحديد مصدر</option>{[['design','تصميم صفحة'],['component','مكون'],['engine','محرك'],['module','موديول'],['workflow','آلية عمل'],['architecture','هيكلة'],['feature','ميزة كاملة']].map(([id,t])=><option value={id} key={id}>{t}</option>)}</select></label><label>اسم الأصل أو مساره<input maxLength={300} name="asset_locator" placeholder="مثلا: صفحة الإعدادات أو محرك الإشعارات"/></label><small>المصدر لا يعدل. المشروع المحدد أعلى الطلب هو المستهدف.</small></details><label>مسار العمل<select name="flow" defaultValue="auto"><option value="auto">اختيار تلقائي</option>{Object.keys(flows).map(x=><option value={x} key={x}>{flowName(x)}</option>)}</select></label></details>
     <div className="request-submit"><small>التوزيع تلقائي. يبدأ التنفيذ فقط عندما يستلم منفذ MCP فعلي المهمة.</small><button className="primary" disabled={busy||!connected||!Object.values(cfg.projects).some((v:any)=>v.repo)} type="submit"><Plus size={18}/> إطلاق الطلب</button></div>
   </form>
 }
 function officeSurface(){
   const allPipes=[...new Set(list.filter(r=>r.pipeline).map(r=>r.pipeline!))].map(id=>{
      const steps=list.filter(r=>r.pipeline===id).sort((a,b)=>(a.stage||0)-(b.stage||0));return {id,steps,head:steps.find(r=>r.request_head)||steps[0],done:steps.every(r=>r.state==='done'),blocked:steps.some(r=>r.state==='blocked')}
   })
   const livePipes=allPipes.filter(p=>!p.done||p.steps.some(r=>r.acceptance_gate?.status==='awaiting_deployment_verification'))
   const chosen=allPipes.find(p=>p.id===focus)||livePipes[0]||allPipes[0]
   const allWork=list.filter(r=>isWorking(r,now))
   const providers=(cfg.mcp?.providers||[]).filter((p:any)=>p.scopes.includes('write'))
   return <div className="operations">
     <div className="office-head"><div className="office-signal"><i className={stale?'signal-off':'signal-on'}/>{stale?'البث غير مؤكد':'بث حي من سجل المنظومة'}<span> · {providers.length} موصل MCP بصلاحية تنفيذ</span></div><button className="office-action" onClick={()=>add()}>طلب جديد <Plus size={17}/></button></div>
     <div className="kpi-grid office-kpis">{[
       {label:'طلبات جارية',value:livePipes.length,Icon:ClipboardCheck,detail:'خطوط العمل المفتوحة'},
       {label:'خبراء يعملون',value:stale?'—':new Set(allWork.map(r=>r.expert)).size,Icon:Users,detail:'تنفيذ مؤكد من السجل'},
       {label:'مهام جاهزة للاستلام',value:list.filter(r=>r.managed&&r.state==='open').length,Icon:GitBranch,detail:'تنتظر منفذ MCP'},
       {label:'أعمال متوقفة',value:list.filter(r=>r.state==='blocked').length,Icon:Flag,detail:'تحتاج معالجة'}].map(({label,value,Icon,detail})=><div className="nx-kpi-card kpi" key={label}><div className="kpi-top"><span className="kpi-ic"><Icon size={17}/></span><span className="kpi-t">{label}</span></div><strong className="kpi-v">{connected?value:'—'}</strong><span className="kpi-foot">{detail}</span></div>)}</div>
     <details key={draftId} className="request-card quick-request"><summary>اطلب أي خدمة من فريقك <span>اختر المشروع واكتب المطلوب</span></summary>{requestForm(true)}</details>
     {!stale&&list.some(r=>r.managed&&r.state==='open')&&!allWork.length&&<div className="dispatch-notice" role="status"><Flag size={20}/><div><b>الطلبات جاهزة ولكن لم يستلمها منفذ بعد</b><p>{providers.length?'الاتصال المسجل لا يعني وجود عامل يعمل باستمرار. شغّل جلسة المنفذ المرتبط واطلب منه استلام طابور المهام عبر MCP.':'لا يوجد موصل تنفيذ. اربط منفذا بصلاحية كتابة من الإعدادات أولا.'}</p></div><button onClick={()=>go(8)}>إعدادات MCP</button></div>}
     <div className={'office-workspace '+(floorWide?'wide-floor':'')}>
       <section className={'floor-panel '+(stale||!visiblePage?'floor-stale':'')}><div className="floor-head"><div><h3>مراقبة الوكلاء</h3><small>{chosen?chosen.head.title:'بانتظار طلب جديد'}</small></div><button className="floor-expand" onClick={()=>FloorWide(x=>!x)}>{floorWide?'عرض المسار بجانب المكتب':'تكبير المكتب'}</button><select aria-label="متابعة خط عمل" value={chosen?.id||''} onChange={e=>Focus(e.target.value)}><option value="">اختر خط العمل</option>{allPipes.map(p=><option key={p.id} value={p.id}>{p.head.title} · {p.head.project}{p.done?' — مكتمل':''}</option>)}</select></div>
       <div className="floor-live-strip"><span><i className={stale?'signal-off':'signal-on'}/>{stale?'الاتصال غير مؤكد':allWork.length?'نشاط حي':'لا عمل مستلم الآن'}</span>{allWork.length&&!stale?<b>{role(allWork[0].expert)} · {allWork[0].note}</b>:<small>{stale?'تتوقف الحركة عند انقطاع التحديثات':'تبدأ حركة الخبراء بعد استلام مهمة من منفذ MCP'}</small>}</div>
       <LiveOffice roles={roles.map(r=>({id:r.id,name:role(r.id)}))} current={list} focused={chosen?.steps} events={rows.filter(r=>!project||r.project===project)} stale={stale} now={now} visible={visiblePage} onOpen={(id,t)=>t?M({r:t}):person(roles.findIndex(x=>x.id===id))}/>
       
       </section>
       <div className="office-rail">
       <section className="workflow-card"><h3>مسار الطلب</h3>{chosen?<><b className="request-title">{chosen.head.title}</b><small>{chosen.head.project} · {flowName(chosen.head.flow||'triage')}</small>
         {chosen.head.routing&&<p className="route-detail">{chosen.head.routing.method==='rules-v1'?'اختيار تلقائي':'مسار محدد'}{chosen.head.routing.needs_triage?' · يحتاج تقييم قائد التقنية':''}</p>}
         <div className="track-progress"><span>{chosen.steps.filter(s=>s.state==='done').length} / {chosen.steps.length} مهام مكتملة</span><span>{chosen.steps.some(s=>s.acceptance_gate?.status==='awaiting_deployment_verification')?'بانتظار تحقق النشر':chosen.done?'مكتمل':chosen.blocked?'متوقف':'قيد المتابعة'}</span></div>
         <div className="perfbar"><i style={{width:100*chosen.steps.filter(s=>s.state==='done').length/chosen.steps.length+'%'}}/></div>
         {chosen.steps.filter(r=>r.acceptance_gate?.status==='awaiting_deployment_verification').slice(0,1).map(r=><button className="release-check" key={r.task} onClick={()=>M({r})}>مراجعة دليل ما بعد النشر <ChevronLeft size={15}/></button>)}<div className="track-list">{[...new Set(chosen.steps.map(r=>r.stage||0))].map(stage=><div className="track-stage" key={stage}><span className="track-index">{stage+1}</span><div>{chosen.steps.filter(r=>(r.stage||0)===stage).map(r=><button key={r.task} onClick={()=>M({r})}><span>{role(r.expert)}</span><span className={r.state}>{r.state==='open'?'جاهز للاستلام':states[r.state]}</span></button>)}</div></div>)}</div></>:<p>أطلق طلبا لتظهر هنا مراحل التنفيذ وتوزيع الخبراء.</p>}</section>
       <section className="executor-card"><h3>منفذو MCP</h3>{providers.length?providers.map((v:any)=><div key={v.id} className="executor"><span className="executor-icon"><GitBranch size={16}/></span><div><b>{v.name}</b><small>{v.last_used?'آخر استخدام '+ago(v.last_used):'لم يستخدم بعد'}</small></div><span className="executor-label">{stale?'غير مؤكد':allWork.some(x=>x.executor_id===v.id)?'ينفذ الآن':v.last_used?'سبق الاتصال؛ لا استلام نشط':'لم يتصل بعد'}</span></div>):<p>لا يوجد منفذ بصلاحية كتابة. اربط مزودا من الإعدادات.</p>}<small className="executor-help">يستلم المنفذ المهام عبر MCP أثناء تشغيل عميله. تسجيل التوكن لا يفتح جلسة ذكاء بحد ذاته.</small></section>
       </div>
     </div>
     {list.some(r=>r.state==='blocked')&&<section className="needs-you" role="alert"><b>يحتاج تدخلك</b><span>{list.filter(r=>r.state==='blocked').length} مهمة متوقفة بانتظار قرار أو معالجة من المالك</span>{list.filter(r=>r.state==='blocked').slice(0,3).map(r=><button key={r.task} onClick={()=>M({r})}>{role(r.expert)} · {r.title}</button>)}</section>}
     <section className="whiteboard"><h3>لوحة المهام الحية</h3><div className="whiteboard-cols">{[['جاهز للاستلام',list.filter(r=>r.managed&&r.state==='open')],['قيد التنفيذ',stale?[]:allWork],['مكتمل',list.filter(r=>r.state==='done').slice(0,6)]].map(([label,items]:any)=><div className="whiteboard-col" key={label}><h4>{label} <span>{items.length}</span></h4>{items.slice(0,6).map((r:any)=><button className={'whiteboard-card '+r.state} key={r.task} onClick={()=>M({r})}><b>{role(r.expert)}</b><span>{r.note||r.title}</span>{isWorking(r,now)&&!stale&&(visiblePage?<ThinkingLoader size="sm" variant="pill" phases={['تنفيذ مستلم فعليا']} phase={0} className="nx-claim-loader"/>:<span>تنفيذ مستلم</span>)}{r.executor_name&&<span className="session-pill">{r.executor_name}</span>}</button>)}{!items.length&&<p>لا عناصر</p>}</div>)}</div></section>
     <section className="toolcalls"><h3>آخر إفادات المنفذين</h3>{!stale&&allWork.length?allWork.map(r=><button className="toolcall-card" key={r.task} onClick={()=>M({r})}><span className="toolcall-dot"/><b>{role(r.expert)}</b><span>{r.note}</span><span className="session-pill">{r.executor_name||'MCP'}</span><time>{ago(r.stamp)}</time></button>):<p>لا نشاط تنفيذ مؤكد الآن؛ تظهر البطاقة عند استلام منفذ MCP مهمة.</p>}</section>
     <section className="event-card"><h3>آخر النشاط <button onClick={()=>go(6)}>كل الأحداث</button></h3><div role="log" aria-live="polite">{rows.filter(r=>(!project||r.project===project)&&(!chosen||r.pipeline===chosen.id)).slice(0,8).map(r=><button className="office-event" key={r.task+r.seq} onClick={()=>M({r})}><span className={'event-dot '+r.state}/><div><b>{role(r.expert)} · {r.state==='open'?'جاهز للاستلام':states[r.state]}</b><span>{r.note}</span></div><time>{ago(r.stamp)}</time></button>)}</div></section>
   </div>
 }

 return <div className="shell" onKeyDown={e=>{if(e.key==='Escape')M(null)}}>
 <aside><div className="brand"><strong>NX</strong><div>المكتب الهندسي<small>ENGINEERING CORE</small></div></div>
 <nav>{[[[0,7],'المنظومة'],[[1,2,3],'العمليات'],[[4,5,6],'المعرفة والإطلاق'],[[8],'النظام']].map(([idx,g]:any)=><div key={g} className="navgroup"><span>{g}</span>{idx.map((i:number)=>{const Icon=icons[i];return <button key={tabs[i]} className={tab===i?'sel':''} onClick={()=>go(i)}><Icon size={19}/>{tabs[i]}</button>})}</div>)}</nav>
 <form method="post" action="/logout"><button>تسجيل الخروج</button></form><a className="source" href={cfg.core_url||repo} target="_blank" rel="noreferrer"><GitBranch size={18}/>المستودع المركزي<ArrowUpLeft size={17}/></a></aside>
 <main className={`page page-${routes[tab]} ${live&&!stale?'is-live':'is-stale'}`}><header><div><small>NX SOLUTIONS　 /　 {live?(stale?"● البث متصل لكنه صامت منذ فترة — البيانات قد تكون قديمة":"● بث الأحداث متصل"):"○ البث غير متصل — البيانات قد تكون قديمة"}</small><span className="pretitle">NX Engineering Core · {tab===7||tab===0?'المنظومة':tab<4?'العمليات':'المعرفة والإطلاق'}</span><h1>{tab===1?'مركز العمليات الهندسية':tabs[tab]}</h1><p className="pageintro">{intros[tab]}</p></div><div className="tools"><button className="cmdk" onClick={()=>PA(true)} aria-label="بحث سريع">بحث سريع <kbd>Ctrl K</kbd></button><button aria-label="تحديث المهام" onClick={refresh}><RefreshCw size={17}/></button>
 <select aria-label="المشروع" value={project} onChange={e=>P(e.target.value)}><option value="">كل المشاريع</option>{[...new Set([...Object.keys(cfg.projects),...current.map(r=>r.project)])].map(v=><option key={v}>{v}</option>)}</select>
 <button className="primary" onClick={()=>add()}><Plus size={18}/>إنشاء طلب</button></div></header>
 {error&&<p role="alert">{error}</p>}
 {tab===1?officeSurface():tab===0?<><div className="actions">
<button onClick={()=>add(0,'','service')}>اطلب خدمة من فريق الخبراء<small>توزيع تلقائي على الخبراء حسب المهمة، مرحلة بعد مرحلة</small></button>
<button onClick={()=>add(0,'خطة مشروع جديد','plan')}>تخطيط مشروع جديد<small>اختيار الخبراء والمهارات</small></button>
<button onClick={()=>add(0,'فحص مشروع قائم','scan')}>فحص مشروع قائم<small>{Object.keys(cfg.projects).length} مشروع مسجل · الفحص يتطلب نسخة Git</small></button>
<button onClick={()=>go(1)}>مركز العمليات<small>طلبات، منفذون وخبراء في شاشة واحدة</small></button>
<button onClick={()=>go(7)}>مشاريعنا<small>{Object.keys(cfg.projects).length} مشروع مربوط · ربط وتطوير</small></button>
<button onClick={()=>go(8)}>الإعدادات وربط MCP<small>الموصلات والصلاحيات</small></button>
</div><div className="hero"><div><small>خطة الإطلاق　 /　 NX CORE</small><h2>جاهزية المنظومة</h2><p>المراجعة مستمرة · لم يُعتمد الإطلاق الإنتاجي</p>
 <div className="bar">{['Ready','Partial','Planned'].flatMap(s=>plan.filter(a=>a[2]===s).map(x=><i key={x[0]} className={s}/>))}</div>
 <div className="legend">{['Ready','Partial','Planned'].map(s=><b key={s}>{plan.filter(x=>x[2]===s).length} {states[s]}</b>)}</div></div>
 <button onClick={()=>go(4)}>تفاصيل الخطة <ArrowUpLeft size={18}/></button></div>
 <div className="stats">{[['الخبراء',roles.length,3,''],['مهام مفتوحة',connected?list.filter(r=>r.state!=='done').length:'—',2,'active'],['بانتظار المراجعة',connected?list.filter(r=>r.state==='review').length:'—',2,'review'],['المهام المنجزة',connected?list.filter(r=>r.state==='done').length:'—',2,'done']].map(([k,v,t,f])=><button key={k} onClick={()=>{go(+t);F(String(f))}}>{k}<strong>{v}</strong></button>)}</div>
 <section aria-label="نبض المكتب"><h3>نبض المكتب الآن<button onClick={()=>go(1)}>مراقبة الوكلاء ←</button></h3><div className="pulse">{perf.filter((x:any)=>x.presence!=='idle').slice(0,6).map((x:any)=><button key={x.expert} className={'chip '+x.presence} onClick={()=>person(roles.findIndex(r=>r.id===x.expert))}><i/>{role(x.expert)} · {presence[x.presence]}{x.current?' · '+x.current:''}</button>)}{!perf.some((x:any)=>x.presence!=='idle')&&<p>لا نشاط مسجل الآن. الحالة مشتقة من سجل الخادم فقط، وما لا يوجد في السجل يظهر كغير معروف.</p>}</div></section>
  <div className="split"><section><h3>أولويات الإطلاق<button onClick={()=>go(4)}>كل البنود ←</button></h3>{roadmap(true)}</section>
 <section><h3>مراقبة الوكلاء<button onClick={()=>go(1)}>دخول ←</button></h3><div className="mini">{[0,3,8].map(i=><button key={i} onClick={()=>person(i)}><Desk i={i} active={false}/>{names[i]}</button>)}</div><p>اضغط على الخبير لعرض دوره ومهامه المسندة.</p></section></div>
 <section><h3>آخر المهام<button onClick={()=>go(2)}>عرض الكل ←</button></h3>{list.length?list.slice(0,4).map(task):<p>{connected?'ما عندك مهام مسجلة هنا بعد. ابدأ من أحد بنود خطة الإطلاق.':'بانتظار اتصال السجل…'}</p>}</section></>:<>
 <div className="tools search"><Search size={17}/><input placeholder="بحث في هذا القسم" value={q} onChange={e=>Q(e.target.value)}/>
 {[2,4,5].includes(tab)&&<select value={filter} onChange={e=>F(e.target.value)} aria-label="تصفية"><option value="">الكل</option>{(tab===4?['Ready','Partial','Planned']:tab===2?['active','open','review','blocked','done']:['skills','sources','flows']).map(v=><option key={v} value={v}>{states[v]||({active:'غير المنجزة',skills:'المهارات',sources:'المصادر',flows:'مسارات العمل'} as any)[v]}</option>)}</select>}</div>
{tab===3&&<div className="stats">
<button>الخبراء<strong>{roles.length}</strong></button>
<button>يعملون الآن<strong>{perf.filter((x:any)=>x.presence==='working').length}</strong></button>
<button>مهام منجزة<strong>{perf.reduce((a:any,x:any)=>a+x.done,0)}</strong></button>
<button>أحداث مسجلة<strong>{perf.reduce((a:any,x:any)=>a+x.events,0)}</strong></button></div>}
{tab===3&&<><p>الحالة والأداء من سجل الخادم فقط؛ الحركة تعكس أحداثا مسجلة لا محاكاة. اضغط أي خبير لسجل أدائه ومهامه الموثقة.</p><div className="grid">{roles.map((e,i)=>{const assigned=list.filter(t=>t.expert===e.id&&t.state!=='done');const pf=perfOf(e.id);const pres=pf?.presence||'idle';return match(e.title+names[i])&&<button className={(tab===1?'desk ':'profile ')+pres} key={e.id} onClick={()=>person(i)} aria-label={`${names[i]} — ${presence[pres]}`}>{tab===1?<><div className="bubble">{pf?.current||(assigned.length?states[assigned[0].state]+' · '+assigned[0].title:'متاح لمهمة جديدة')}</div><Desk i={i} active={pres==='working'}/><span className={'presence '+pres}><i/>{presence[pres]}{pf?' · آخر نشاط '+ago(pf.last_activity):''}</span></>:<><em>NX / {String(i+1).padStart(2,'0')}</em><span className={'presence '+pres}><i/>{presence[pres]}</span></>}<b>{names[i]}</b><small>{e.title}</small>{pf&&<span className="perfbar" role="img" aria-label={`أنجز ${pf.done} من ${pf.tasks_total}`}><i style={{width:(pf.tasks_total?Math.round(100*pf.done/pf.tasks_total):0)+'%'}}/></span>}{pf&&<small>{pf.done} منجزة · {pf.open} مفتوحة · {pf.events} حدث{pf.overdue?` · ${pf.overdue} متأخرة`:''}</small>}{assigned.length>0&&<span className="open">{assigned.length} مسندة</span>}{assigned.some(staleTask)&&<span className="blocked">متأخرة أكثر من يوم</span>}</button>})}</div></>}
 {tab===2&&<><div className="stats">
<button>كل المهام<strong>{current.length}</strong></button>
<button>جارية<strong>{current.filter(r=>r.state!=='done').length}</strong></button>
<button>منجزة<strong>{current.filter(r=>r.state==='done').length}</strong></button>
<button>محظورة<strong>{current.filter(r=>r.state==='blocked').length}</strong></button></div>
<section><h3>المهام</h3><div className="tablewrap"><table className="table"><thead><tr><th>المهمة</th><th>المشروع</th><th>الخبير</th><th>الحالة</th><th>آخر تحديث</th></tr></thead><tbody>
{visible.map(r=><tr key={r.task} onClick={()=>M({r})} className="clickable"><td><b>{r.title}</b></td><td>{r.project}</td><td>{role(r.expert)}</td><td><span className={r.state}>{states[r.state]}</span></td><td>{ago(r.stamp)}</td></tr>)}
{!visible.length&&<tr><td colSpan={5}>لا توجد مهام مطابقة. اطلب خدمة من فريق الخبراء لبدء أول مهمة.</td></tr>}
</tbody></table></div></section></>}
 {tab===4&&<><div className="stats">
<button>بنود الخطة<strong>{plan.length}</strong></button>
<button>متحقق<strong>{plan.filter(x=>x[2]==='Ready').length}</strong></button>
<button>جزئي<strong>{plan.filter(x=>x[2]==='Partial').length}</strong></button>
<button>مخطط<strong>{plan.filter(x=>x[2]==='Planned').length}</strong></button></div>
<section><h3>خطة الإطلاق</h3><div className="tablewrap"><table className="table"><thead><tr><th>البند</th><th>العنوان</th><th>الخبير المسؤول</th><th>الحالة</th></tr></thead><tbody>
{plan.map(([id,name,status,owner,test],i)=>((filter&&filter!==status)||!match(titles[i]+name+id+owner))?null:<tr key={id} className="clickable" onClick={()=>M({test,title:titles[i],id,owner,status})}><td><em>{id}</em></td><td><b>{titles[i]}</b></td><td>{role(owner)}</td><td>{badge(status)}</td></tr>)}
</tbody></table></div></section></>}
 {tab===5&&<><section><h3>المعرفة المكتسبة من العمل</h3><p>المقترحات لا تغير مهارات الخبراء حتى مراجعتها وإعداد تغيير في Git.</p>{learning.length?learning.map(item=><div className="learning-entry" key={item.id}><div><b>{item.title}</b><small>{item.project} · {item.kind} · {item.scope}</small><p>{item.owner_summary||item.summary}</p>{!learningComplete(item)&&<small className="learning-incomplete">تفاصيل المقترح ناقصة — لا تعتمد قبل استكمالها.</small>}</div><div><span className="badge">{({'proposed':'بانتظار المراجعة','accepted-for-pr':'معتمد لإعداد PR','dismissed':'مستبعد'} as any)[item.status]}</span><button onClick={()=>M({learning:item})}>فهم ومراجعة المقترح</button></div></div>):<p>لا توجد مقترحات معرفة مسجلة بعد.</p>}</section><div className="stats">
<button>المهارات<strong>{skills.length}</strong></button>
<button>مصادر التصميم<strong>{sources.length}</strong></button>
<button>مسارات العمل<strong>{Object.keys(flows).length}</strong></button>
<button>الخبراء<strong>{roles.length}</strong></button></div>
<section><h3>مكتبة المعرفة</h3><div className="tablewrap"><table className="table"><thead><tr><th>العنصر</th><th>النوع</th></tr></thead><tbody>
{[...skills.map(x=>({kind:'مهارة',name:x.id,info:x})),...sources.map(x=>({kind:'مصدر تصميم',name:x.name,info:x})),...Object.entries(flows).map(([name,info])=>({kind:'مسار عمل',name,info}))].filter(x=>(!filter||({skills:'مهارة',sources:'مصدر تصميم',flows:'مسار عمل'} as any)[filter]===x.kind)&&match(x.name)).map(x=><tr key={x.kind+x.name} onClick={()=>M({item:x})} className="clickable"><td><b dir="ltr">{x.name}</b></td><td>{x.kind}</td></tr>)}
</tbody></table></div></section></>}
 {tab===7&&<><div className="stats">
<button>مشاريع مربوطة<strong>{Object.keys(cfg.projects).length}</strong></button>
<button>مهام جارية<strong>{current.filter(r=>r.state!=='done').length}</strong></button>
<button>مراحل خطوط عمل<strong>{current.filter(r=>r.pipeline).length}</strong></button>
<button>منجزة<strong>{current.filter(r=>r.state==='done').length}</strong></button></div>
<p>كل مشاريع NX في مكان واحد: اربط كل مشروع بريبوه وملفه، واطلب خدمة من فريق الخبراء لأي مشروع، وتابع مهامه وخطوط عمله من بطاقته.</p>
<div className="grid">{Object.entries(cfg.projects).map(([k,v]:any)=>{const mine=current.filter((r:any)=>r.project===k);const open=mine.filter((r:any)=>r.state!=='done');return <article className="profile projectcard" key={k}>
<em>{v.profile}</em><b>{k}</b>
{v.repo_url?<a href={v.repo_url} target="_blank" rel="noreferrer">{v.repo} ↗</a>:<small>لا ريبو مربوط</small>}
<small>{v.auto?'فحص تلقائي كل 24 ساعة':'فحص عند الطلب'} · {v.source==='env'?'من بيئة الخادم':'مربوط من اللوحة'}</small>
<small>{contexts[k]?'خريطة معرفة مقدمة من المنفذ · '+contexts[k].revision.slice(0,12):'لا توجد خريطة معرفة بعد'}</small>{contexts[k]&&<details><summary>عرض خريطة معرفة المشروع</summary><p>إفادة المنفذ عند إصدار محدد، وليست تحقق مستقل أو تأكيدا لحداثة الريبو.</p>{Object.entries(contexts[k].sections).map(([section,v]:any)=><div key={section} className="log"><b>{({architecture:'المعمارية',business_workflows:'رحلات العمل',data_and_tenancy:'البيانات والعزل',interfaces:'الواجهات والعقود',design_identity:'الهوية والتصميم',operations:'التشغيل',tests_and_quality:'الاختبارات والجودة',local_instructions:'تعليمات المشروع',reusable_assets:'الأصول القابلة لإعادة الاستخدام',unknowns:'المعلومات غير المؤكدة'} as any)[section]||section} · {({observed:'مرصود حسب الإفادة',unknown:'غير مؤكد','not-applicable':'غير منطبق'} as any)[v.state]}</b><p>{v.summary}</p><small dir="ltr">{v.paths.join(' · ')}</small></div>)}</details>}<span className="perfbar"><i style={{width:(mine.length?Math.round(100*mine.filter((r:any)=>r.state==='done').length/mine.length):0)+'%'}}/></span>
<small>{open.length} مهمة جارية · {mine.filter((r:any)=>r.state==='done').length} منجزة · {mine.filter((r:any)=>r.pipeline).length} مرحلة خط عمل</small>
<div className="cardactions">
<button className="primary" onClick={()=>{P(k);add(0,'','service')}}>اطلب خدمة</button>
<button onClick={()=>{P(k);go(2)}}>مهام المشروع</button>
<button onClick={()=>{P(k);save({mode:'service',project:k,title:'فهم المشروع',note:'حلل المشروع قراءة فقط عند الإصدار الفعلي، وسجل خريطة المعرفة والأصول دون تعديل الكود.',flow:'project-intelligence',deployment_required:false,idempotency_key:crypto.randomUUID()})}} disabled={busy||!v.repo}>فهم المشروع</button><button onClick={()=>{P(k);add(0,'فحص مشروع قائم','scan')}}>فحص الريبو المحلي</button>
{v.source!=='env'&&<button onClick={()=>saveProject({id:k,profile:v.profile,action:'remove'})}>فك الربط</button>}
</div></article>})}
{!Object.keys(cfg.projects).length&&<p>لا مشاريع مربوطة بعد. اربط أول مشروع من النموذج التالي، وابدأ بـ IBP.</p>}
</div>
<section><h3>ربط مشروع جديد</h3>
<form onSubmit={e=>{e.preventDefault();saveProject(Object.fromEntries(new FormData(e.currentTarget)));e.currentTarget.reset()}}>
<label>معرف المشروع<input required name="id" pattern="[a-z0-9][a-z0-9-]*" placeholder="ibp" maxLength={60}/></label>
<label>ملف المشروع<select name="profile">{cfg.profiles.map((v:string)=><option key={v}>{v}</option>)}</select></label>
<label>رابط الريبو أو owner/name<input name="repo" dir="ltr" placeholder="https://github.com/wa1eeed/nx-ibp" maxLength={120}/></label>
<label><input type="checkbox" name="auto" value="yes"/> فحص محلي تلقائي كل 24 ساعة (يتطلب نسخة Git على الخادم)</label>
<button className="primary" disabled={busy}>ربط المشروع</button></form>
<p>الربط هوية وتنقل وتهيئة للفحص والتطوير عبر المنظومة. تطوير المشروع بفرع وPR مراجع، لا كتابة مباشرة.</p></section></>}
 {tab===6&&<section><h3>سجل الأحداث</h3><div className="tablewrap"><table className="table"><thead><tr><th>الحدث</th><th>الخبير</th><th>المشروع</th><th>الحالة</th><th>الوقت</th></tr></thead><tbody>
{rows.filter(t=>(!project||t.project===project)&&match(t.note+t.title)).map(r=><tr key={r.task+r.seq}><td><b>{r.title}</b>{r.note&&<small>{r.note}</small>}</td><td>{role(r.expert)}</td><td>{r.project}</td><td><span className={r.state}>{states[r.state]}</span></td><td>{new Date(r.stamp).toLocaleString('ar-SA-u-ca-gregory',{timeZone:'Asia/Riyadh'})}</td></tr>)}
{!rows.length&&<tr><td colSpan={5}>سيظهر هنا كل تغيير تحفظه المنظومة.</td></tr>}
</tbody></table></div></section>}
 </>}
 {palette&&<div className="shade top" onClick={()=>PA(false)}><article role="dialog" aria-modal="true" aria-label="بحث سريع" className="palette" onClick={e=>e.stopPropagation()}>
<input autoFocus placeholder="ابحث عن خبير أو مهمة أو مشروع أو قسم…" value={pq} onChange={e=>PQ(e.target.value)} onKeyDown={e=>{if(e.key==='Escape')PA(false)}}/>
<div className="palist">
{tabs.map((v,i)=>(!pq||v.includes(pq))&&<button key={v} onClick={()=>{PA(false);go(i)}}>قسم · {v}</button>)}
{roles.map((e,i)=>(!pq||names[i].includes(pq)||e.title.toLowerCase().includes(pq.toLowerCase()))&&<button key={e.id} onClick={()=>{PA(false);person(i)}}>خبير · {names[i]}<small>{e.title}</small></button>)}
{current.filter((r:any)=>pq&&r.title.includes(pq)).slice(0,8).map((r:any)=><button key={r.task} onClick={()=>{PA(false);M({r})}}>مهمة · {r.title}<small>{r.project} · {states[r.state]}</small></button>)}
{Object.keys(cfg.projects).filter(k=>!pq||k.includes(pq)).map(k=><button key={k} onClick={()=>{PA(false);P(k);go(2)}}>مشروع · {k}</button>)}
<button onClick={()=>{PA(false);add(0,'','service')}}>طلب خدمة جديد من فريق الخبراء</button>
</div></article></div>}
{toast&&<div className="toast" role="status">{toast}</div>}
{tab===8&&<><section><h3>الموصلات المربوطة</h3><p>المشاريع وربط الريبو في صفحة «مشاريعنا» بالقائمة الرئيسية. هنا إعدادات المنظومة وربط مزودي MCP فقط.</p>
<h3>مزودو MCP — ربط الوكلاء بالمنظومة</h3>
<p>ولّد توكن باسم كل مزود أو منفذ ‏(Muse، Codex، Claude…) واربطه مباشرة بنقطة MCP. التوكن يظهر مرة واحدة ويحفظ في الخادم مشفرا بالهاش فقط. صلاحية القراءة للمراقبة، والكتابة لإطلاق خطوط عمل الخبراء والتحكم بالمهام.</p>
<div className="tablewrap"><table className="table"><thead><tr><th>الموصل</th><th>الصلاحية</th><th>أُنشئ</th><th>آخر استخدام</th><th>الحالة</th><th></th></tr></thead><tbody>
{(cfg.mcp?.providers||[]).map((v:any)=><tr key={v.id}><td><b>{v.name}</b></td><td>{v.scopes.includes('write')?'قراءة وكتابة':'قراءة فقط'}</td><td>{new Date(v.stamp).toLocaleDateString('ar-SA-u-ca-gregory')}</td><td>{v.last_used?ago(v.last_used):'لم يستخدم بعد'}</td><td><span className={v.last_used?'done':'review'}>{v.last_used?'سبق الاتصال':'بانتظار أول اتصال'}</span></td><td><button onClick={()=>saveMcp({action:'remove',id:v.id})}>إلغاء الربط</button></td></tr>)}
{!(cfg.mcp?.providers||[]).length&&<tr><td colSpan={6}>لا موصلات مربوطة بعد.</td></tr>}
</tbody></table></div>
{!(cfg.mcp?.providers||[]).length&&<p>لا مزودين مربوطين بعد. ابدأ بتوليد توكن باسم Muse بصلاحية كتابة.</p>}
<form onSubmit={e=>{e.preventDefault();saveMcp(Object.fromEntries(new FormData(e.currentTarget)));e.currentTarget.reset()}}>
<label>اسم المزود أو المنفذ<input required name="name" maxLength={60} placeholder="Muse"/></label>
<label>الصلاحية<select name="scopes"><option value="write">قراءة وكتابة — تحكم كامل بالمهام وخطوط العمل</option><option value="read">قراءة فقط — مراقبة</option></select></label>
<button className="primary" disabled={busy}>توليد توكن الربط</button></form>
{newToken&&<><p role="alert">توكن {newToken.name} — انسخه الآن، لن يظهر مرة أخرى. أعطه للمزود عبر قناة آمنة لا في محادثة عامة.</p>
<pre>{newToken.token}</pre>
<p>إعداد الربط للمزود:</p>
<pre>{JSON.stringify({mcpServers:{'nx-engineering-core':{url:location.origin+'/mcp',headers:{Authorization:'Bearer '+newToken.token}}}},null,2)}</pre>
<button onClick={()=>NT(null)}>تم النسخ — إخفاء التوكن</button></>}
<details><summary>مراجعات نصية قديمة (اختياري، خارج مسار الخبراء)</summary><h3>ميزانيات المزودين</h3>{Object.keys(cfg.budgets||{}).length?Object.entries(cfg.budgets).map(([k,v]:any)=><div className="log" key={k}>{k} · صرف اليوم ${v.spent_today_usd} من ${v.daily_usd} · سقف الطلب ${v.per_request_usd}</div>):<p>لا ميزانيات مهيأة؛ أي مزود بلا ميزانية مرفوض افتراضيا.</p>}
<h3>مراجعة الذكاء الاصطناعي النصية</h3><p>{cfg.providers.join('، ')||'غير مستخدمة'}</p></details>
<p>الموصل المسجل لا يعني أنه ينفذ الآن. يعمل عميل MCP على استلام المهام عبر nx_work_claim وإبلاغ التقدم والنتائج. لا تسمح الأدوات بدمج أو نشر الكود.</p>
<a href={repo+'/blob/main/docs/COOLIFY.md'} target="_blank" rel="noreferrer">دليل الربط والتشغيل ←</a>
<h3>تعليمات الربط</h3>
<ol className="steps">
<li>ولّد توكن باسم المزود ‏(Muse، Codex، Claude…) واختر الصلاحية: قراءة للمراقبة، قراءة وكتابة لإطلاق خطوط عمل الخبراء والتحكم بالمهام والمشاريع.</li>
<li>انسخ التوكن فور ظهوره — يظهر مرة واحدة ويحفظ في الخادم بالهاش فقط — وأعطه للمزود عبر قناة آمنة، لا في محادثة عامة ولا في Git.</li>
<li>يربط المزود على نقطة MCP: <code dir="ltr">{location.origin}/mcp</code> بترويسة <code dir="ltr">Authorization: Bearer &lt;token&gt;</code> ‏(POST JSON-RPC، وGET بديل للشبكات التي تسقط POST).</li>
<li>الأدوات الأساسية: nx_status، nx_service_request، nx_work_claim، nx_work_progress، nx_work_finish، nx_learning. الكتابة تفرض من الخادم حسب صلاحية التوكن.</li>
<li>تحقق من نجاح الربط: يظهر الموصل في الجدول أعلاه بوقت استخدام محدث؛ هذا لا يثبت وجود منفذ يعمل باستمرار. إلغاء الربط يوقف التوكن فوراً.</li>
</ol></section></>}
  <footer>نسخة تجريبية خاصة · بيانات الفريق والخطة من لقطة المستودع · سجل المهام {connected?'متصل':'غير متصل'}</footer>
 </main>
 {modal&&<div className="shade" onClick={()=>M(null)}><article role="dialog" aria-modal="true" aria-label={modal.add?'طلب خدمة':selected?role(selected.id):r?r.title:'تفاصيل'} onClick={e=>e.stopPropagation()}><button className="close" onClick={()=>M(null)} aria-label="إغلاق"><X/></button>
 {error&&<p role="alert">{error}</p>}
 {modal.learning?<><h2>{modal.learning.title}</h2><p>{modal.learning.project} · {modal.learning.scope}</p><div className="learning-brief">{learningFields.map(([key,label])=><div key={key}><b>{label}</b><p>{modal.learning[key]||(key==='owner_summary'?modal.learning.summary:null)||'لم يوضح الخبير هذه المعلومة بعد.'}</p></div>)}<div><b>المصدر</b><p>{modal.learning.source||'غير موثق'}</p></div></div><p>الاعتماد يسمح بإعداد PR للمراجعة فقط، ولا يطبق تغيير تلقائي على المشاريع.</p>{modal.learning.status==='proposed'&&<><button className="primary" disabled={busy||!learningComplete(modal.learning)} onClick={()=>reviewLearning(modal.learning.id,'accepted-for-pr')}>اعتماد لإعداد PR</button><button disabled={busy} onClick={()=>reviewLearning(modal.learning.id,'dismissed')}>استبعاد</button>{!learningComplete(modal.learning)&&<p role="status">اطلب من المنفذ استكمال المعلومات قبل الاعتماد.</p>}</>}</>:modal.add&&mode==='service'?<><h2>طلب خدمة من الفريق</h2><p>حدد المشروع ووصف النتيجة. تختار المنظومة مسار العمل والخبراء تلقائيا.</p>{requestForm()}</>:modal.add?<form onSubmit={e=>{e.preventDefault();save(Object.fromEntries(new FormData(e.currentTarget)))}}><h2>كيف تريد التعامل مع الطلب؟</h2>
<label>طريقة العمل<select name="mode" value={mode} onChange={e=>A(e.target.value)}>
<option value="orchestrate">تنفيذ عبر فريق الخبراء (توزيع تلقائي)</option><option value="manual">تسجيل يدوي بلا تشغيل</option><option value="plan">توليد خطة فريق محلية</option><option value="scan">تشغيل فحص المستودع</option></select></label>
{mode==='scan'?<><p>يفحص آخر نسخة Git موجودة على الخادم وينشئ متابعات للنقاط غير المحسومة. لا يرسل الكود لأي مزود.</p>
{Object.keys(cfg.projects).length?<label>المستودع<select name="project">{Object.keys(cfg.projects).map(v=><option key={v}>{v}</option>)}</select></label>:<p role="alert">اربط مستودعا في إعدادات Coolify أولا.</p>}</>:<label>المشروع<input required name="project" maxLength={120} defaultValue={project||'NX Core'}/></label>}
{mode==='orchestrate'&&<><p>اطلب الخدمة فقط: المنظومة توزعها على الخبراء حسب نوع المهمة، كل خبير يقرأ دستور المشروع وسياقه ومهاراته، والمراحل تفتح تلقائيا تباعا. التنفيذ بفرع وPR، والتقدم يظهر حيا في مراقبة الوكلاء وملف كل خبير.</p><label>ملف المشروع<select name="profile">{cfg.profiles.map((v:string)=><option key={v}>{v}</option>)}</select></label><label>نوع المهمة<select name="flow">{Object.keys(flows).map(v=><option key={v}>{v}</option>)}</select></label></>}
{mode==='plan'&&<><p>يشغّل مخطط الفريق فقط. لا ينشئ مستودعا أو يكتب كودا.</p><label>ملف المشروع<select name="profile">{cfg.profiles.map((v:string)=><option key={v}>{v}</option>)}</select></label>
<label>المسار<select name="flow">{Object.keys(flows).map(v=><option key={v}>{v}</option>)}</select></label></>}
{mode==='provider'&&<><p>يرسل العنوان والملاحظة وتعليمات الخبير إلى المزود المختار فقط. لا تضف أسرارا أو بيانات عملاء.</p>{cfg.providers.length?<><label>المزود<select name="provider">{cfg.providers.map((v:string)=><option key={v}>{v}</option>)}</select></label><label><input type="checkbox" required name="consent" value="yes"/> أوافق على إرسال هذا الطلب وقد يستهلك رصيدا</label></>:<p role="alert">لا يوجد مزود مهيأ. لن يتم إرسال الطلب.</p>}</>}
<label>المهمة<input required name="title" maxLength={120} defaultValue={modal.title}/></label><label>الخبير<select name="expert" defaultValue={selected?.id}>{roles.map((x,i)=><option key={x.id} value={x.id}>{names[i]}</option>)}</select></label><label>ملاحظة<textarea name="note" maxLength={300}/></label><button className="primary" disabled={busy||!connected||(mode==='provider'&&!cfg.providers.length)||(mode==='scan'&&!Object.keys(cfg.projects).length)}>{({orchestrate:'إطلاق فريق الخبراء',manual:'تسجيل فقط',plan:'توليد الخطة',scan:'بدء الفحص',provider:'إرسال للمراجعة'} as any)[mode]}</button></form>
  :selected?<><div className="profilehead"><div className="avatar"><Desk i={modal.i} active={perfOf(selected.id)?.presence==='working'}/></div><div><small>{selected.title} · NX / {String(modal.i+1).padStart(2,'0')}</small><h2>{names[modal.i]}</h2>{(()=>{const pf=perfOf(selected.id);return <span className={'presence '+(pf?.presence||'idle')}><i/>{presence[pf?.presence||'idle']}{pf?' · آخر نشاط '+ago(pf.last_activity):' · لا نشاط مسجل بعد'}</span>})()}</div></div>
 {(()=>{const pf=perfOf(selected.id)||{done:0,open:0,events:0,overdue:0,avg_cycle_ms:null,projects:[],modes:{}};return <><div className="perfgrid">{[['مهام منجزة',pf.done],['قيد الإجراء',pf.open],['أحداث مسجلة',pf.events],['متأخرة',pf.overdue],['متوسط زمن الإنجاز',cycle(pf.avg_cycle_ms)],['مشاريع',pf.projects.join('، ')||'—']].map(([k,v])=><div key={String(k)}><small>{k}</small><strong>{v}</strong></div>)}</div>
 <span className="perfbar" role="img" aria-label="نسبة الإنجاز"><i style={{width:((pf.done+pf.open)?Math.round(100*pf.done/(pf.done+pf.open)):0)+'%'}}/></span>
 <p>طرق العمل: {Object.keys(pf.modes).length?Object.entries(pf.modes).map(([k,v]:any)=>`${({manual:'يدوي',plan:'مخطط',scan:'فحص Git',provider:'مزود ذكاء',followup:'متابعة',orchestrate:'خط عمل فريق'} as any)[k]||k} ${v}`).join(' · '):'لا مهام مسجلة بعد — سيظهر سجل العمل هنا عند الاستلام'}</p></>})()}
 <button className="primary" onClick={()=>add()}>طلب خدمة من الفريق</button><button onClick={()=>add(modal.i,'','manual')}>تسجيل متابعة يدوية</button>
 <h3>المهام الجارية والمنجزة</h3>{list.filter(t=>t.expert===selected.id).length?list.filter(t=>t.expert===selected.id).map(task):<p>لا مهام لهذا الخبير في السجل بعد.</p>}
 <h3>سجل الأحداث</h3>{rows.filter(t=>t.expert===selected.id).length?history(rows.filter(t=>t.expert===selected.id).slice(0,12)):<p>لا أحداث مسجلة بعد.</p>}
 <details><summary>مصادر التصميم المسندة ({sources.filter(s=>s.roles.includes(selected.id)).length})</summary><p>مصادر مرشحة للخبير وليست مكتبات مثبتة أو مستخدمة بالضرورة.</p>{sources.filter(s=>s.roles.includes(selected.id)).map(s=><div className="log" key={s.name}><a href={s.url} dir="ltr" target="_blank" rel="noreferrer">{s.name}</a><small>{s.status} · {s.scope}</small><p>{s.guidance}</p></div>)}</details><ExpertGuide key={selected.id} expert={selected}/></>
:r?<><small>{role(r.expert)} / {r.project}</small><h2>{r.title}</h2>{badge(r.state)}<p>{r.provider||({manual:'تسجيل يدوي',plan:'مخطط محلي',scan:'فحص Git محلي',followup:'متابعة آلية'} as any)[r.mode]}</p><pre>{r.note}</pre>{r.managed&&<p>{r.executor_name?'المنفذ: '+r.executor_name:'بانتظار استلام المنفذ عبر MCP'}{r.evidence?' · دليل التنفيذ مسجل':''}</p>}{r.instruction_snapshot&&<details><summary>التعليمات الفعلية المستخدمة عند الاستلام</summary><p>إصدار الخبير: {r.instruction_snapshot.version.role}</p><small dir="ltr">{r.instruction_snapshot.version.sha256}</small><pre dir="ltr">{r.instruction_snapshot.text}</pre></details>}{r.acceptance_brief&&<div className="acceptance-panel"><h3>معايير القبول والتحقق</h3><span className="badge">{gateLabels[r.acceptance_gate?.status]||'بانتظار الدليل'}</span><p>المستودع: {r.acceptance_brief.target?.repo}</p>{r.acceptance_brief.target?.reuse_source&&<p>المصدر للقراءة فقط: {r.acceptance_brief.target.reuse_source.repo} · {r.acceptance_brief.target.reuse_source.locator} · {r.acceptance_brief.target.reuse_source.asset_type}</p>}{r.acceptance_brief.target?.surface_hint&&<p>السطح المطلوب: {r.acceptance_brief.target.surface_hint}</p>}<details><summary>عرض الإحاطة التلقائية والمعايير</summary><p>{r.acceptance_brief.instruction}</p><ul>{r.acceptance_brief.checks?.map((c:any)=><li key={c.id}>{c.instruction}</li>)}</ul></details>{r.acceptance_gate?.status==='awaiting_deployment_verification'&&<><p role="status">انتهى تحقق ما قبل النشر. لا يعتبر النشر متحققا حتى يسجل دليل البيئة المنشورة.</p><details><summary>تسجيل تحقق بعد النشر (إفادة المالك)</summary><form onSubmit={e=>{e.preventDefault();verifyDeployment(r,new FormData(e.currentTarget))}}><label>البيئة<select name="environment" defaultValue={r.acceptance_brief.target?.environment||'staging'}><option value="staging">Staging</option><option value="production">Production</option></select></label><label>رابط السطح المنشور<input type="url" required name="url" dir="ltr" defaultValue={r.acceptance_brief.target?.url||''}/></label><label>معرف Git للنسخة المنشورة<input required name="revision" dir="ltr" pattern="(?:[a-fA-F0-9]{40}|[a-fA-F0-9]{64})" placeholder={r.acceptance_gate.candidate_revision||'Full Git SHA'}/></label><label>الدليل الفعلي<textarea required name="evidence" maxLength={2000} placeholder="ما الذي تحققت منه في البيئة المنشورة؟ رابط الدليل أو وصف نتيجة الاختبار"/></label><label><input type="checkbox" name="observed" value="yes" required/> تحققت فعليا من الصفحة والنسخة المنشورة</label><button className="primary" disabled={busy}>تسجيل إفادتي (لا ينشر المشروع)</button></form></details></>}{r.acceptance&&<details><summary>الدليل المسجل من المنفذ</summary><p>السطح: {r.acceptance.surface||'غير مؤكد'} · السياق: {({matched:'مطابق',unclear:'غير واضح',mismatch:'غير مطابق'} as any)[r.acceptance.context_status]||r.acceptance.context_status}</p>{r.acceptance.clarification&&<p role="alert">{r.acceptance.clarification}</p>}{r.acceptance.revision&&<p dir="ltr">{r.acceptance.revision}</p>}{r.acceptance.checks?.map((c:any)=><div key={c.id}><b>{c.id} — {({pass:'ناجح حسب التقرير',fail:'فشل','not-applicable':'غير منطبق'} as any)[c.status]}</b><p>{c.evidence}</p></div>)}{r.acceptance.artifact&&<p>{r.acceptance.artifact.environment} · {r.acceptance.artifact.url} · {r.acceptance.artifact.evidence}</p>}</details>}{r.acceptance_gate?.artifact&&<p>إفادة التحقق بعد النشر: {r.acceptance_gate.artifact.environment} · {r.acceptance_gate.artifact.url} · {r.acceptance_gate.artifact.evidence}</p>}{r.acceptance_gate?.verification&&<small>مصدر التحقق: {({'provider-reported':'إفادة المنفذ','owner-reported':'إفادة المالك','not-observed':'لم يتم رصده'} as any)[r.acceptance_gate.verification]||r.acceptance_gate.verification}</small>}</div>}{r.design_policy&&<div className="design-evidence"><h3>اختيار مصادر التصميم</h3>{r.design_review?<><p>{r.design_review.selection_reason}</p><small>دليل الخبير المقدم (بانتظار تحقق المراجع)</small><pre>{r.design_review.project_evidence}</pre>{r.design_review.considered.map((c:any)=><div className="log" key={c.source}><b dir="ltr">{c.source}</b><small>{{applied:'مستخدم فعليا حسب التقرير',reference:'مرجع تصميم','not-applicable':'غير مناسب',deferred:'مؤجل'}[c.decision as string]||c.decision}</small><p>{c.reason}</p>{c.decision==='applied'&&<pre>{[c.component,c.revision,c.license,c.implementation_evidence].join('\n')}</pre>}</div>)}</>:<><p>يتطلب إتمام هذه المهمة تقرير اختيار المصادر ودليل الاستخدام.</p><details><summary>المصادر المرشحة ({r.design_policy.candidates.length})</summary>{r.design_policy.candidates.map((c:any)=><div className="log" key={c.name}><a href={c.url} target="_blank" rel="noreferrer" dir="ltr">{c.name}</a><small>{c.status} · {c.scope}</small></div>)}</details></>}</div>}{(r.managed?r.state==='blocked':next[r.state].length>0)&&<form onSubmit={e=>{e.preventDefault();save({...Object.fromEntries(new FormData(e.currentTarget)),task:r.task,seq:r.seq})}}><label>الانتقال إلى<select name="state">{(r.managed?['open']:next[r.state]).map((s:string)=><option key={s} value={s}>{states[s]}</option>)}</select></label><label>{r.managed?'مرجع التحقق من الفرع والنتائج قبل إعادة الاستلام':'سبب الانتقال أو مرجع الإثبات'}<input required name="note" maxLength={300}/></label><button className="primary" disabled={busy}>تسجيل القرار</button></form>}
 {r.pipeline&&<><h3>خط عمل الفريق</h3><div className="stages">{current.filter((x:any)=>x.pipeline===r.pipeline).sort((a:any,b:any)=>a.stage-b.stage).map((s:any)=><button key={s.task} className={'stage '+s.state} onClick={()=>M({r:s})}><i/>{role(s.expert)}<small>{states[s.state]}</small></button>)}</div></>}
 <button className="download" onClick={()=>{let a=document.createElement('a');a.href=URL.createObjectURL(new Blob([JSON.stringify({task:r,role:roles.find(e=>e.id===r.expert),mode:'read-only',permissions:[],instruction:'Report observations, evidence, unknowns and retest steps. No external actions.'},null,2)]));a.download='NX-brief.json';a.click();URL.revokeObjectURL(a.href)}}><Download size={16}/>تصدير موجز للخبير</button>{history(rows.filter(t=>t.task===r.task))}</>
 :modal.item?<><h2>{modal.item.name}</h2><pre>{JSON.stringify(modal.item.info,null,2)}</pre>{modal.item.info.url&&<a href={modal.item.info.url} target="_blank" rel="noreferrer">فتح المصدر ↗</a>}</>
 :<><small>{modal.id}</small><h2>{modal.title}</h2>{badge(modal.status)}<p>{role(modal.owner)}</p><pre>{modal.test}</pre><button className="primary" onClick={()=>add(roles.findIndex(r=>r.id===modal.owner),modal.title)}>اختيار طريقة المتابعة</button></>}
 </article></div>}
 </div>
}
