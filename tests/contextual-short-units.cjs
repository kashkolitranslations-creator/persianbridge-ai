// Run from repository root: node tests/contextual-short-units.cjs
const assert = require('node:assert/strict');
const fs = require('node:fs');
const vm = require('node:vm');
const html=fs.readFileSync('review.html','utf8');
const start=html.indexOf('const latin'),end=html.indexOf('function check(');
assert(start>=0 && end>start);
const inspect=vm.runInNewContext(html.slice(start,end)+'\ninspectPair');
const cases=[
  [
    "The cable is 5 m long.",
    "طول کابل ۵ cm است.",
    true
  ],
  [
    "The cable is 5 m long.",
    "طول کابل ۵ متر است.",
    false
  ],
  [
    "Weight: 5 kg.",
    "وزن: ۵ g.",
    true
  ],
  [
    "Weight: 5 g.",
    "وزن: ۵ گرم.",
    false
  ],
  [
    "Revenue: £5 m",
    "درآمد: £۵ cm",
    false
  ],
  [
    "5 m",
    "۵ cm",
    false
  ],
  [
    "Length: 5 m",
    "طول: ۵ mm",
    true
  ],
  [
    "Mass: 5 g",
    "جرم: ۵ mg",
    true
  ],
  [
    "5 g",
    "۵ kg",
    false
  ],
  [
    "Length: 5 metres",
    "طول: ۵ سانتیمتر",
    true
  ]
];
for(const [a,b,expected] of cases)assert.equal(inspect(a,b).flags.includes('unit'),expected,a+' / '+b);
console.log(cases.length+' contextual unit checks passed');
