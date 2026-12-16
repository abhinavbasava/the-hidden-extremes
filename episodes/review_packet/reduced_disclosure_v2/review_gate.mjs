// Proposed V2 gate; does not generate review decisions.
function parseCSV(s){
 s=s.replace(/^\uFEFF/,"");let rows=[],r=[],v="",q=false,closed=false;
 for(let i=0;i<s.length;i++){let c=s[i];if(q){if(c==='"'){if(s[i+1]==='"'){v+='"';i++;}else{q=false;closed=true;}}else v+=c;continue;}
 if(c==='"'){if(v||closed)throw Error("bad quote");q=true;}else if(c===","||c==="\n"||c==="\r"){r.push(v);v="";closed=false;if(c!==","){if(c==="\r"&&s[i+1]==="\n")i++;rows.push(r);r=[];}}else{if(closed)throw Error("bad closing quote");v+=c;}}
 if(q)throw Error("unclosed quote");if(v||r.length||closed){r.push(v);rows.push(r);}const header=rows.shift()||[];if(!header.length||header.some(x=>!x)||new Set(header).size!==header.length||rows.some(x=>x.length!==header.length))throw Error("bad CSV shape");
 return {header,rows:rows.map(x=>Object.fromEntries(header.map((k,i)=>[k,x[i]])))};
}
function urlKey(v){
 const m=String(v??"").trim().match(/^https?:\/\/([a-z0-9.-]+\.[a-z0-9-]+)(?::(\d+))?(\/[^?#\s]*)?(?:\?([^#\s]*))?(?:#[^\s]*)?$/i);
 if(!m||m[1].includes("..")||m[1].split(".").some(x=>!x||x.startsWith("-")||x.endsWith("-"))||m[2]&&(+m[2]<1||+m[2]>65535))return null;
 try{const q=(m[4]||"").split("&").filter(Boolean).map(x=>{const i=x.indexOf("=");return [decodeURIComponent((i<0?x:x.slice(0,i)).replace(/\+/g," ")),decodeURIComponent((i<0?"":x.slice(i+1)).replace(/\+/g," "))];}).filter(([k])=>!/^utm_|^(fbclid|gclid|mc_cid|mc_eid)$/i.test(k)).sort((a,b)=>a[0].localeCompare(b[0])||a[1].localeCompare(b[1]));return m[1].toLowerCase()+(!m[2]||["80","443"].includes(m[2])?"":":"+m[2])+(m[3]||"/").replace(/\/+/g,"/").replace(/\/$/,"")+"?"+JSON.stringify(q);}catch{return null;}
}
function reviewGate(R,A,B=null,F=null,M=null,today="2026-12-15",urlKey){
 const errors=[],flags=[],s=x=>String(x??"").trim(),l=x=>s(x).toLowerCase(),u=x=>s(x).toUpperCase();
 const d=x=>l(x).startsWith("merge_with:")?"merge_with:"+u(s(x).slice(11)):l(x),keep=x=>x==="keep"||x.startsWith("merge_with:");
 const date=x=>{x=s(x);if(!/^\d{4}-\d{2}-\d{2}$/.test(x)||x>today)return false;const a=new Date(x+"T00:00:00Z");return !isNaN(a)&&a.toISOString().slice(0,10)===x;};
 const ctx=["region","states","start","end"],sup=["ground_start_support","ground_middle_support","ground_end_support","geographic_edge_support","transport_support"],status=["supported","contradicted","insufficient","not_applicable"];
 const src=["url","title","evidence_chain","access_date","locator","evidence_type","date_and_location_match","observation_scope"];
 const fields=["episode_id",...ctx,"research_query","independent_decision","reason","surface_smoke_evidence","alternative_sources_checked","review_date","initials","proposed_family","boundary_request","boundary_request_details","family_link_basis","family_uncertainty","evidence_status","prior_outcome_exposure_disclosed","ai_assistance_disclosed","search_log","competing_source_assessment","measurement_quality_notes",...sup,...[1,2].flatMap(i=>src.map(k=>`source_${i}_${k}`))];
 const required=(r,keys,p)=>keys.forEach(k=>{if(!s(r[k]))errors.push(`${p}: missing ${k}`);}),header=(t,keys,p)=>keys.forEach(k=>{if(!t.header.includes(k))errors.push(`${p}: absent column ${k}`);});
 function index(t,p){let m=new Map();for(const r of t.rows){const e=s(r.episode_id);if(!/^E\d{3}$/.test(e)||m.has(e))errors.push(`${p}: invalid/duplicate ID ${e}`);else m.set(e,r);}return m;}
 header(R,["episode_id",...ctx],"roster");const r=index(R,"roster");if(!r.size)errors.push("empty roster");
 const exact=(m,p)=>{if(m.size!==r.size||[...r.keys()].some(e=>!m.has(e)))errors.push(`${p}: roster mismatch`);};
 function sources(x,p){let keys=[],chains=[];for(const i of [1,2]){const f=k=>x[`source_${i}_${k}`];required(x,src.map(k=>`source_${i}_${k}`),p);const key=urlKey(f("url"));if(!key)errors.push(`${p}: invalid URL ${i}`);keys.push(key);chains.push(l(f("evidence_chain")).replace(/\s+/g," "));if(!date(f("access_date"))||s(f("access_date"))>s(x.review_date))errors.push(`${p}: invalid source date ${i}`);if(!["surface","incident","transport","analysis","notice"].includes(l(f("evidence_type"))))errors.push(`${p}: invalid source type ${i}`);}if(keys[0]===keys[1]||chains[0]===chains[1])errors.push(`${p}: duplicate source/evidence chain`);}
 function groups(m,p,df,ff){let g=new Map();for(const [e,x] of m){const z=d(x[df]),f=s(x[ff]);if(!keep(z)){if(f)errors.push(`${p} ${e}: excluded family must be blank`);continue;}if(!/^R_E\d{3}$/.test(f)){errors.push(`${p} ${e}: invalid family`);continue;}if(!g.has(f))g.set(f,[]);g.get(f).push(e);if(z.startsWith("merge_with:")){const t=z.slice(11);if(t===e||!m.has(t)||d(m.get(t)[df])!=="keep"||s(m.get(t)[ff])!==f)errors.push(`${p} ${e}: invalid direct merge target`);}}
 for(const [f,ids] of g)if(f!=="R_"+ids.sort()[0])errors.push(`${p}: noncanonical family ${f}`);}
 function one(t,p){header(t,fields,p);const m=index(t,p);exact(m,p);const ids=new Set();for(const [e,x] of m){if(!r.has(e))continue;const o=r.get(e),k=p+" "+e,z=d(x.independent_decision),g=l(x.surface_smoke_evidence),ev=l(x.evidence_status);
 for(const c of ctx)if(s(x[c])!==s(o[c]))errors.push(`${k}: modified ${c}`);
 required(x,["reason","alternative_sources_checked","prior_outcome_exposure_disclosed","ai_assistance_disclosed"],k);if(!date(x.review_date)||!/^[A-Z]{2,4}$/.test(u(x.initials)))errors.push(`${k}: invalid date/initials`);ids.add(u(x.initials));
 if(!/^(keep|exclude|merge_with:E\d{3})$/.test(z)||!["yes","no","unclear"].includes(g))errors.push(`${k}: invalid decision/evidence`);
 if(l(o.region)!=="west"){if(z!=="exclude"||g!=="unclear"||ev!=="scope_only")errors.push(`${k}: invalid scope row`);continue;}
 required(x,["search_log","competing_source_assessment","measurement_quality_notes","boundary_request","evidence_status",...sup],k);for(const c of sup)if(!status.includes(l(x[c])))errors.push(`${k}: invalid ${c}`);
 const br=l(x.boundary_request);if(!["none","trim","split","uncertain"].includes(br))errors.push(`${k}: invalid boundary`);if(br!=="none"){required(x,["boundary_request_details"],k);flags.push(`${k}: pending boundary ${br}`);}
 if(({yes:"supported",no:"contradicted",unclear:"insufficient"})[g]!==ev)errors.push(`${k}: inconsistent evidence status`);
 if(keep(z)){if(g!=="yes")errors.push(`${k}: retention requires yes`);sources(x,k);required(x,["family_link_basis","family_uncertainty"],k);
 if(l(x.ground_middle_support)!=="supported"||sup.some(c=>l(x[c])==="contradicted"))errors.push(`${k}: unsupported/contradicted ground evidence`);
 if(s(x.start)!==s(x.end)&&["ground_start_support","ground_end_support"].some(c=>l(x[c])==="not_applicable"))errors.push(`${k}: multiday edges cannot be not_applicable`);
 if(["geographic_edge_support","transport_support"].some(c=>l(x[c])==="not_applicable")||br==="none"&&sup.some(c=>l(x[c])==="insufficient"))errors.push(`${k}: unresolved support`);}
 else for(const i of [1,2])if(s(x[`source_${i}_url`])&&!urlKey(x[`source_${i}_url`]))errors.push(`${k}: invalid optional URL`);
 }if(ids.size!==1)errors.push(`${p}: inconsistent identity`);groups(m,p,"independent_decision","proposed_family");return {m,who:[...ids][0]};}
 const a=one(A,"A");if(!B)return {errors,flags};const b=one(B,"B");if(a.who===b.who)errors.push("shared reviewer identity");
 const west=[...r.keys()].filter(e=>l(r.get(e).region)==="west"),p=west.filter(e=>a.m.has(e)&&b.m.has(e));
 function kappa(x,y){const n=x.length;if(!n)return null;const cats=[...new Set([...x,...y])],po=x.filter((v,i)=>v===y[i]).length/n,pe=cats.reduce((z,c)=>z+x.filter(v=>v===c).length*y.filter(v=>v===c).length/n**2,0);return {n,observed:po,kappa:pe>=1?null:(po-pe)/(1-pe)};}
 const vals=(m,k,fn=l)=>p.map(e=>fn(m.get(e)[k])),cls=x=>d(x).startsWith("merge_with:")?"merge":d(x);
 for(const e of p)for(const k of ["independent_decision","surface_smoke_evidence","proposed_family","boundary_request"])if(l(a.m.get(e)[k])!==l(b.m.get(e)[k]))flags.push(`${e}: disagreement ${k}`);
 let pairs=0,same=0;const both=p.filter(e=>keep(d(a.m.get(e).independent_decision))&&keep(d(b.m.get(e).independent_decision)));for(let i=0;i<both.length;i++)for(let j=i+1;j<both.length;j++){const e=both[i],f=both[j];pairs++;if((a.m.get(e).proposed_family===a.m.get(f).proposed_family)===(b.m.get(e).proposed_family===b.m.get(f).proposed_family))same++;}
 const counts={west:west.length,scope:r.size-west.length,decision:kappa(vals(a.m,"independent_decision",cls),vals(b.m,"independent_decision",cls)),ground:kappa(vals(a.m,"surface_smoke_evidence"),vals(b.m,"surface_smoke_evidence")),exact:kappa(vals(a.m,"independent_decision",d),vals(b.m,"independent_decision",d)),familyPairAgreement:pairs?same/pairs:null,familyPairs:pairs};
 if(F||M){if(!F||!M){errors.push("resolution AND merged sheet required");return {errors,flags,counts};}
 const ffields=["episode_id","final_decision","final_family","resolution_reason","resolution_date","reviewer_A_initials","reviewer_B_initials","boundary_resolution"];
 header(F,ffields,"resolution");header(M,["episode_id",...ctx,"family_id","decision","decision_reason","reviewer_A","reviewer_B","agreement","ground_consistent","resolved_note","reviewer_A_signed","reviewer_B_signed","reviewer_A_source_urls","reviewer_B_source_urls","source_urls"],"merged");
 const f=index(F,"resolution"),m=index(M,"merged");exact(f,"resolution");exact(m,"merged");groups(f,"resolution","final_decision","final_family");
 for(const [e,z] of f){if(!r.has(e)||!a.m.has(e)||!b.m.has(e)||!m.has(e))continue;const x=a.m.get(e),y=b.m.get(e),o=r.get(e),v=m.get(e),k="final "+e,j=d(z.final_decision),j1=d(x.independent_decision),j2=d(y.independent_decision),g1=l(x.surface_smoke_evidence),g2=l(y.surface_smoke_evidence),g=g1===g2?g1:([g1,g2].includes("no")?"no":"unclear");
 required(z,ffields.filter(c=>c!=="final_family"),k);if(!date(z.resolution_date)||s(z.resolution_date)<s(x.review_date)||s(z.resolution_date)<s(y.review_date)||u(z.reviewer_A_initials)!==a.who||u(z.reviewer_B_initials)!==b.who)errors.push(`${k}: invalid dual resolution acknowledgement`);
 if(!/^(keep|exclude|merge_with:E\d{3})$/.test(j)||(l(o.region)!=="west"&&j!=="exclude")||(j1===j2&&j!==j1))errors.push(`${k}: incompatible final decision`);
 const pending=l(o.region)==="west"&&[x,y].some(t=>l(t.boundary_request)!=="none");if(l(z.boundary_resolution)!==(pending?"dismissed":"none"))errors.push(`${k}: unresolved boundary; accepted change needs new roster/review`);
 if(keep(j)){if(g!=="yes")errors.push(`${k}: both original ground assessments must be yes`);sources(x,k+" A");sources(y,k+" B");if(s(v.family_id)!==s(z.final_family))errors.push(`${k}: final family not explicit`);
 for(const [role,t] of [["A",x],["B",y]]){if(l(t.ground_middle_support)!=="supported"||["geographic_edge_support","transport_support"].some(c=>l(t[c])!=="supported")||["ground_start_support","ground_end_support"].some(c=>l(t[c])!=="supported"&&!(s(t.start)===s(t.end)&&l(t[c])==="not_applicable")))errors.push(`${k}: ${role} unresolved support cannot be dismissed for retention`);}}
 for(const c of ctx)if(s(v[c])!==s(o[c]))errors.push(`${k}: merged context changed`);
 if(d(v.decision)!==j||d(v.reviewer_A)!==j1||d(v.reviewer_B)!==j2||l(v.agreement)!==(j1===j2?"yes":"no")||l(v.ground_consistent)!==g)errors.push(`${k}: merged decisions not faithful`);
 if(s(v.reviewer_A_signed)!==`${s(x.review_date)} ${s(x.initials)}`||s(v.reviewer_B_signed)!==`${s(y.review_date)} ${s(y.initials)}`)errors.push(`${k}: merged signatures differ`);
 const urls=t=>[t.source_1_url,t.source_2_url].map(s).filter(Boolean);if(s(v.reviewer_A_source_urls)!==urls(x).join(" ")||s(v.reviewer_B_source_urls)!==urls(y).join(" ")||s(v.source_urls)!==[...new Set([...urls(x),...urls(y)])].join(" "))errors.push(`${k}: merged source provenance changed`);
 if(!s(v.decision_reason)||!s(v.resolved_note).includes(s(z.resolution_date))||!s(v.resolved_note).includes(s(z.resolution_reason)))errors.push(`${k}: dated resolution not preserved`);
 if(keep(j)&&s(v.family_id)!==s(o.family_id)&&!l(v.resolved_note).includes("family"))errors.push(`${k}: family change needs written rationale`);
 }}
 return {errors,flags,counts};
}
export {parseCSV,urlKey,reviewGate};
