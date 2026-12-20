const assert = require('node:assert/strict')
const normalize = require('../design/events.js')
const r = {id:'1',project:'a',task:'B',expert:'D',at:'2026-01-01T08:00:00Z',summary:'Review',state:'running'}
assert.equal(normalize([r,r]).length,1)
assert.equal(normalize([r,{...r,project:'b'}]).length,2)
assert.throws(()=>normalize([r,{...r,state:'failed'}]))
assert.throws(()=>normalize([{...r,state:'accepted'}]))
assert.throws(()=>normalize([{...r,at:'unknown'}]))
assert.equal(normalize([r,{...r,id:'2',at:'2026-02-01T08:00:00Z'}])[0].id,'2')
assert.equal(normalize({revision:'a',evidence:'paths-only',controls:[{owner:'x',control:'y',next_action:'review',state:'unknown',paths:[]} ]})[0].state,'unknown')
const report = {schema:1,revision:'abc',evidence:'content-signals',controls:[
  {control:'api',owner:'reviewer',gate:'review',state:'candidate',next_action:'inspect',evidence:[{path:'docs/api.md',lines:[1,3]}]}]}
assert.equal(normalize(report)[0].proof,'docs/api.md · L1, L3')
report.controls[0].evidence[0].lines = [-1]
assert.throws(()=>normalize(report))
assert.throws(()=>normalize([{...r,state:'passed'}]))
assert.equal(normalize([{...r,state:'passed',proof:'run 123'}])[0].state,'passed')
for(const state of ['open','review'])assert.equal(normalize([{...r,state}])[0].state,state)
