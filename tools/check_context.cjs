// Regression examples written for development. Run only against a trusted checkout.
const fs=require('node:fs'),path=require('node:path'),vm=require('node:vm');
const html=fs.readFileSync(process.argv[2] || path.join(__dirname,'..','review.html'),'utf8');
const document={documentElement:{},location:{protocol:'file:'},getElementById:()=>({replaceChildren(){}})};
const inspect=vm.runInNewContext(html.split('<script>')[1].split('</script>')[0]+'\ninspectPair',{document});
const pairs=[
 ['weekday','Closed on Friday.','شنبه تعطیل است.','جمعه تعطیل است.'],
 ['weekday','Returns on Thursday','بازگشت در سه‌شنبه','بازگشت در پنج شنبه'],
 ['weekday','Open Sunday','دوشنبه باز است','یک‌شنبه باز است'],
 ['weekday','Due Wednesday','سررسید سه شنبه','سررسید چهارشنبه'],
 ['sequence','Call before the meeting.','پس از جلسه تماس بگیرید.','پیش از جلسه تماس بگیرید.'],
 ['sequence','Pay after delivery.','قبل از تحویل پرداخت کنید.','بعد از تحویل پرداخت کنید.'],
 ['party','Notify the landlord.','به مستأجر اطلاع دهید.','به موجر اطلاع دهید.'],
 ['party','The tenant pays.','موجر می‌پردازد.','مستاجر می‌پردازد.'],
 ['modality','You may withdraw.','باید انصراف دهید.','می‌توانید انصراف دهید.'],
 ['modality','Visitors must register.','بازدیدکنندگان می توانند ثبت نام کنند.','بازدیدکنندگان باید ثبت نام کنند.']
];
let detected=0,clear=0;
function test(a,b,expected){
 const {flags}=inspect(a,b);
 if(expected?flags.length===1&&flags[0]===expected:!flags.length){
  if(expected)detected++;else clear++;
 }else{
  console.error(JSON.stringify({a,b,expected,flags}));
  process.exitCode=1;
 }
}
for(const [flag,en,wrong,correct] of pairs){
 test(en,wrong,flag);test(en,correct,null);
 test(wrong,en,flag);test(correct,en,null);
}
// Guards for ambiguous phrases and software fields, not translation judgements.
for(const [a,b] of [
 ['Sign in May','در ماه مه باید امضا کنید'],
 ['May 2027','باید در مه ۲۰۲۷'],
 ['May I enter?', 'آیا باید وارد شوم؟'],
 ['It may rain','شاید باران ببارد'],
 ['The landlord and the tenant','مستأجر و موجر'],
 ['Monday and Tuesday','سه شنبه و دوشنبه'],
 ['Before and after','بعد از و قبل از'],
 ['{Monday}','{Monday} یکشنبه'],
 ['Friday','جمعه‌ها'],
 ['The tenant may not leave','مستأجر نباید برود']
])test(a,b,null);

// Empty positional fields are counted, escaped double braces are literal.
test('Files {}','فایل‌ها','placeholder');
test('{} / {}','{}','placeholder');
test('{name} {}','{name}','placeholder');
test('{}','{{}}','placeholder');
test('{{}}','متن',null);
test('{} {}','{}{}',null);
test('{name} {}','{} {name}',null);
console.log({detected,clear});
