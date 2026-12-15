// Spin Rivals Asset Review -> Google Sheet.
// Receives reviews from Docs/AssetReview (serve.py on every review, review.py sheet-sync for everything) and
// keeps two tabs:
//   Reviews  one row per generation (key = asset/generation), updated in place. Verdicts: approved, rejected
//            (the design is turned down), failed (the generation broke), pending, superseded.
//   History  one row per review decision, appended, never changed
// Setup: Docs/AssetReview/google-sheet/README.md. Every call needs the TOKEN script property (setup() makes one).
//
//   POST {token, rows: [row, ...]}            upsert rows into Reviews; rows with event "review" also go to History
//   GET  ?action=ping&token=...               {ok, rows}
//   GET  ?action=reviews&token=...            {rows: [...]} every Reviews row, for agents and scripts

// Leave empty to write to the spreadsheet this script is attached to (Extensions > Apps Script).
// Set a spreadsheet ID only to write to a different file.
const SHEET_ID = '';
const REVIEWS = 'Reviews';
const HISTORY = 'History';
const COLS = [
  ['key', 'Key'], ['asset_name', 'Asset'], ['asset_type', 'Type'], ['stage', 'Stage'], ['kind', 'Kind'],
  ['generation', 'Generation'], ['verdict', 'Verdict'], ['issues', 'Why the design is rejected'],
  ['failure', 'Why it failed'], ['notes', 'Review notes'], ['reviewer', 'Reviewer'], ['reviewed', 'Reviewed'],
  ['creator_type', 'Made by'], ['creator_name', 'Creator'], ['agent_model', 'Agent model'],
  ['requested_by', 'Requested by'], ['tool', 'Tool'], ['prompt_version', 'Prompt version'],
  ['based_on', 'Made from'], ['created', 'Created'], ['feedback', 'Style guide feedback'], ['file', 'File'],
  ['asset', 'Asset id'], ['updated', 'Last update'],
];
const HIST = [
  ['updated', 'Time'], ['key', 'Key'], ['asset_name', 'Asset'], ['asset_type', 'Type'], ['stage', 'Stage'],
  ['kind', 'Kind'], ['generation', 'Generation'], ['verdict', 'Verdict'], ['issues', 'Why the design is rejected'],
  ['failure', 'Why it failed'], ['notes', 'Review notes'], ['reviewer', 'Reviewer'], ['creator_type', 'Made by'],
  ['creator_name', 'Creator'],
];
// Same colours as the review page (review.py TYPES).
const TYPE_COLORS = {
  'UI element': '#0071e3', 'Unit': '#e5484d', 'Ruler avatar': '#8e4ec6', 'Environment': '#30a46c',
  'Prop': '#c2702a', 'VFX': '#d6409f', 'Full screen': '#0d9488', 'Other': '#8b8d98',
};
const VERDICT_COLORS = {
  approved: ['#e8f6ec', '#1a7f37'], rejected: ['#fdecee', '#d70015'],
  failed: ['#1d1d1f', '#ffffff'], pending: ['#fff4e5', '#bf4800'], superseded: ['#ececf0', '#6e6e73'],
};
const MAX_ROWS = 500;
const MAX_TEXT = 5000;

function book_() {
  return SHEET_ID ? SpreadsheetApp.openById(SHEET_ID) : SpreadsheetApp.getActiveSpreadsheet();
}

function setup() {
  const ss = book_();
  prepare_(ss, REVIEWS, COLS);
  prepare_(ss, HISTORY, HIST);
  const props = PropertiesService.getScriptProperties();
  if (!props.getProperty('TOKEN')) props.setProperty('TOKEN', Utilities.getUuid());
  Logger.log('Put this token in Docs/AssetReview/sheet.json: ' + props.getProperty('TOKEN'));
}

function prepare_(ss, name, cols) {
  let sh = ss.getSheetByName(name);
  if (!sh) {
    const blank = ss.getSheets().find(s => s.getLastRow() === 0 && /^(Sheet|Blad)\d*$/.test(s.getName()));
    sh = blank ? blank.setName(name) : ss.insertSheet(name);
  }
  const head = sh.getRange(1, 1, 1, cols.length);
  head.setValues([cols.map(c => c[1])]).setFontWeight('bold').setBackground('#f5f5f7');
  sh.setFrozenRows(1);
  sh.getRange(2, 1, sh.getMaxRows() - 1, cols.length).setNumberFormat('@').setVerticalAlignment('top');

  const rules = [];
  const verdictCol = cols.findIndex(c => c[0] === 'verdict') + 1;
  const typeCol = cols.findIndex(c => c[0] === 'asset_type') + 1;
  const vr = sh.getRange(2, verdictCol, sh.getMaxRows() - 1, 1);
  Object.keys(VERDICT_COLORS).forEach(v => rules.push(SpreadsheetApp.newConditionalFormatRule()
    .whenTextEqualTo(v).setBackground(VERDICT_COLORS[v][0]).setFontColor(VERDICT_COLORS[v][1]).setBold(true)
    .setRanges([vr]).build()));
  const tr = sh.getRange(2, typeCol, sh.getMaxRows() - 1, 1);
  Object.keys(TYPE_COLORS).forEach(t => rules.push(SpreadsheetApp.newConditionalFormatRule()
    .whenTextEqualTo(t).setBackground(TYPE_COLORS[t]).setFontColor('#ffffff').setBold(true)
    .setRanges([tr]).build()));
  sh.setConditionalFormatRules(rules);
  const notesCol = cols.findIndex(c => c[0] === 'notes') + 1;
  if (notesCol) sh.setColumnWidth(notesCol, 360);
  sh.getRange(2, notesCol || 1, sh.getMaxRows() - 1, 1).setWrap(true);
}

function doGet(e) {
  const p = (e && e.parameter) || {};
  try {
    checkToken_(p.token);
    const ss = book_();
    const sh = ss.getSheetByName(REVIEWS);
    if (p.action === 'ping') return json_({ ok: true, rows: sh ? Math.max(0, sh.getLastRow() - 1) : 0, sheet: ss.getName(), url: ss.getUrl() });
    if (p.action === 'reviews') return json_({ rows: readAll_(sh) });
    return json_({ error: 'unknown action' });
  } catch (err) {
    return json_({ error: String(err && err.message || err) });
  }
}

function doPost(e) {
  let body;
  try {
    body = JSON.parse((e && e.postData && e.postData.contents) || '{}');
    checkToken_(body.token);
  } catch (err) {
    return json_({ error: String(err && err.message || err) });
  }
  const rows = Array.isArray(body.rows) ? body.rows.slice(0, MAX_ROWS) : [];
  const lock = LockService.getScriptLock();
  lock.waitLock(20000);
  try {
    const ss = book_();
    if (!ss.getSheetByName(REVIEWS) || !ss.getSheetByName(HISTORY)) setup();
    const now = Utilities.formatDate(new Date(), ss.getSpreadsheetTimeZone(), 'yyyy-MM-dd HH:mm:ss');
    const sh = ss.getSheetByName(REVIEWS);
    const last = sh.getLastRow();
    const keys = last > 1 ? sh.getRange(2, 1, last - 1, 1).getValues().map(r => String(r[0])) : [];
    const index = {};
    keys.forEach((k, i) => { index[k] = i + 2; });
    let updated = 0;
    const added = [];
    const history = [];
    rows.forEach(r => {
      if (!r || !r.key || !/^[a-z0-9-]+\/[a-z0-9-]+$/.test(r.key)) return;
      r.updated = now;
      const values = COLS.map(c => clean_(r[c[0]]));
      if (index[r.key]) { sh.getRange(index[r.key], 1, 1, COLS.length).setValues([values]); updated++; }
      else { added.push(values); index[r.key] = -1; }
      if (r.event === 'review') history.push(HIST.map(c => clean_(r[c[0]])));
    });
    if (added.length) sh.getRange(sh.getLastRow() + 1, 1, added.length, COLS.length).setValues(added);
    if (history.length) {
      const hs = ss.getSheetByName(HISTORY);
      hs.getRange(hs.getLastRow() + 1, 1, history.length, HIST.length).setValues(history);
    }
    return json_({ ok: true, updated: updated, added: added.length, history: history.length });
  } finally {
    lock.releaseLock();
  }
}

function checkToken_(token) {
  const want = PropertiesService.getScriptProperties().getProperty('TOKEN');
  if (!want) throw new Error('Run setup() in the Apps Script editor first');
  if (!token || token !== want) throw new Error('bad token');
}

// Text stays text: a leading = + - @ would otherwise turn a note into a formula.
function clean_(v) {
  let s = v == null ? '' : String(v).slice(0, MAX_TEXT);
  if (/^[=+\-@]/.test(s)) s = "'" + s;
  return s;
}

function readAll_(sh) {
  if (!sh || sh.getLastRow() < 2) return [];
  return sh.getRange(2, 1, sh.getLastRow() - 1, COLS.length).getValues()
    .map(r => { const o = {}; COLS.forEach((c, i) => { o[c[0]] = r[i]; }); return o; });
}

function json_(obj) {
  return ContentService.createTextOutput(JSON.stringify(obj)).setMimeType(ContentService.MimeType.JSON);
}
