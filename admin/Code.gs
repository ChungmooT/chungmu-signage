/**
 * 충무교육원 입간판 배너 관리 (Google Apps Script)
 *
 * - 담당자 화면: 웹앱 주소로 접속 → 비밀번호 입력 → 달력에서 배너 등록 / 프로그램(템플릿) 관리
 * - 입간판용 데이터: 웹앱주소?api=banners , 웹앱주소?api=image&id=...
 *
 * 처음 한 번: 아래 INITIAL_PASSWORD 에 초기 비밀번호를 적고, 편집기에서 setup 함수를 실행하세요.
 */

const INITIAL_PASSWORD = '';          // ← 처음 설치할 때만 초기 비밀번호 입력 후 setup 실행
const SESSION_HOURS = 12;             // 로그인 유지 시간
const LOCK_FAILS = 10, LOCK_MINUTES = 10;  // 비밀번호 10번 틀리면 10분 잠금

const SHEET_PROGRAMS = '프로그램';
const SHEET_EVENTS = '일정';
const PROGRAM_COLS = ['id', 'name', 'templateFileId', 'fields', 'defaultPlace', 'createdAt', 'updatedAt'];
const EVENT_COLS = ['id', 'programId', 'programName', 'cohort', 'startDate', 'endDate', 'startTime', 'endTime',
  'place', 'school', 'grade', 'audience', 'count', 'manager', 'bannerFileId', 'mode', 'createdAt', 'updatedAt'];

const props = () => PropertiesService.getScriptProperties();

/* ------------------------------------------------------------------ 설치 */

function setup() {
  const p = props();
  if (!p.getProperty('FOLDER_ID')) {
    const folder = DriveApp.createFolder('입간판 배너 관리');
    folder.createFolder('템플릿'); folder.createFolder('배너');
    p.setProperty('FOLDER_ID', folder.getId());
  }
  if (!p.getProperty('SHEET_ID')) {
    const ss = SpreadsheetApp.create('입간판 배너 일정');
    const sh1 = ss.getSheets()[0]; sh1.setName(SHEET_PROGRAMS); sh1.appendRow(PROGRAM_COLS); sh1.setFrozenRows(1);
    const sh2 = ss.insertSheet(SHEET_EVENTS); sh2.appendRow(EVENT_COLS); sh2.setFrozenRows(1);
    DriveApp.getFileById(ss.getId()).moveTo(DriveApp.getFolderById(p.getProperty('FOLDER_ID')));
    p.setProperty('SHEET_ID', ss.getId());
  }
  if (!p.getProperty('TOKEN_SECRET')) p.setProperty('TOKEN_SECRET', Utilities.getUuid() + Utilities.getUuid());
  if (INITIAL_PASSWORD) setPasswordHash_(INITIAL_PASSWORD);
  if (!p.getProperty('PASSWORD_HASH')) throw new Error('INITIAL_PASSWORD 에 초기 비밀번호를 입력한 뒤 다시 실행하세요.');
  Logger.log('설치 완료. 폴더: https://drive.google.com/drive/folders/' + p.getProperty('FOLDER_ID'));
}

/* ------------------------------------------------------------------ 웹 진입점 */

function doGet(e) {
  const api = e && e.parameter && e.parameter.api;
  if (api === 'banners') return json_(apiBanners_());
  if (api === 'image') return json_(apiImage_(e.parameter.id));
  return HtmlService.createHtmlOutputFromFile('Admin')
    .setTitle('입간판 배너 관리')
    .addMetaTag('viewport', 'width=device-width, initial-scale=1');
}

function json_(obj) {
  return ContentService.createTextOutput(JSON.stringify(obj)).setMimeType(ContentService.MimeType.JSON);
}

/* ------------------------------------------------------------------ 입간판용 공개 데이터 (개인정보 제외) */

function apiBanners_() {
  const today = Utilities.formatDate(new Date(), 'Asia/Seoul', 'yyyy-MM-dd');
  const tomorrow = Utilities.formatDate(new Date(Date.now() + 864e5), 'Asia/Seoul', 'yyyy-MM-dd');
  const list = readRows_(SHEET_EVENTS, EVENT_COLS)
    .filter(r => r.bannerFileId && r.endDate >= today && r.startDate <= tomorrow)
    .map(r => ({ id: r.id, v: r.updatedAt, start: r.startDate, end: r.endDate, endTime: r.endTime }));
  return { banners: list, generatedAt: new Date().toISOString() };
}

function apiImage_(id) {
  const ev = readRows_(SHEET_EVENTS, EVENT_COLS).find(r => r.id === id);
  if (!ev || !ev.bannerFileId) return { error: 'not found' };
  return { id: id, dataUrl: fileToDataUrl_(ev.bannerFileId) };
}

/* ------------------------------------------------------------------ 로그인 */

function login(password) {
  const cache = CacheService.getScriptCache();
  const fails = Number(cache.get('fails') || 0);
  if (fails >= LOCK_FAILS) throw new Error('비밀번호를 여러 번 틀려 ' + LOCK_MINUTES + '분간 잠겼습니다.');
  if (hash_(String(password)) !== props().getProperty('PASSWORD_HASH')) {
    cache.put('fails', String(fails + 1), LOCK_MINUTES * 60);
    throw new Error('비밀번호가 틀렸습니다.');
  }
  cache.remove('fails');
  const exp = Date.now() + SESSION_HOURS * 3600e3;
  return exp + '.' + sign_(String(exp));
}

function changePassword(token, oldPw, newPw) {
  check_(token);
  if (hash_(String(oldPw)) !== props().getProperty('PASSWORD_HASH')) throw new Error('현재 비밀번호가 틀렸습니다.');
  if (!newPw || String(newPw).length < 4) throw new Error('새 비밀번호는 4자 이상이어야 합니다.');
  setPasswordHash_(String(newPw));
  return true;
}

function check_(token) {
  const [exp, sig] = String(token || '').split('.');
  if (!exp || !sig || sign_(exp) !== sig || Number(exp) < Date.now()) throw new Error('LOGIN_REQUIRED');
}

function setPasswordHash_(pw) { props().setProperty('PASSWORD_HASH', hash_(pw)); }
function hash_(s) {
  const salt = props().getProperty('TOKEN_SECRET') || '';
  return Utilities.base64Encode(Utilities.computeDigest(Utilities.DigestAlgorithm.SHA_256, salt + s, Utilities.Charset.UTF_8));
}
function sign_(s) {
  return Utilities.base64EncodeWebSafe(Utilities.computeHmacSha256Signature(s, props().getProperty('TOKEN_SECRET')));
}

/* ------------------------------------------------------------------ 프로그램 (템플릿) */

function getPrograms(token) {
  check_(token);
  return readRows_(SHEET_PROGRAMS, PROGRAM_COLS).map(p => Object.assign(p, { fields: JSON.parse(p.fields || '[]') }));
}

function getTemplate(token, programId) {
  check_(token);
  const p = readRows_(SHEET_PROGRAMS, PROGRAM_COLS).find(r => r.id === programId);
  if (!p) throw new Error('프로그램을 찾을 수 없습니다.');
  return fileToDataUrl_(p.templateFileId);
}

function saveProgram(token, data) {
  check_(token);
  if (!data.name) throw new Error('프로그램 이름을 입력하세요.');
  const lock = LockService.getScriptLock(); lock.waitLock(20000);
  try {
    const rows = readRows_(SHEET_PROGRAMS, PROGRAM_COLS);
    const now = new Date().toISOString();
    let row = data.id ? rows.find(r => r.id === data.id) : null;
    if (!row) row = { id: Utilities.getUuid(), createdAt: now };
    if (data.templateDataUrl) {
      if (row.templateFileId) trash_(row.templateFileId);
      row.templateFileId = saveDataUrl_(data.templateDataUrl, '템플릿', data.name + '_템플릿');
    }
    if (!row.templateFileId) throw new Error('템플릿 이미지를 올려주세요.');
    Object.assign(row, { name: data.name, fields: JSON.stringify(data.fields || []), defaultPlace: data.defaultPlace || '', updatedAt: now });
    writeRow_(SHEET_PROGRAMS, PROGRAM_COLS, row);
    return row.id;
  } finally { lock.releaseLock(); }
}

function deleteProgram(token, id) {
  check_(token);
  const p = readRows_(SHEET_PROGRAMS, PROGRAM_COLS).find(r => r.id === id);
  if (p && p.templateFileId) trash_(p.templateFileId);
  deleteRow_(SHEET_PROGRAMS, id);
  return true;
}

/* ------------------------------------------------------------------ 일정 (배너) */

function getEvents(token, fromDate, toDate) {
  check_(token);
  return readRows_(SHEET_EVENTS, EVENT_COLS).filter(r => r.endDate >= fromDate && r.startDate <= toDate);
}

function getBannerImage(token, id) {
  check_(token);
  const ev = readRows_(SHEET_EVENTS, EVENT_COLS).find(r => r.id === id);
  return ev && ev.bannerFileId ? fileToDataUrl_(ev.bannerFileId) : null;
}

function saveEvent(token, data) {
  check_(token);
  ['startDate', 'endDate', 'manager'].forEach(k => { if (!data[k]) throw new Error('필수 항목이 비어 있습니다: ' + k); });
  if (data.endDate < data.startDate) throw new Error('종료일이 시작일보다 빠릅니다.');
  const lock = LockService.getScriptLock(); lock.waitLock(20000);
  try {
    const rows = readRows_(SHEET_EVENTS, EVENT_COLS);
    const now = new Date().toISOString();
    let row = data.id ? rows.find(r => r.id === data.id) : null;
    if (!row) row = { id: Utilities.getUuid(), createdAt: now };
    if (data.bannerDataUrl) {
      if (row.bannerFileId) trash_(row.bannerFileId);
      const label = [data.startDate, data.programName || '직접업로드', data.school || ''].join('_');
      row.bannerFileId = saveDataUrl_(data.bannerDataUrl, '배너', label);
    }
    if (!row.bannerFileId) throw new Error('배너 이미지가 없습니다.');
    EVENT_COLS.forEach(k => {
      if (['id', 'bannerFileId', 'createdAt', 'updatedAt'].indexOf(k) < 0 && data[k] !== undefined) row[k] = data[k];
    });
    row.updatedAt = now;
    writeRow_(SHEET_EVENTS, EVENT_COLS, row);
    return row.id;
  } finally { lock.releaseLock(); }
}

function deleteEvent(token, id) {
  check_(token);
  const ev = readRows_(SHEET_EVENTS, EVENT_COLS).find(r => r.id === id);
  if (ev && ev.bannerFileId) trash_(ev.bannerFileId);
  deleteRow_(SHEET_EVENTS, id);
  return true;
}

/* ------------------------------------------------------------------ 시트·드라이브 도우미 */

function sheet_(name) { return SpreadsheetApp.openById(props().getProperty('SHEET_ID')).getSheetByName(name); }

function readRows_(name, cols) {
  const values = sheet_(name).getDataRange().getDisplayValues();
  return values.slice(1).filter(r => r[0]).map(r => {
    const o = {}; cols.forEach((c, i) => o[c] = r[i] !== undefined ? String(r[i]) : ''); return o;
  });
}

function writeRow_(name, cols, obj) {
  const sh = sheet_(name);
  const ids = sh.getRange(1, 1, sh.getLastRow(), 1).getValues().map(r => String(r[0]));
  const values = [cols.map(c => obj[c] === undefined ? '' : String(obj[c]))];
  const idx = ids.indexOf(obj.id);
  const range = idx > 0 ? sh.getRange(idx + 1, 1, 1, cols.length) : sh.getRange(sh.getLastRow() + 1, 1, 1, cols.length);
  range.setNumberFormat('@').setValues(values);   // 날짜·시간이 자동 변환되지 않도록 텍스트로 저장
}

function deleteRow_(name, id) {
  const sh = sheet_(name);
  const ids = sh.getRange(1, 1, sh.getLastRow(), 1).getValues().map(r => String(r[0]));
  const idx = ids.indexOf(id);
  if (idx > 0) sh.deleteRow(idx + 1);
}

function saveDataUrl_(dataUrl, sub, label) {
  const m = String(dataUrl).match(/^data:(image\/[a-z+]+);base64,(.+)$/);
  if (!m) throw new Error('이미지 형식이 올바르지 않습니다.');
  const ext = m[1] === 'image/png' ? '.png' : '.jpg';
  const blob = Utilities.newBlob(Utilities.base64Decode(m[2]), m[1], label.replace(/[\\/:*?"<>|]/g, '') + ext);
  const root = DriveApp.getFolderById(props().getProperty('FOLDER_ID'));
  const it = root.getFoldersByName(sub);
  const folder = it.hasNext() ? it.next() : root.createFolder(sub);
  return folder.createFile(blob).getId();
}

function fileToDataUrl_(fileId) {
  const blob = DriveApp.getFileById(fileId).getBlob();
  return 'data:' + blob.getContentType() + ';base64,' + Utilities.base64Encode(blob.getBytes());
}

function trash_(fileId) { try { DriveApp.getFileById(fileId).setTrashed(true); } catch (e) {} }
