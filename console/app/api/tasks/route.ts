import {eq,and,desc} from 'drizzle-orm'
import {getChatGPTUser} from '../../chatgpt-auth'
import {getDb} from '../../../db'
import {events} from '../../../db/schema'
import catalog from '../../catalog.json'
export const dynamic='force-dynamic'
const reply=(data:unknown,status=200)=>Response.json(data,{status,headers:{'Cache-Control':'private, no-store'}})
const next:Record<string,string[]>={open:['review','blocked'],review:['done','blocked','open'],blocked:['open'],done:['open']}
export async function GET(){
 const user=await getChatGPTUser()
 if(!user)return reply([],401)
 const rows=await getDb().select().from(events).where(eq(events.owner,user.userId)).orderBy(desc(events.stamp),desc(events.seq))
 return reply(rows.map(({owner,...rest})=>rest))
}
export async function POST(req:Request){
 const user=await getChatGPTUser()
 if(!user)return reply({},401)
 if(req.headers.get('x-nx')!=='console'||req.headers.get('sec-fetch-site')==='cross-site')return reply({},403)
 if((Number(req.headers.get('content-length'))||0)>8000)return reply({},413)
 const data:any=await req.json().catch(()=>null)
 if(!data||typeof data.note!=='string'||data.note.length>300)return reply({},400)
 const db=getDb(),owner=user.userId,stamp=Date.now(),note=data.note.trim()
 if(!data.task){
  const {title,project,expert}=data
  if(![title,project].every(v=>typeof v==='string'&&v.trim()&&v.length<=120)||!catalog.roles.some(r=>r.id===expert))return reply({},400)
  await db.insert(events).values({owner,stamp,title:title.trim(),project:project.trim(),expert,task:crypto.randomUUID(),seq:1,state:'open',note})
 }else{
  if(typeof data.task!=='string'||!note)return reply({},400)
  const [old]=await db.select().from(events).where(and(eq(events.owner,owner),eq(events.task,data.task))).orderBy(desc(events.seq)).limit(1)
  if(!old||old.seq!==data.seq||!next[old.state]?.includes(data.state))return reply({},409)
  const inserted=await db.insert(events).values({...old,seq:old.seq+1,stamp,note,state:data.state}).onConflictDoNothing().returning()
  if(!inserted.length)return reply({},409)
 }
 return reply({ok:true})
}
