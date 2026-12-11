import {readFile,writeFile} from 'node:fs/promises';
import {analyze} from './analysis-core.mjs';
const [input,output,reference]=process.argv.slice(2);
if(!input||!output)throw Error('Usage: node analyze-report.mjs REPORT.json OUTPUT.json [BASELINE.json]');
const read=async p=>JSON.parse(await readFile(p,'utf8'));
const result=analyze(await read(input),reference?await read(reference):null);
await writeFile(output,JSON.stringify(result,null,2)+'\n');
console.log(JSON.stringify({means:result.means,failures:Object.fromEntries(Object.entries(result.failures).map(([m,f])=>[m,Object.fromEntries(Object.entries(f).map(([k,v])=>[k,v.length]))])),comparisons:Object.fromEntries(Object.entries(result.comparisons).map(([m,c])=>[m,{...c,rescued:c.rescued.length,lost:c.lost.length}])),baselineReplayVerified:result.baselineReplayVerified},null,2));
