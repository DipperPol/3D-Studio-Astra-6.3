// Text-only fixtures. Tests never touch a real project or create media.
import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import { spawnSync } from 'node:child_process';
import { fileURLToPath } from 'node:url';

const cli = fileURLToPath(new URL('../.agents/skills/astra-video/scripts/cut.mjs', import.meta.url));

function fixture(t) {
  const temp = fs.mkdtempSync(path.join(os.tmpdir(), 'astra-video-'));
  t.after(() => fs.rmSync(temp, {recursive:true, force:true}));
  const root = path.join(temp, 'work', 'rail');
  fs.mkdirSync(root, {recursive:true});
  const card = path.join(root, 'VIDEO.md');
  const log = path.join(root, 'video-log');
  const run = (command, event, expect=0) => {
    const {status, stdout, stderr} = spawnSync(process.execPath, [cli, command, root], {
      encoding:'utf8', input: event ? JSON.stringify(event) : undefined,
    });
    assert.equal(status, expect, command + '\n' + stdout + stderr);
    return stdout + stderr;
  };
  const save = (base, patch, expect=0) => run('save', {base, by:'lead', note:'Test decision', ...patch}, expect);
  const init = (overrides={}) => save(0, {by:'user',set:{
    brief:'One late train.', goal:'Read the deadline', delivery:'Five seconds', route:'Local',
    keep:'One silhouette', avoid:'No logo', test:'The clock is readable', version:'A',
    mode:'review', next:'Review the written treatment', open:[], ...overrides,
  }});
  const evidence = 'scene notes #1.txt';
  const review = () => {
    fs.writeFileSync(path.join(root,evidence), 'Checked text sample');
    save(1, {shown:[evidence],checked:'Read the written sample.'});
  };
  const approved = () => {
    init(); review(); save(2, {by:'user',approve:'Use A.'});
    run('check');
  };
  const at = n => JSON.parse(fs.readFileSync(path.join(log,String(n).padStart(6,'0')+'.json'),'utf8')).state;
  return {temp,root,log,card,run,init,save,review,approved,evidence,at};
}

test('planning only needs text and cannot be escalated by the lead', t => {
  const f = fixture(t);
  f.init({mode:'ideas',brief:'Только сюжет, без производства.',open:['Чем закончить?']});
  assert.match(f.run('show'),/Исходный замысел/);
  f.run('check',null,2);
  f.save(1,{set:{mode:'auto',open:[]}},1);
  f.save(1,{set:{mode:'review'}},1);
  f.save(1,{by:'user',set:{mode:'review',open:[],next:'Показать план'}});
  assert.equal(f.at(2).mode,'review');
});

test('each new process recovers the first request and the newest decisions', t => {
  const f = fixture(t); f.init();
  f.save(1,{by:'user',note:'Replace only the narration',set:{sound:'No narration',version:'B'}});
  assert.equal(f.at(2).brief,f.at(1).brief);
  assert.equal(f.at(2).keep,f.at(1).keep);
  assert.equal(f.at(2).avoid,'No logo');
  assert.match(f.run('show'),/No narration/);
  assert.equal(f.run('history').trim().split('\n').length,2);
});

test('stale base, rewriting the original request and unknown fields cannot clobber state', t => {
  const f=fixture(t); f.init();
  const original=fs.readFileSync(f.card,'utf8');
  f.save(0,{set:{next:'Stale update'}},1);
  f.save(1,{set:{brief:'Rewrite history'}},1);
  f.save(1,{set:{approval:'Forged'}},1);
  f.save(1,{set:{unknown:true}},1);
  assert.equal(fs.readFileSync(f.card,'utf8'),original);
  assert.equal(fs.readdirSync(f.log).length,1);
});

test('approval must be an author response to the actual version', t => {
  const f=fixture(t); f.init();
  f.save(1,{by:'user',approve:'Go'},1);
  f.review();
  f.run('check',null,2);
  f.save(2,{approve:'Go'},1);
  f.save(2,{by:'user',approve:'Go',set:{version:'B'}},1);
  f.save(2,{by:'user',approve:'Go',shown:[f.evidence]},1);
  f.save(2,{by:'user',approve:'Go',set:{open:['Which color?']}},1);
  f.save(2,{by:'user',approve:'Go'});
  assert.equal(f.at(3).approval,'Go');
  f.run('check');
});

test('an administrative update preserves approval but a creative change resets it', t => {
  const f=fixture(t); f.approved();
  f.save(3,{set:{next:'Review delivery instructions'}});
  f.run('check');
  f.save(4,{by:'user',set:{sound:'Replace voice only'}});
  assert.equal(f.at(5).approval,undefined);
  assert.equal(f.at(5).checked,undefined);
  assert.deepEqual(f.at(5).files,[]);
  assert.equal(f.at(5).keep,'One silhouette');
  assert.equal(f.at(3).approval,'Use A.');
  f.run('check',null,2);
});

test('changing or removing a file at a previously approved path is detected', t => {
  const f=fixture(t); f.approved();
  fs.writeFileSync(path.join(f.root,f.evidence),'A different text');
  f.run('show',null,2);
  f.run('check',null,2);
  f.save(3,{by:'user',approve:'Looks fine'},1);
  fs.unlinkSync(path.join(f.root,f.evidence));
  f.run('check',null,2);
});

test('newly shown files need a new check and approval', t => {
  const f=fixture(t); f.approved();
  f.save(3,{shown:[f.evidence]});
  assert.equal(f.at(4).approval,undefined);
  assert.equal(f.at(4).checked,undefined);
  f.run('check',null,2);
});

test('a delegated cut does not demand an unnecessary author approval', t => {
  const f=fixture(t); f.init({mode:'auto'}); f.review();
  f.run('check');
  f.save(2,{set:{open:['Which ending?']}});
  f.run('check',null,2);
});

test('restore only recreates a missing card and manual edits remain intact', t => {
  const f=fixture(t); f.init();
  const original=fs.readFileSync(f.card,'utf8');
  fs.unlinkSync(f.card);
  f.run('show',null,2);
  f.run('restore');
  assert.equal(fs.readFileSync(f.card,'utf8'),original);
  fs.writeFileSync(f.card,'Editorial notes');
  f.run('restore',null,1);
  f.save(1,{set:{next:'Discard edits'}},1);
  assert.equal(fs.readFileSync(f.card,'utf8'),'Editorial notes');
});

test('unrelated cards, traversal and other project files are rejected', t => {
  const f=fixture(t);
  fs.writeFileSync(f.card,'Unrelated');
  f.save(0,{set:{brief:'Test',next:'Next',mode:'auto',version:'A'}},1);
  assert.equal(fs.readFileSync(f.card,'utf8'),'Unrelated');
  fs.unlinkSync(f.card);
  f.init();
  fs.writeFileSync(path.join(f.temp,'other.txt'),'Out of scope');
  f.save(1,{shown:['../../other.txt']},1);
  f.save(1,{shown:['VIDEO.md']},1);
  for (const slug of ['rail','other']) {
    const dir=path.join(f.temp,'renders',slug);
    fs.mkdirSync(dir,{recursive:true});
    fs.writeFileSync(path.join(dir,'note.txt'),'Text');
  }
  f.save(1,{shown:['../../renders/other/note.txt']},1);
  f.save(1,{shown:['../../renders/rail/note.txt']});
  assert.equal(f.at(2).files[0].path,'../../renders/rail/note.txt');
});

test('a missing snapshot cannot silently skip a decision', t => {
  const f=fixture(t); f.init(); f.review();
  fs.unlinkSync(path.join(f.log,'000001.json'));
  f.run('show',null,1);
  f.save(2,{set:{next:'Next'}},1);
});

test('partial acceptance preserves the shown version without releasing the cut', t => {
  const f=fixture(t); f.init(); f.review();
  f.save(2,{by:'user',set:{confirmed:'Topic and lighting only',proposed:'An alternate ending'}});
  assert.equal(f.at(3).approval,undefined);
  assert.deepEqual(f.at(3).files,f.at(2).files);
  assert.match(f.run('show'),/Topic and lighting only/);
  f.run('check',null,2);
  f.save(3,{by:'user',approve:'Proceed with this cut.'});
  f.run('check');
});

test('a replaced proof cannot carry a prior approval into a new entry', t => {
  const f=fixture(t); f.approved();
  fs.writeFileSync(path.join(f.root,f.evidence),'A later take');
  const view=f.run('show',null,2);
  assert.doesNotMatch(view,/Author response/);
  assert.match(view,/Resolve discrepancies/);
  f.save(3,{set:{next:'Move on'}},1);
  f.save(3,{set:{version:'B'}});
  assert.equal(f.at(4).approval,undefined);
  assert.equal(f.at(4).files.length,0);
  assert.equal(f.at(3).approval,'Use A.');
  f.run('check',null,2);
});

test('returning to discussion retires the proof even if the filename is unchanged', t => {
  const f=fixture(t); f.approved();
  f.save(3,{by:'user',set:{mode:'ideas',next:'Talk about the process'}});
  assert.deepEqual(f.at(4).files,[]);
  assert.equal(f.at(4).approval,undefined);
  f.save(4,{by:'user',set:{mode:'review'}});
  f.save(5,{by:'user',approve:'Proceed'},1);
  f.run('check',null,2);
});

test('the published planning examples run in sequence as written', t => {
  const f=fixture(t);
  const doc=fs.readFileSync(new URL('../.agents/skills/astra-video/references/memory.md',import.meta.url),'utf8');
  const entries=[...doc.matchAll(/`{3}json\n([\s\S]*?)\n`{3}/gu)].map(m=>JSON.parse(m[1]));
  assert.equal(entries.length,2);
  for (const e of entries) f.run('save', e);
  assert.equal(f.at(2).brief,entries[0].set.brief);
  assert.equal(f.at(2).version,entries[1].set.version);
  f.run('check',null,2);
});
