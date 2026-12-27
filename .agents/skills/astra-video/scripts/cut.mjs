#!/usr/bin/env node
// Optional project memory for a single editor. Uses Node built-ins only.
import fs from 'node:fs';
import path from 'node:path';
import { createHash, randomUUID } from 'node:crypto';

const usage = 'node cut.mjs show|history|save|check|restore <project-dir>  (save reads JSON from stdin)';
const fields = {
  brief: ['Original request', 'Исходный замысел'],
  goal: ['What the viewer should understand', 'Что должен понять зритель'],
  delivery: ['Delivery', 'Формат и результат'],
  route: ['Production method', 'Способ работы'],
  refs: ['Reference decisions', 'Что берём из примеров'],
  beats: ['Story beats', 'События по времени'],
  look: ['Look and camera', 'Вид и камера'],
  sound: ['Sound', 'Звук'],
  confirmed: ['Explicitly chosen by the author', 'Автор явно выбрал'],
  proposed: ['Proposed by the lead', 'Предложение ведущего'],
  keep: ['Preserve', 'Сохранить'],
  avoid: ['Exclude', 'Исключить'],
  test: ['Acceptance test', 'Что проверяем'],
  limits: ['Constraints and cost notes', 'Ограничения и учёт'],
  source: ['Working files', 'Рабочие файлы'],
  next: ['Next action', 'Следующий шаг'],
};
const modes = {
  ideas: ['Planning only', 'Только обсуждение'],
  review: ['Wait for explicit approval of this version', 'Нужен ответ по этой версии'],
  auto: ['Continue within the brief', 'Продолжать в пределах задачи'],
};
const changesCut = ['goal', 'delivery', 'route', 'refs', 'beats', 'look', 'sound',
  'keep', 'avoid', 'test', 'version'];
const eventKeys = new Set(['base', 'by', 'note', 'set', 'shown', 'checked', 'approve']);
const stateKeys = new Set([...Object.keys(fields), 'version', 'mode', 'open', 'lang']);
const exists = file => !!fs.lstatSync(file, { throwIfNoEntry: false });
const text = s => typeof s === 'string' && s.trim() && !/[\u0000-\u001f]/u.test(s) && s.length <= 1600;
const object = x => x !== null && typeof x === 'object' && !Array.isArray(x);
const escape = s => s.replaceAll('&', '&amp;').replaceAll('<', '&lt;').replaceAll('>', '&gt;')
  .replace(/([\\[\]*_~\x60])/gu, '\\$1');

function requireThat(condition, message) {
  if (!condition) throw Error(message);
}

function hash(file) {
  const h = createHash('sha256');
  const block = Buffer.allocUnsafe(1048576);
  const fd = fs.openSync(file, 'r');
  try {
    let count;
    while ((count = fs.readSync(fd, block, 0, block.length, null))) h.update(block.subarray(0, count));
    return h.digest('hex');
  } finally { fs.closeSync(fd); }
}

function inside(parent, child) {
  const rel = path.relative(parent, child);
  return rel && !path.isAbsolute(rel) && rel !== '..' && !rel.startsWith('..' + path.sep);
}

function evidence(root, name) {
  requireThat(text(name) && !path.isAbsolute(name) && !/[:\\]/u.test(name), 'Use relative paths with forward slashes.');
  const file = fs.realpathSync(path.resolve(root, name));
  const rendered = path.resolve(root, '../../renders', path.basename(root));
  const allowed = inside(root, file) ||
    (path.basename(path.dirname(root)) === 'work' && inside(rendered, file));
  requireThat(allowed && fs.statSync(file).isFile() && fs.statSync(file).size > 0,
    'Use a nonempty file under this project or its matching renders directory.');
  const rel = path.relative(root, file).split(path.sep).join('/');
  requireThat(!rel.startsWith('video-log/') && rel !== 'VIDEO.md', 'Use the actual review file.');
  return { path: rel, sha256: hash(file) };
}

function stale(root, state) {
  return state.files.filter(f => {
    try { return evidence(root, f.path).sha256 !== f.sha256; }
    catch { return true; }
  });
}

function update(root, prev, event) {
  const patch = event.set ?? {};
  requireThat(Object.keys(event).every(k => eventKeys.has(k)) && object(patch), 'Unknown event field or invalid set.');
  requireThat(['user', 'lead'].includes(event.by) && text(event.note), 'Give by (user or lead) and a brief note.');
  for (const [k,v] of Object.entries(patch)) {
    requireThat(stateKeys.has(k), 'Unknown field ' + k);
    requireThat(k === 'open' ? Array.isArray(v) && v.every(text) : text(v), 'Invalid value for ' + k);
  }
  const s = { files: [], ...prev, ...patch };
  for (const k of ['version','brief','mode','next']) requireThat(text(s[k]), 'Missing ' + k);
  requireThat(Object.hasOwn(modes, s.mode), 'mode must be ideas, review or auto.');
  s.lang ??= /\p{Script=Cyrillic}/u.test(s.brief) ? 'ru' : 'en';
  requireThat(['ru','en'].includes(s.lang), 'lang must be ru or en.');
  s.open ??= [s.lang === 'ru' ? 'Уточнить замысел' : 'Clarify the direction'];
  if (prev) {
    requireThat(prev.brief === s.brief, 'Keep the original request. Amend goal, keep or avoid instead.');
    if (s.mode !== prev.mode && (s.mode === 'auto' || prev.mode === 'ideas')) {
      requireThat(event.by === 'user', 'Only a user instruction can lift a hold.');
    }
  }
  const revised = !prev || changesCut.some(k => prev[k] !== s[k]);
  if (revised || s.mode === 'ideas' || event.shown !== undefined) {
    s.files = [];
    delete s.checked;
    delete s.approval;
  }
  if (s.open.length || prev?.mode !== s.mode) delete s.approval;
  if (event.shown !== undefined) {
    requireThat(Array.isArray(event.shown) && event.shown.length && s.mode !== 'ideas',
      'Record the actual files shown in a media task.');
    s.files = event.shown.map(name => evidence(root, name));
  }
  if (s.files.length && event.shown === undefined) {
    requireThat(!stale(root,s).length,
      'Review files changed or disappeared. Record a new version or the files actually shown.');
  }
  if (event.checked !== undefined || event.approve !== undefined) {
    requireThat(s.files.length, 'First record the current review files.');
  }
  if (event.checked !== undefined) {
    requireThat(text(event.checked), 'Describe the actual check.');
    s.checked = event.checked;
  }
  if (event.approve !== undefined) {
    requireThat(event.by === 'user' && text(event.approve) && !revised && !event.shown &&
      prev.mode === s.mode && s.mode !== 'ideas' && !s.open.length,
      'Record a separate explicit user answer to the shown version. Resolve open choices first.');
    s.approval = event.approve;
  }
  return s;
}

function cardText(r) {
  const s = r.state;
  const i = s.lang === 'ru' ? 1 : 0;
  const pick = (en, ru) => i ? ru : en;
  const items = Object.entries(fields).filter(([k]) => k !== 'next' && s[k]);
  const files = s.files.map(f => '- [' + escape(path.basename(f.path)) + '](<' +
    f.path.split('/').map(encodeURIComponent).join('/') + '>)');
  const author = r.by === 'user' ? pick('Author','Автор') : pick('Lead','Ведущий');
  return [
    '# ' + pick('Video', 'Видео') + ' · ' + escape(s.version) + ' · ' + pick('entry ', 'запись ') + r.n,
    '', escape(r.note) + '  ', author + ' · ' + r.at, '',
    '**' + pick('Mode','Режим') + '** — ' + modes[s.mode][i] + '  ',
    '**' + fields.next[i] + '** — ' + escape(s.next),
    '', '## ' + pick('Decisions','Решения'), '',
    ...items.map(([k,label]) => '- **' + label[i] + '** — ' + escape(s[k])),
    '', '## ' + pick('Open choices','Что осталось решить'), '',
    ...s.open.length ? s.open.map(x => '- ' + escape(x)) : [pick('None recorded.','Нет записанных вопросов.')],
    '', '## ' + pick('Review evidence','Проверка версии'), '', ...files, '',
    s.checked ? pick('Checked','Проверено') + ' — ' + escape(s.checked) : pick('No check recorded.','Проверка не записана.'), '',
    s.approval ? pick('Author response','Ответ автора') + ' — ' + escape(s.approval) :
      pick('No approval recorded for this version.','Подтверждение этой версии не записано.'),
    '', pick('Verify spend, upload and publication permissions separately.',
      'Разрешения на расходы, передачу файлов и публикацию сверяй отдельно.'),
    pick('Use show to verify files and save to update. History is in video-log/.',
      'Перед продолжением выполни show. Для обновления используй save. История хранится в video-log/.'), '',
  ].join('\n');
}

function main() {
  const [cmd, dir, extra] = process.argv.slice(2);
  requireThat(dir && !extra && ['show','save','check','history','restore'].includes(cmd), usage);
  const root = fs.realpathSync(dir);
  requireThat(fs.statSync(root).isDirectory(), 'Expected an existing project directory.');
  const log = path.join(root, 'video-log'), card = path.join(root, 'VIDEO.md');
  if (exists(log)) requireThat(fs.lstatSync(log).isDirectory(), 'video-log must be a regular directory.');
  if (exists(card)) requireThat(fs.lstatSync(card).isFile(), 'VIDEO.md must be a regular file.');
  const names = exists(log) ? fs.readdirSync(log).filter(f => f !== '.DS_Store').sort() : [];
  const file = n => path.join(log, String(n).padStart(6, '0') + '.json');
  const read = n => {
    const p = file(n);
    requireThat(fs.lstatSync(p).isFile(), 'Invalid history entry.');
    const r = JSON.parse(fs.readFileSync(p, 'utf8'));
    requireThat(r.kind === 'astra-video/1' && r.n === n && object(r.state), 'Invalid entry ' + n);
    return r;
  };
  names.forEach((f,i) => requireThat(f === path.basename(file(i+1)), 'Unexpected files or gap in video-log.'));
  const n = names.length, old = n ? read(n) : null;
  const consistent = () => exists(card) && old && fs.readFileSync(card, 'utf8') === cardText(old);
  const reconcile = 'VIDEO.md differs from history. Preserve manual edits before reconciling.';
  function writeCard(record) {
    const tmp = card + '.' + randomUUID() + '.tmp';
    fs.writeFileSync(tmp, cardText(record), { mode: 0o600, flag: 'wx' });
    try {
      if (exists(card)) requireThat(consistent(), reconcile);
      fs.renameSync(tmp, card);
    } finally { if (exists(tmp)) fs.unlinkSync(tmp); }
  }
  if (cmd === 'history') {
    for (let i=1; i<=n; i++) {
      const r = read(i);
      console.log(i, r.at, r.by, r.state.version, r.note);
    }
    return;
  }
  if (cmd === 'restore') {
    requireThat(old && !exists(card), 'Only a missing card can be restored from existing history.');
    writeCard(old);
    console.log('VIDEO.md · ' + n);
    return;
  }
  if (cmd === 'save') {
    const e = JSON.parse(fs.readFileSync(0,'utf8').replace(/^\uFEFF/u, ''));
    requireThat(object(e) && e.base === n, 'Run show and reconcile first. Current base = ' + n);
    requireThat((!old && !exists(card)) || consistent(), reconcile);
    const state = update(root, old?.state, e);
    const record = {kind:'astra-video/1', n:n+1, at:new Date().toISOString(), by:e.by, note:e.note, state};
    if (!exists(log)) fs.mkdirSync(log, {mode:0o700});
    fs.writeFileSync(file(n+1), JSON.stringify(record,null,2) + '\n', {flag:'wx',mode:0o600});
    writeCard(record);
    console.log('VIDEO.md · ' + record.n + ' · ' + state.version);
    return;
  }
  requireThat(old, 'No record yet. Read the brief and latest project notes first.');
  const s = old.state;
  const problems = stale(root,s).map(f => 'Changed or unavailable review file — ' + f.path);
  if (!consistent()) problems.push(reconcile);
  if (cmd === 'show') {
    // Don't present a stale approval as current, even to someone reading stdout alone.
    if (problems.length) {
      const warning = s.lang === 'ru' ? 'Проверь расхождения перед продолжением.' :
        'Resolve discrepancies before continuing.';
      console.log(warning, '\n');
      console.log(cardText({...old, state:{...s, checked:undefined, approval:undefined}}));
    } else console.log(cardText(old));
  }
  if (cmd === 'check') {
    if (s.mode === 'ideas') problems.push('Planning only.');
    problems.push(...s.open);
    for (const k of ['goal','delivery','route','test']) if (!s[k]) problems.push('Missing ' + k);
    if (!s.files.length || !s.checked) problems.push('No reviewed proof recorded.');
    if (s.mode === 'review' && !s.approval) problems.push('Waiting for author approval of this version.');
  }
  if (problems.length) {
    console.error(problems.join('\n'));
    process.exitCode = 2;
  } else if (cmd === 'check') {
    console.log('Editorial record complete. Verify actual QA and permissions separately. No production action was taken.');
  }
}
try { main(); }
catch (err) { console.error(err.message); process.exitCode = 1; }
