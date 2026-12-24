// Tests the <script id="logic"> block of index.html. It must run without a page.
const test = require('node:test');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');

function load() {
  const html = fs.readFileSync(path.join(__dirname, 'index.html'), 'utf8');
  const code = html.match(/<script id="logic">([\s\S]*?)<\/script>/)[1];
  return new Function(code + '\nreturn { layout, demoState, fmtTokens, fmtCost, demoHome, demoJob, checkFile, checkProject, filterJobs, parseRoute, saveJob };')();
}

const task = (id, depends_on = [], owner = 'backend') => ({ id, owner, depends_on, status: 'queued', gate: 'pending' });
const eight = [
  task('T-001'), task('T-002'), task('T-003', ['T-001']), task('T-004', ['T-001', 'T-002']),
  task('T-005', ['T-001'], 'reviewer'), task('T-006', ['T-002'], 'reviewer'),
  task('T-007', ['T-003'], 'reviewer'), task('T-008', ['T-004'], 'reviewer'),
];

function noOverlap(nodes) {
  for (let i = 0; i < nodes.length; i++) {
    for (let j = i + 1; j < nodes.length; j++) {
      const a = nodes[i], b = nodes[j];
      const apart = a.x + a.w <= b.x || b.x + b.w <= a.x || a.y + a.h <= b.y || b.y + b.h <= a.y;
      assert.ok(apart, a.id + ' overlaps ' + b.id);
    }
  }
}
function dependentsToTheRight(tasks, result) {
  const at = Object.fromEntries(result.nodes.map(n => [n.id, n]));
  for (const t of tasks) for (const d of t.depends_on) if (at[d]) assert.ok(at[t.id].x > at[d].x, t.id + ' is not right of ' + d);
}

test('layout: eight tasks give eight nodes without overlap', () => {
  const r = load().layout(eight);
  assert.equal(r.nodes.length, 8);
  noOverlap(r.nodes);
  dependentsToTheRight(eight, r);
  for (const n of r.nodes) assert.ok(n.x + n.w <= r.width && n.y + n.h <= r.height);
});

test('layout: work that depends on a review is still right of it', () => {
  const tasks = [task('T-001'), task('T-002', ['T-001'], 'reviewer'), task('T-003', ['T-002']), task('T-004', ['T-003'], 'reviewer')];
  const r = load().layout(tasks);
  noOverlap(r.nodes);
  dependentsToTheRight(tasks, r);
});

test('layout: an unknown dependency gives no link and no error', () => {
  const r = load().layout([task('T-001', ['T-999'])]);
  assert.equal(r.nodes.length, 1);
  assert.deepEqual(r.links, []);
});

test('layout: an empty list works', () => {
  const r = load().layout([]);
  assert.deepEqual(r.nodes, []);
  assert.deepEqual(r.links, []);
});

test('layout: a dependency loop does not hang or crash', () => {
  const r = load().layout([task('T-001', ['T-002']), task('T-002', ['T-001'])]);
  assert.equal(r.nodes.length, 2);
  noOverlap(r.nodes);
});

const STATES = ['working', 'waiting', 'failed', 'blocked', 'retry', 'queued', 'done'];
const all = () => { const { demoState } = load(); return Array.from({ length: 61 }, (_, s) => demoState(s)); };

test('demoState: every state appears, with a retry and an approval', () => {
  const run = all();
  const seen = new Set(run.flatMap(s => [s.lead.state, ...s.tasks.map(t => t.state)]));
  assert.deepEqual([...seen].sort(), [...STATES].sort());
  assert.ok(run.some(s => s.tasks.some(t => t.gate === 'retry')));
  assert.ok(run.some(s => s.needs.some(n => n.kind === 'approval')));
});

test('demoState: eight tasks, ending with every task done or blocked', () => {
  const end = load().demoState(60);
  assert.equal(end.tasks.length, 8);
  for (const t of end.tasks) assert.ok(['done', 'blocked'].includes(t.state), t.id + ' is ' + t.state);
});

test('demoState: never more than two specialists working', () => {
  for (const s of all()) assert.ok(s.tasks.filter(t => ['working', 'waiting'].includes(t.state)).length <= 2, s.now);
});

test('demoState: each state has all contract fields', () => {
  const has = (o, keys, where) => { for (const k of keys) assert.notEqual(o[k], undefined, where + '.' + k); };
  const iso = /^\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d(Z|[+-]\d\d:\d\d)$/;
  const usage = (u, where) => {
    has(u, ['available', 'input', 'output', 'cache_write', 'cache_read', 'total', 'cost'], where);
    for (const k of ['input', 'output', 'cache_write', 'cache_read']) assert.ok(Number.isInteger(u[k]), where + '.' + k);
    assert.equal(u.total, u.input + u.output + u.cache_write + u.cache_read, where);
  };
  const uses = (list, where) => {
    for (const u of list) {
      assert.ok(['model', 'read', 'write', 'command', 'search', 'web', 'skill'].includes(u.kind), where);
      assert.ok(u.label.length <= 240 && iso.test(u.at), where);
    }
    assert.equal(new Set(list.map(u => u.kind + '|' + u.label)).size, list.length, where + ' repeats');
    for (let i = 1; i < list.length; i++) assert.ok(list[i - 1].at >= list[i].at, where + ' order');
  };
  for (const s of all()) {
    has(s, ['now', 'stopped', 'started', 'problem', 'needs', 'feed', 'agents', 'tasks', 'lead', 'job'], 'state');
    assert.match(s.now, iso);
    has(s.lead, ['state', 'action', 'since', 'at', 'uses', 'usage'], 'lead');
    usage(s.lead.usage, 'lead');
    uses(s.lead.uses, 'lead');
    usage(s.job.usage, 'job');
    assert.equal(s.job.usage.total, s.tasks.reduce((n, t) => n + t.usage.total, s.lead.usage.total));
    for (const t of s.tasks) {
      has(t, ['id', 'owner', 'input', 'done_when', 'depends_on', 'status', 'retries', 'files',
        'kind', 'column', 'state', 'gate', 'action', 'since', 'at', 'uses', 'usage'], t.id);
      assert.equal(t.kind, t.owner === 'reviewer' ? 'review' : 'work');
      const deps = s.tasks.filter(x => t.depends_on.includes(x.id));
      assert.equal(t.column, deps.length ? 1 + Math.max(...deps.map(x => x.column)) : 0, t.id);
      assert.equal(t.gate, t.status === 'retry' ? 'retry' : t.status === 'done' ? 'pass' : 'pending', t.id);
      usage(t.usage, t.id);
      uses(t.uses, t.id);
    }
    for (const a of Object.values(s.agents)) has(a, ['state', 'runs', 'task', 'action', 'since', 'at', 'last'], 'agent');
    for (const f of s.feed) has(f, ['t', 'ev', 'agent', 'text'], 'feed');
  }
});

test('demoState: times outside the run are clamped', () => {
  const { demoState } = load();
  assert.deepEqual(demoState(-5), demoState(0));
  assert.deepEqual(demoState(999), demoState(60));
});

test('fmtTokens', () => {
  const { fmtTokens } = load();
  assert.equal(fmtTokens(950), '950');
  assert.equal(fmtTokens(12400), '12.4k');
  assert.equal(fmtTokens(1200000), '1.2M');
  assert.equal(fmtTokens(0), '0');
  assert.equal(fmtTokens(999999), '1.0M');
});

test('fmtCost', () => {
  const { fmtCost } = load();
  assert.equal(fmtCost({ available: true, cost: 1.23 }), 'est. $1.23');
  assert.equal(fmtCost({ available: true, cost: null }), 'no price');
  assert.equal(fmtCost({ available: false, cost: null }), 'usage not available');
  assert.equal(fmtCost(undefined), 'usage not available');
});

/* ---- T-005: home screen, history and uploads ---- */
const RESULTS = ['running', 'done', 'blocked', 'stopped'];
const SUMMARY = ['id', 'project', 'name', 'started', 'ended', 'tasks', 'retries', 'result', 'usage'];

test('demoHome: six or more jobs, newest first, every result, two or more projects', () => {
  const home = load().demoHome();
  assert.ok(home.now && home.jobs.length >= 6);
  for (const j of home.jobs) assert.deepEqual(Object.keys(j).sort(), [...SUMMARY].sort(), j.id);
  for (let i = 1; i < home.jobs.length; i++) assert.ok(home.jobs[i - 1].started > home.jobs[i].started, home.jobs[i].id);
  assert.deepEqual([...new Set(home.jobs.map(j => j.result))].sort(), [...RESULTS].sort());
  assert.ok(new Set(home.jobs.map(j => j.project).filter(Boolean)).size >= 2);
  assert.ok(!home.projects.includes('_template'));
});

test('demoJob: every sample job opens and matches its summary', () => {
  const { demoHome, demoJob } = load();
  for (const summary of demoHome().jobs) {
    const job = demoJob(summary.id);
    for (const k of [...SUMMARY, 'instruction', 'state', 'files', 'approvals', 'brief']) assert.notEqual(job[k], undefined, summary.id + '.' + k);
    for (const k of SUMMARY) assert.deepEqual(job[k], summary[k], summary.id + '.' + k);
    for (const k of ['now', 'stopped', 'started', 'problem', 'needs', 'feed', 'agents', 'tasks', 'lead', 'job']) assert.notEqual(job.state[k], undefined, summary.id + '.state.' + k);
    assert.deepEqual(job.state.needs, []);
    assert.equal(job.state.tasks.length, summary.tasks);
    assert.equal(job.state.tasks.reduce((n, t) => n + t.usage.total, job.state.lead.usage.total), summary.usage.total);
    assert.equal(job.state.tasks.reduce((n, t) => n + t.retries, 0), summary.retries);
    for (const a of job.approvals) assert.ok(['APPROVED', 'REJECTED', 'USED'].includes(a.verdict) && a.at && a.id && a.action);
  }
});

test('demoJob: an unknown id gives null', () => {
  assert.equal(load().demoJob('nope'), null);
});

test('checkFile', () => {
  const { checkFile } = load();
  assert.equal(checkFile('drawing.PDF', 1000), null);
  assert.equal(checkFile('big.pdf', 50000000), null);
  for (const [name, bytes] of [['tool.exe', 10], ['files.zip', 10], ['noextension', 10], ['empty.pdf', 0], ['big.pdf', 50000001]]) {
    assert.equal(typeof checkFile(name, bytes), 'string', name + ' ' + bytes);
  }
});

test('checkProject', () => {
  const { checkProject } = load();
  assert.equal(checkProject('my-hmi'), null);
  assert.equal(checkProject('a'.repeat(40)), null);
  for (const name of ['', 'my hmi', '../x', '_template', 'a'.repeat(41)]) assert.equal(typeof checkProject(name), 'string', name);
});

test('filterJobs', () => {
  const { filterJobs } = load();
  const jobs = [
    { id: '1', name: 'IO list', project: 'Conveyor', result: 'done' },
    { id: '2', name: 'Alarm screen', project: 'hmi', result: 'blocked' },
    { id: '3', name: 'Conveyor drawing', project: null, result: 'done' },
  ];
  const ids = f => filterJobs(jobs, f).map(j => j.id);
  assert.deepEqual(ids({}), ['1', '2', '3']);
  assert.deepEqual(ids({ text: 'CONVEY' }), ['1', '3']);
  assert.deepEqual(ids({ text: 'alarm' }), ['2']);
  assert.deepEqual(ids({ text: 'convey', project: 'Conveyor', result: 'done' }), ['1']);
  assert.deepEqual(ids({ project: 'hmi', result: 'done' }), []);
  assert.deepEqual(ids({ text: 'zzz' }), []);
});

test('parseRoute', () => {
  const { parseRoute } = load();
  for (const hash of ['', '#home', '#other', '#job/', '#job/%']) assert.deepEqual(parseRoute(hash), { view: 'home' }, hash);
  assert.deepEqual(parseRoute('#live'), { view: 'live' });
  assert.deepEqual(parseRoute('#job/20261224-090000'), { view: 'job', id: '20261224-090000' });
});

test('saveJob: a failed file is reported, and a retry sends only that file', async () => {
  const { saveJob } = load();
  const sent = [], instructions = [];
  let broken = true;
  const api = {
    upload: async (project, f) => {
      sent.push(f.name);
      if (f.name === 'b.pdf' && broken) throw new Error('disk full');
      return { path: 'projects/' + project + '/inputs/' + f.name };
    },
    instruction: async (project, text) => { instructions.push(text); return { path: 'job.md', command: '/team-run ' + project + ' Follow job.md' }; },
  };
  const files = [{ name: 'a.pdf' }, { name: 'b.pdf' }, { name: 'c.pdf' }];
  const first = await saveJob(files, 'hmi', 'do it', api);
  assert.deepEqual(first.failed.map(f => [f.name, f.error]), [['b.pdf', 'disk full']]);
  assert.deepEqual(sent, ['a.pdf', 'b.pdf', 'c.pdf']);
  assert.deepEqual(instructions, []);
  broken = false;
  const second = await saveJob(files, 'hmi', 'do it', api);
  assert.deepEqual(sent.slice(3), ['b.pdf']);
  assert.deepEqual(instructions, ['do it']);
  assert.equal(second.command, '/team-run hmi Follow job.md');
  assert.deepEqual(second.files, ['a.pdf', 'b.pdf', 'c.pdf'].map(n => 'projects/hmi/inputs/' + n));
  await saveJob(files, 'conveyor', 'do it', api);
  assert.deepEqual(sent.slice(4), ['a.pdf', 'b.pdf', 'c.pdf']);
});
