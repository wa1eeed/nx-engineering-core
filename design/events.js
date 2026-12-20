// Read only sanitized snapshots. Never evaluate or fetch payloads.
function normalize(input) {
  const valid = v => typeof v === "string" && v.trim() && v.length <= 1500
  if (input?.evidence === "content-signals" && input.schema === 1 &&
      valid(input.revision) && Array.isArray(input.controls) && input.controls.length <= 100) {
    const observations = input.controls.map(c => {
      if (!Array.isArray(c.evidence) || !["release","review"].includes(c.gate) ||
          !valid(c.next_action) || (c.state === "candidate") !== Boolean(c.evidence.length))
        throw Error("Invalid control")
      const paths = c.evidence.map(e => {
        if (!valid(e.path) || !Array.isArray(e.lines) || !e.lines.length ||
            !e.lines.every(n => Number.isSafeInteger(n) && n > 0)) throw Error("Invalid reference")
        return e.path + " · L" + e.lines.join(", L")
      })
      return {...c, paths, next_action:c.gate + " · " + c.next_action}
    })
    return normalize({...input, evidence:"paths-only", controls:observations})
  }
  if (input?.evidence === "paths-only" && valid(input.revision) &&
      Array.isArray(input.controls) && input.controls.length <= 100) {
    return input.controls.map(c => {
      if (!valid(c.control) || !valid(c.owner) || !valid(c.next_action) ||
          !["candidate","unknown"].includes(c.state) || !Array.isArray(c.paths) ||
          !c.paths.every(valid)) throw Error("Invalid observation")
      return {project:input.revision, task:c.control, expert:c.owner, at:"—",
        state:c.state, summary:c.next_action, proof:c.paths.slice(0,5).join(" · ")}
    })
  }
  if (!Array.isArray(input) || input.length > 2000) throw Error("Invalid snapshot")
  const seen = new Map()
  for (const r of input) {
    if (![r.id,r.project,r.task,r.at,r.expert,r.summary].every(valid) ||
        !/^\d{4}-\d{2}-\d{2}T.*Z$/.test(r.at) || !Number.isFinite(Date.parse(r.at)) ||
        !["open","review","running","passed","accepted","blocked","failed","unknown"].includes(r.state) ||
        (r.state === "passed" && !valid(r.proof)) ||
        (r.state === "accepted" && (!valid(r.proof) || !valid(r.reviewer))) ||
        (r.proof !== undefined && !valid(r.proof)) ||
        (r.reviewer !== undefined && !valid(r.reviewer))) throw Error("Invalid event")
    const key = JSON.stringify([r.project,r.id])
    if (seen.has(key) && JSON.stringify(seen.get(key)) !== JSON.stringify(r))
      throw Error("Conflicting event")
    seen.set(key,r)
  }
  return [...seen.values()].sort((a,b)=>Date.parse(b.at)-Date.parse(a.at))
}
if (typeof module !== "undefined") module.exports = normalize
