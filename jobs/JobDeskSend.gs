/**
 * Job Desk – one-click "Send CV now" (CV attached automatically).
 *
 * SETUP (about 5 minutes, once):
 * 1. Open your sheet "Job Search Haseeb" > Extensions > Apps Script.
 * 2. Add a new file (+ > Script), name it JobDeskSend, paste this whole file, Save.
 * 3. Change CHANGE-ME-TO-A-LONG-SECRET in setToken() to your own long secret, run setToken once, then delete the secret text from the file and Save.
 * 4. Run authorize() once and accept the Gmail and Drive permissions.
 * 5. Deploy > New deployment > type Web app > Execute as: Me > Who has access: Anyone > Deploy. Copy the Web app URL.
 * 6. In Job Desk > Setup paste the Web app URL and your secret, then Save.
 *
 * The CV is taken from the Drive links in the sheet's CV tab (rows of type CV Style), matched by the CV name you pick on the page.
 * Replies go to REPLY_TO (your Hotmail). The sender shown to recruiters is your Gmail, because Apps Script can only send through Gmail.
 */
const OWNER_NAME = 'Muhammad Haseeb Mirza';
const REPLY_TO = 'haseebmeerza@hotmail.com';
const BLOCK = /aal\s*mir|al\s*mir|sweet\s*garden|prime\s*taste|link\s*max/i;

function setToken() {
  PropertiesService.getScriptProperties().setProperty('TOKEN', 'CHANGE-ME-TO-A-LONG-SECRET');
}

function authorize() {
  GmailApp.getAliases();
  DriveApp.getRootFolder();
  SpreadsheetApp.getActive().getName();
}

function doPost(e) {
  let out = { ok: false };
  try {
    const d = JSON.parse(e.postData.contents);
    if (!d.token || d.token !== PropertiesService.getScriptProperties().getProperty('TOKEN')) throw new Error('Bad token');
    if (!/^[^@\s]+@[^@\s]+\.[^@\s]+$/.test(d.to || '')) throw new Error('Bad email address');
    if (BLOCK.test(d.company || '')) throw new Error('Blocked company');
    const ss = SpreadsheetApp.getActive();
    const log = ss.getSheetByName('Log');
    const sentKey = 'SENT ' + (d.to + '|' + d.title).toLowerCase();
    if (log.createTextFinder(sentKey).matchEntireCell(true).findNext()) throw new Error('Already sent to this address for this job');
    const cv = ss.getSheetByName('CV').getDataRange().getValues().find(r => r[0] === 'CV Style' && r[1] === d.cv);
    if (!cv) throw new Error('CV not found in the CV tab');
    const m = /\/d\/([\w-]+)/.exec(cv[3] || '');
    if (!m) throw new Error('CV link in the CV tab is not a Drive file link');
    const file = DriveApp.getFileById(m[1]);
    GmailApp.sendEmail(d.to, d.subject, d.body, { attachments: [file.getBlob()], name: OWNER_NAME, replyTo: REPLY_TO });
    log.appendRow([Utilities.formatDate(new Date(), 'Asia/Dubai', 'dd/MM/yyyy HH:mm'), sentKey]);
    out = { ok: true };
  } catch (err) {
    out = { ok: false, error: String(err.message || err) };
  }
  return ContentService.createTextOutput(JSON.stringify(out)).setMimeType(ContentService.MimeType.JSON);
}
