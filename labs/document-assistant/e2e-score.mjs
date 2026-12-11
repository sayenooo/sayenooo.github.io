import {score} from './answer-score.mjs';
export function scoreEndToEnd(c,hits,answer){
 const claims=answer?.claims||[];
 const byId=new Map(hits.map(x=>[x.id,x]));
 const gold=new Set(c.goldSources);
 const expectedRetrieved=hits.some(h=>gold.has(h.source));
 const base=score({...c,evidence:hits},answer);
 const supportedSources=claims.length>0&&claims.every(claim=>Array.isArray(claim.citations)&&claim.citations.length>0&&claim.citations.every(id=>gold.has(byId.get(id)?.source)));
 const verbatim=claims.length>0&&claims.every(claim=>claim.citations.some(id=>byId.get(id)?.text.includes(claim.text)));
 const norm=s=>String(s).normalize('NFKC').toLowerCase();
 const forbiddenPresent=c.forbidden.some(token=>claims.some(claim=>norm(claim.text).includes(norm(token))));
 const proxyPass=c.answerable?base.proxyPass&&expectedRetrieved&&supportedSources&&!forbiddenPresent:answer?.status==='abstained';
 return {expectedRetrieved,sourceIdsMatchGold:supportedSources,verbatim,forbiddenPresent,proxyPass:!!proxyPass,requiresManualReview:answer?.status==='citation_ids_valid'};
}
