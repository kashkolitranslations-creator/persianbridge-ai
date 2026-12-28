const fs = require('node:fs');
const path = require('node:path');
const vm = require('node:vm');

const htmlPath = process.argv[2] || path.join(__dirname, 'review.html');
const fixturePath = process.argv[3] || path.join(__dirname, 'examples', 'browser-benchmark.csv');
const script = fs.readFileSync(htmlPath, 'utf8').split('<script>')[1]?.split('</script>')[0];
if (!script) throw new Error('Expected the standalone browser checker script');

const csv = fs.readFileSync(fixturePath, 'utf8');
const elements = new Map();
const document = {
  documentElement: {},
  location: { protocol: 'file:' },
  getElementById(id) {
    if (!elements.has(id)) elements.set(id, { replaceChildren() {} });
    return elements.get(id);
  }
};
const { parsed, results } = vm.runInNewContext(
  script + '\n({ parsed: csvRows(csv), results: reviewCsv(csv) })',
  { document, csv }
);
if (parsed.error || results.error) throw new Error(parsed.error || results.error);

const [headers, ...rows] = parsed.rows;
const labels = headers.indexOf('expectation');
const ids = headers.indexOf('id');
const focus = headers.indexOf('category');
if ([labels, ids, focus].includes(-1)) throw new Error('Missing benchmark metadata');
const warningsByRow = new Map(results.findings.map(({ row, flags }) => [row, flags]));
const counts = { detected: 0, missed: 0, falseWarnings: 0, clear: 0 };
const failures = [];
rows.forEach((row, index) => {
  const label = row[labels];
  if (label !== 'error' && label !== 'valid') throw new Error('Unrecognized label');
  const warnings = warningsByRow.get(index + 1) || [];
  const key = label === 'error'
    ? (warnings.length ? 'detected' : 'missed')
    : (warnings.length ? 'falseWarnings' : 'clear');
  counts[key]++;
  if (key === 'missed' || key === 'falseWarnings') {
    failures.push({ id: row[ids], category: row[focus], outcome: key, warnings });
  }
});
console.log(JSON.stringify({ rows: rows.length, ...counts, failures }, null, 2));
