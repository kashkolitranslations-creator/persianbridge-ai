const v = require('vscode');
const {execFile} = require('node:child_process');
exports.activate = ctx => {
  const out = v.window.createOutputChannel('PersianBridge');
  ctx.subscriptions.push(out,v.commands.registerCommand('persianbridge.review',async ()=>{
    if (!v.workspace.isTrusted) return;
    const files = await v.window.showOpenDialog({filters:{Bilingual:['csv','tmx','xlf','xliff','docx','xlsx']}});
    if (!files || files[0].scheme!=='file') return;
    const lang = await v.window.showQuickPick(['fa','ar','ur','prs','ps','ckb']);
    if (!lang) return;
    execFile('pb-review',['--lang',lang,'--',files[0].fsPath],
      {cwd:ctx.extensionPath,timeout:60000,maxBuffer:16000000},(err,data)=>{
        if (err && err.code!==1) return v.window.showErrorMessage('Check pb-review installation, file format and limits.');
        try {
          const r = JSON.parse(data);
          out.clear();
          out.appendLine(r.flagged+' flagged / '+r.rows+' records. Verify manually.');
          for (const a of r.alerts) out.appendLine('#'+a.row+' '+a.warnings.join(', '));
          out.show();
        } catch { v.window.showErrorMessage('Unexpected pb-review output.'); }
      });
  }));
};
