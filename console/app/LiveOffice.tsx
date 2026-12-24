"use client"

import {useEffect,useMemo,useRef,useState} from 'react'
import './live-office.css'

export type LiveOfficeRole = {id:string; name:string}
export type LiveOfficeTask = {
  task:string; expert:string; title:string; state:string; stamp:number
  note?:string; project?:string; seq?:number; stage?:number; provider?:string
  executor_name?:string; managed?:boolean; claim_until?:number; request_head?:boolean
}
export type LiveOfficeProps<T extends LiveOfficeTask> = {
  roles:LiveOfficeRole[]
  current:T[]
  focused?:T[]
  events?:T[]
  stale:boolean
  now:number
  visible:boolean
  onOpen:(roleId:string,task?:T)=>void
}

type Presence = 'working'|'assigned'|'waiting'|'review'|'blocked'|'unknown'|'idle'|'completed'
const PRESENCE:Record<Presence,string> = {
  working:'يعمل الآن',assigned:'جاهز للاستلام',waiting:'بانتظار مرحلة',
  review:'بانتظار مراجعة',blocked:'متوقف',unknown:'غير مؤكد',idle:'متاح',completed:'اكتمل'
}
const ROOMS=[
  {key:'leadership',name:'القيادة والمنتج',abbr:'01',ids:['technical-lead','product-manager','software-architect','government-integration-specialist']},
  {key:'design',name:'استوديو التصميم',abbr:'02',ids:['ui-ux-designer','creative-director','enterprise-ux','mobile-ux','landing-designer','design-system-engineer','motion-designer']},
  {key:'engineering',name:'الهندسة والتطوير',abbr:'03',ids:['frontend-engineer','backend-engineer','database-engineer','mcp-architect','devops-engineer']},
  {key:'quality',name:'الجودة والمعرفة',abbr:'04',ids:['cybersecurity-engineer','qa-engineer','code-reviewer','design-reviewer','documentation-engineer']}
] as const
const ALL_KNOWN=new Set<string>(ROOMS.flatMap(r=>[...r.ids] as string[]))
const DEVICE_COLORS=['#2C74B3','#4B7F82','#4B60A0','#B17158','#685E92','#54755A']
const CLOTHES=['#235B82','#35756C','#635F8C','#9E654F','#38718E','#6F7D92','#385A54']
const SKIN=['#AE7752','#D89E76','#805B47','#CEAA8F','#A76C50','#E2BA8E']
const HAIR=['#233342','#51392D','#342D2F','#3B4448','#2C2F35']

export function officePresence(task:LiveOfficeTask|undefined,stale:boolean,now:number):Presence {
  if(stale) return 'unknown'
  if(!task) return 'idle'
  if(task.state==='running'){
    // Only an unexpired, recorded managed claim provides affirmative presence.
    // Legacy running records or expired claims do not prove motion/activity.
    return task.managed===true&&typeof task.claim_until==='number'&&task.claim_until>now?'working':'unknown'
  }
  if(task.state==='open') return 'assigned'
  if(task.state==='queued'||task.state==='waiting') return 'waiting'
  if(task.state==='review') return 'review'
  if(task.state==='blocked') return 'blocked'
  if(task.state==='done') return 'completed'
  return 'unknown'
}

function chooseTask<T extends LiveOfficeTask>(id:string,current:T[],focused:T[],stale:boolean,now:number):T|undefined {
  const candidates=Array.from(new Map([...focused,...current].filter(t=>t.expert===id).map(t=>[t.task,t])).values())
    .sort((a,b)=>b.stamp-a.stamp||(b.seq??0)-(a.seq??0))
  const preferred=new Set(focused.map(t=>t.task))
  const confirmed=candidates.filter(t=>officePresence(t,stale,now)==='working')
  return confirmed.find(t=>preferred.has(t.task))||confirmed[0]||
    candidates.find(t=>preferred.has(t.task)&&t.state!=='done')||
    candidates.find(t=>t.state!=='done')||
    candidates.find(t=>preferred.has(t.task)&&t.state==='done')
}

function stateDescription(presence:Presence,task:LiveOfficeTask|undefined,stale:boolean){
  if(stale) return task?'آخر سجل: '+(task.note||task.title):'الاتصال بالسجل غير مؤكد'
  if(presence==='unknown') return 'لا يوجد استلام مؤكد الآن'
  if(presence==='idle') return 'لا مهام نشطة في النطاق المعروض'
  if(presence==='working') return task?.note||'استُلمت المهمة'
  if(presence==='blocked'||presence==='review'||presence==='completed') return task?.note||task?.title||PRESENCE[presence]
  return task?.title||PRESENCE[presence]
}

function lastActivity(stamp:number,now:number){
  const m=Math.max(0,Math.round((now-stamp)/60000))
  return m<1?'آخر نشاط: الآن':m<60?'آخر نشاط: قبل '+m+' دقيقة':m<1440?'آخر نشاط: قبل '+Math.round(m/60)+' ساعة':'آخر نشاط: قبل '+Math.round(m/1440)+' يوم'
}
function stableRoleIndex(id:string){return Array.from(id).reduce((n,c)=>(n*37+c.charCodeAt(0))>>>0,17)}

/** Original NX architectural vector desk. Person positions/typing follow claim state only. */
function Workstation({id,work,presence}:{id:string;work:boolean;presence:Presence}){
  const idx=stableRoleIndex(id),cloth=CLOTHES[idx%CLOTHES.length],skin=SKIN[idx%SKIN.length],hair=HAIR[(idx>>>4)%HAIR.length],device=DEVICE_COLORS[(idx>>>3)%DEVICE_COLORS.length]
  const isMobile=id==='mobile-ux', isVisual=id.includes('design')||id.includes('ux')||id==='creative-director',isDb=id==='database-engineer'
  const isDoc=id==='documentation-engineer'||id==='government-integration-specialist'
  return <svg className="nxo-desk-art" viewBox="0 0 138 96" aria-hidden="true" focusable="false">
    {/* Furniture sits on the shared room, not an individual floating card. */}
    <ellipse cx="72" cy="75" rx="41" ry="12" fill="#172e4c" opacity=".08"/>
    <path d="M22 29V14m96 15V14" stroke="#97a8ba" strokeWidth="4" strokeLinecap="round"/>
    <path d="M15 27h112" stroke="#c3d2df" strokeWidth="5" strokeLinecap="round"/>
    <rect x="20" y="25" width="102" height="38" rx="4" fill="#9caebc"/>
    <rect x="20" y="22" width="102" height="36" rx="4" fill="#f9f7ef" stroke="#b7c2c9"/>
    <path d="M28 58v10M114 58v10" stroke="#8195a6" strokeWidth="4" strokeLinecap="round"/>
    {/* Role-specific desk accessories and display content */}
    <rect x="37" y="21" width="67" height="27" rx="3" fill="#273e52"/>
    <rect x="40" y="24" width="61" height="21" rx="1.4" fill={work?'#132c45':'#617487'}/>
    {isVisual?<g opacity={work?'.95':'.5'}><rect x="44" y="28" width="17" height="13" rx="1" fill={device}/><path d="M64 28h31v4H64zm0 7h21v2H64zm0 4h26v2H64z" fill="#b6ddd8"/></g>:
     isDb?<g fill="#8ccdb7" opacity={work?'.95':'.5'}><ellipse cx="54" cy="29" rx="8" ry="3"/><path d="M46 30v9q8 6 16 0v-9q-8 5-16 0Z"/><path d="M68 29h26v3H68zm0 6h21v2H68zm0 5h14v1.7H68z"/></g>:
     <g stroke={work?'#8fdfc6':'#d5e1ea'} strokeWidth="1.8" strokeLinecap="round" opacity={work?'1':'.55'}><path d="M44 29h12m3 0h21m-31 5h22m4 0h21m-51 5h13m4 0h24"/></g>}
    {work&&<path className="nxo-screen-scan" d="M55 42h39" stroke="#e2fcef" strokeWidth="2" opacity=".12"/>}
    <path d="M70 48v3m-8 0h16" stroke="#8195a6" strokeWidth="2" strokeLinecap="round"/>
    <rect x="47" y="53" width="45" height="6" rx="1.5" fill="#bac8d0"/>
    <path d="M51 55h36M51 57h36" stroke="#ecf0f1" strokeWidth="1"/>
    {isMobile?<g><rect x="110" y="38" width="9" height="15" rx="2" fill="#2a4c65"/><rect x="111.5" y="40" width="6" height="10" rx="1" fill="#b0d1df"/></g>:
     isDoc?<g><rect x="106" y="36" width="12" height="15" rx="1" fill="#fff" stroke="#bdc5c9"/><path d="M108 39h7m-7 3h7m-7 3h5" stroke="#859aab"/></g>:
     <g><circle cx="111" cy="43" r="5.5" fill="#a2b6c0"/><path d="M114 41q8 0 2 4" fill="none" stroke="#8c9ca9" strokeWidth="1.5"/></g>}
    <path d="M28 33q4-10 8 0m-5-2q-7-6-8 1m9 0q5-9 7-3" stroke="#57927b" strokeWidth="1.8" strokeLinecap="round" fill="none"/>
    <path d="M25 32h9l-1 7h-7Z" fill="#bf9b76"/>
    {/* A single person, moving to the chair on an actual claim transition. */}
    <rect className="nxo-chair" x="56" y="66" width="31" height="22" rx="8" fill="#28445e"/>
    <path d="M71 87v5m-8 0h16" stroke="#38516a" strokeWidth="2.6" strokeLinecap="round"/>
    <g className="nxo-person" data-working={work?'true':'false'}>
      <path className="nxo-standing-legs" d="M65 76l-1 10m12-10 1 10" stroke="#32485d" strokeWidth="5" strokeLinecap="round"/>
      <path d="M56 72q-2-13 7-16h16q9 4 7 16l-5 8H61Z" fill={cloth}/>
      <path d="M59 73l-1-10m25 10 1-10" stroke={cloth} strokeWidth="7" strokeLinecap="round"/>
      <g className="nxo-arms">
        <path d="M59 66l-9-8m33 8 5-8" stroke={skin} strokeWidth="4.6" strokeLinecap="round"/>
      </g>
      <circle cx="71" cy="58" r="9.4" fill={skin}/>
      {idx%3===0?<path d="M61 56q-2-10 10-11 12 0 11 12l-5-4-7 1-6-2Z" fill={hair}/>:
       idx%3===1?<path d="M61 58q-5-13 9-14 13-1 11 14-6-6-13-7l-5 6Z" fill={hair}/>:
       <path d="M61 57q-2-12 10-12 12 0 10 12l-4-5h-13Z" fill={hair}/>}
      <path d="M67 58h1m7 0h1" stroke="#39333a" strokeWidth="1.2" strokeLinecap="round"/>
      {idx%4===0&&<g stroke="#273e52" strokeWidth="1.1" fill="none"><rect x="64" y="56" width="5" height="4" rx="1.4"/><rect x="73" y="56" width="5" height="4" rx="1.4"/><path d="M69 58h4"/></g>}
    </g>
    {presence==='working'&&<circle cx="118" cy="26" r="3.4" fill="#0b916d" stroke="#fff" strokeWidth="1.5"/>}
    {presence==='blocked'&&<path d="M117 20l5 9h-10Z" fill="#b74345"/>}
  </svg>
}

const eventKey=(e:LiveOfficeTask)=>e.task+':'+(e.seq??e.stamp)
const compareEvents=(a:LiveOfficeTask,b:LiveOfficeTask)=>a.stamp-b.stamp||(a.seq??0)-(b.seq??0)

/** Observes the existing journal. Never requests or changes workflow state. */
export default function LiveOffice<T extends LiveOfficeTask>({roles,current,focused=[],events=[],stale,now,visible,onOpen}:LiveOfficeProps<T>){
  const root=useRef<HTMLDivElement>(null)
  const [inView,setInView]=useState(true)
  const [onlyActive,setOnlyActive]=useState(false)
  const [recent,setRecent]=useState<Record<string,{key:string;expert:string;label:string;stamp:number}>>({})
  const previous=useRef<{keys:Set<string>;state:Map<string,string>;ready:boolean}>({keys:new Set(),state:new Map(),ready:false})
  useEffect(()=>{
    if(!root.current||typeof IntersectionObserver==='undefined')return
    const observer=new IntersectionObserver(([entry])=>setInView(entry.isIntersecting),{threshold:0.02})
    observer.observe(root.current)
    return ()=>observer.disconnect()
  },[])
  // Pulse only for new state transitions on a known task or a newly received assignment.
  // Initial state and recovery refreshes seed the baseline, never replay old events.
  useEffect(()=>{
    const matching=new Set([...current,...focused].map(t=>t.task))
    const scoped=events.filter(e=>matching.has(e.task)).slice().sort(compareEvents)
    const seen=previous.current
    const incoming=new Map<string,T>()
    for(const e of scoped){
      const key=eventKey(e),prev=seen.state.get(e.task)
      if(!seen.keys.has(key)&&seen.ready&&!stale&&visible&&inView&&Date.now()-e.stamp>=-1000&&Date.now()-e.stamp<10000&&prev!==e.state){
        if(e.state==='open'||e.state==='done'||e.state==='review'||e.state==='blocked'||officePresence(e,false,Date.now())==='working')incoming.set(e.expert,e)
      }
      seen.keys.add(key);seen.state.set(e.task,e.state)
    }
    seen.ready=!stale&&visible&&inView
    // Bound memory; current/event journal snapshots supply the baseline on each refresh.
    if(seen.keys.size>10000)seen.keys=new Set(scoped.map(eventKey))
    if(stale||!visible||!inView){setRecent(r=>Object.keys(r).length?{}:r);return}
    if(incoming.size){
      const latest=Object.fromEntries(Array.from(incoming,([id,entry])=>[id,{key:eventKey(entry),expert:id,label:PRESENCE[officePresence(entry,false,Date.now())],stamp:entry.stamp}]))
      setRecent(latest)
    }
  },[events,current,focused,stale,visible,inView])
  useEffect(()=>{
    if(!Object.keys(recent).length)return
    const timer=window.setTimeout(()=>setRecent({}),2800)
    return ()=>window.clearTimeout(timer)
  },[recent])
  const tasks=useMemo(()=>new Map(roles.map(r=>[r.id,chooseTask(r.id,current,focused,stale,now)])),[roles,current,focused,stale,now])
  const roleById=new Map(roles.map(r=>[r.id,r]))
  const rooms=ROOMS.map(r=>({key:r.key,name:r.name,ids:[...r.ids].filter(id=>roleById.has(id))}))
  // New expert roles remain visible automatically without touching this component.
  const extra=roles.filter(r=>!ALL_KNOWN.has(r.id))
  const groups=[...rooms,...(extra.length?[{key:'additional',name:'خبرات إضافية',ids:extra.map(r=>r.id)}]:[])].filter(r=>r.ids.length)
  const presenceCount=(p:Presence)=>roles.filter(r=>officePresence(tasks.get(r.id),stale,now)===p).length
  const working=presenceCount('working'),assigned=presenceCount('assigned'),waiting=presenceCount('waiting')
  const isAnimated=visible&&inView&&!stale
  const activeCount=roles.filter(r=>{const p=officePresence(tasks.get(r.id),stale,now);return p!=='idle'&&p!=='completed'}).length
  const announcement=Object.values(recent).map(e=>roleById.get(e.expert)?.name+' — '+e.label).join(' · ')
  return <div ref={root} className="nx-live-office" data-motion={isAnimated?'running':'paused'} dir="rtl">
    <div className="nxo-toolbar">
      <div className="nxo-toolbar-title"><span className="nxo-logo" aria-hidden="true">NX</span><div><strong>المكتب الهندسي</strong><small>{roles.length} خبير · {groups.length} أقسام{!stale?' · '+working+' يعمل الآن · '+assigned+' مسندة · '+waiting+' بانتظار مرحلة':''}</small></div></div>
      <div className="nxo-toggle" aria-label="طريقة عرض الخبراء">
        <button type="button" aria-pressed={!onlyActive} onClick={()=>setOnlyActive(false)}>الكل</button>
        <button type="button" aria-pressed={onlyActive} onClick={()=>setOnlyActive(true)}>نشط ({stale?'—':activeCount})</button>
      </div>
    </div>
    {stale&&<div className="nxo-notice" role="status">الاتصال غير مؤكد؛ تُعرض آخر حالة مسجلة دون حركة.</div>}
    <div className="nxo-building" aria-label="مخطط المكتب وأماكن الخبراء">
      {groups.map(group=>{
        const ids=group.ids.filter(id=>!onlyActive||!['idle','completed'].includes(officePresence(tasks.get(id),stale,now)))
        const liveCount=group.ids.filter(id=>officePresence(tasks.get(id),stale,now)==='working').length
        return <div role="group" className={'nxo-room nxo-room-'+group.key} key={group.key} aria-label={group.name}>
          <div className="nxo-room-header"><h4>{group.name}</h4><small>{stale?'—':liveCount+' / '+group.ids.length}</small></div>
          <div className="nxo-window-band" aria-hidden="true"><i/><i/><i/></div>
          <div className="nxo-stations">
          {ids.map(id=>{
            const expert=roleById.get(id)!,task=tasks.get(id),presence=officePresence(task,stale,now),live=presence==='working',handoff=isAnimated?recent[id]:undefined
            return <button type="button" className={'nxo-station nxo-'+presence} key={id} data-presence={presence} onClick={()=>onOpen(id,task)} aria-label={expert.name+' — '+PRESENCE[presence]+' — '+(task?.title||'لا مهام نشطة')+(task?.note?' — '+task.note:'')+(task?' — '+lastActivity(task.stamp,now):'')}>
              <span className="nxo-activity" title={stateDescription(presence,task,stale)}>{stateDescription(presence,task,stale)}</span>
              <span className="nxo-workstation">
                <Workstation id={id} work={live} presence={presence}/>
                {handoff&&<span key={handoff.key} className="nxo-handoff" aria-hidden="true">{handoff.label}</span>}
              </span>
              <span className="nxo-name">{expert.name}</span>
              <span className="nxo-state">{live&&isAnimated?<span className="nxo-live-indicator" aria-hidden="true"><i/><b/><b/><b/></span>:<i aria-hidden="true"/>}{PRESENCE[presence]}</span>
              {task&&<span className="nxo-task-title" dir="auto" title={task.title}>{task.title}</span>}
              {task?.note&&task.note!==task.title&&<span className="nxo-progress-note" dir="auto" title={task.note}>{task.note}</span>}
              {task&&<span className="nxo-last-activity">{lastActivity(task.stamp,now)}</span>}
              {task&&(task.executor_name||task.project)&&<span className="nxo-context" dir="auto" title={[task.project,task.executor_name].filter(Boolean).join(' · ')}>{[task.project,task.executor_name].filter(Boolean).join(' · ')}</span>}
            </button>
          })}
          {!ids.length&&<div className="nxo-empty-room">لا يوجد عمل نشط في القسم</div>}
          </div>
          <div className="nxo-entry" aria-hidden="true"><i/><i/></div>
        </div>
      })}
      <div className="nxo-corridor" aria-hidden="true"><span/><i/><i/><i/><span/></div>
    </div>
    <div className="nxo-foot">
      <div className="nxo-legend">{(['working','assigned','waiting','review','blocked','completed','unknown','idle'] as const).map(p=><span className={'nxo-'+p} key={p}><i/>{PRESENCE[p]}</span>)}</div>
      <small>تعرض الحركة استلام التنفيذ المؤكد؛ النص من سجل العمل، وليس أفكاراً خاصة.</small>
    </div>
    <div className="nxo-sr" aria-live="polite" aria-atomic="true">{announcement}</div>
  </div>
}
