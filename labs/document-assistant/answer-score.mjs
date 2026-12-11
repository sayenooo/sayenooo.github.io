export function score(c,a){
 const claims=a?.claims||[];const accepted=a?.status==="citation_ids_valid";
 const norm=s=>String(s).normalize("NFKC").toLowerCase();
 const escapeRE=s=>s.replace(/[.*+?^${}()|[\]\\]/g,"\\$&");
 const match=c.expected!==null&&claims.some(x=>new RegExp("(^|[^\\p{L}\\p{N}])"+escapeRE(norm(c.expected))+"($|[^\\p{L}\\p{N}])","u").test(norm(x.text)));
 const citations=accepted&&claims.length>0&&claims.every(x=>Array.isArray(x.citations)&&x.citations.length>0&&x.citations.every(id=>c.evidence.some(e=>e.id===id)));
 return {status:a?.status||"missing",expectedTokenPresent:!!match,citationIdsValid:!!citations,proxyPass:c.answerable?!!(accepted&&match&&citations):a?.status==="abstained",requiresHumanEntailmentReview:accepted};
}
