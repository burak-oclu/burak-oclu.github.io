/* Local-only student tools. No network or persistent storage. */
(function(){
"use strict";
const tidy=s=>String(s||"").replace(/\s+/g," ").trim();
const norm=s=>tidy(s).normalize("NFC").toLowerCase().replace(/[’‘]/g,"'");
const yp="(?:[12]\\d{3}[a-z]?|n\\.\\s*d\\.(?:-?[a-z])?)";
const yn=s=>norm(s).replace(/\s+/g,"");
const token="[\\p{L}][\\p{L}\\p{M}'’\\-]*";
const surname="(?:(?:de|del|van|von|da|di|der|den|la|le|dos|du)\\s+)*"+token;
function parseRef(raw){
 const entries=[],warnings=[];let current=null;
 for(const [i,line] of String(raw).split(/\r?\n/).entries()){
  const t=tidy(line).replace(/^(?:\[\d+\]|\d+[.)])\s+/,"");
  if(!t||/^(references|reference list|bibliography|kaynakça|kaynaklar)$/iu.test(t))continue;
  const m=new RegExp("\\(("+yp+")(?:,\\s*[^()]*)?\\)","iu").exec(t);
  if(m&&m.index>0&&m.index<300){
   const author=t.slice(0,m.index).trim();
   const names=[...author.matchAll(new RegExp("(?:^|,\\s*|&\\s*|…\\s*)("+surname+"),\\s*\\p{Lu}\\.","gu"))].map(x=>norm(x[1]));
   const person=names.length>0,org=norm(author.replace(/\s*\[[^\]]+\]$/,"").replace(/\.$/,""));
   const explicit=/\[([^\]]+)\]$/.exec(author);
   const acronym=org.split(/\s+/).filter(w=>!/^(of|the|and|for|in|ve|ile)$/i.test(w)).map(w=>w[0]).join("");
   current={line:i+1,text:t,author,names:person?names:[org],person,year:yn(m[1]),aliases:person?[]:[explicit?norm(explicit[1]):"",acronym].filter(v=>v.length>=2),etal:author.includes("…")};
   entries.push(current);
  }else if(current&&(/^\s/.test(line)||/^(https?:\/\/|doi:)/i.test(t))){current.text+=" "+t;}
  else{warnings.push({line:i+1,text:t});current=null;}
 }
 return {entries,warnings};
}
function parseCites(text,entries){
 const found=[],seen=new Set();
 const add=(a,y)=>{
  a=tidy(a).replace(/^(?:see(?: also)?|e\.g\.,?|cf\.)\s+/i,"");
  if(!a||!/\p{L}/u.test(a)||a.length>180)return;
  const et=/\s+(?:et al\.?|vd\.?|ve ark\.?)$/iu;
  const multi=et.test(a), clean=a.replace(et,"").replace(/\s*\[[^\]]+\]$/,"");
  const names=multi?[norm(clean)]:clean.split(/\s+(?:&|and|ve)\s+/iu).map(norm);
  const year=yn(y),key=names.join("|")+"|"+multi+"|"+year;
  if(seen.has(key))return;seen.add(key);found.push({author:a,year,names,multi});
 };
 const par=new RegExp("^(.+?),\\s*("+yp+")(?=\\s*(?:,|$))","iu");
 for(const m of text.matchAll(/\(([^()\n]{1,600})\)/g))for(const p of m[1].split(";")){
  const x=par.exec(p.trim());if(!x)continue;add(x[1],x[2]);
  let tail=p.trim().slice(x[0].length),n;const more=new RegExp("^\\s*,\\s*("+yp+")(?=\\s*(?:,|$))","iu");
  while((n=more.exec(tail))){add(x[1],n[1]);tail=tail.slice(n[0].length);}
 }
 const known=new Set();
 for(const r of entries){known.add(r.names[0]);for(const a of r.aliases)known.add(a);if(r.person&&r.names.length===2)for(const sep of [" and "," & "," ve "])known.add(r.names.join(sep));if(r.person&&r.names.length>=3)for(const suffix of [" et al."," vd."," ve ark."])known.add(r.names[0]+suffix);}
 const variants=[...known].sort((a,b)=>b.length-a.length);
 const upper="\\p{Lu}[\\p{L}\\p{M}'’\\-]*",us="(?:(?:de|del|van|von|da|di|der|den|la|le|dos|du)\\s+)*"+upper;
 const generic=new RegExp("("+us+"(?:\\s+(?:et al\\.|vd\\.|ve ark\\.)|\\s+(?:and|&|ve)\\s+"+us+")?)\\s*$","u");
 for(const m of text.matchAll(new RegExp("\\(("+yp+")(?:,\\s*[^()]*)?\\)","giu"))){
  const before=text.slice(Math.max(0,m.index-240),m.index).trimEnd(),b=norm(before);
  const a=variants.find(v=>b.endsWith(v)&&(!b[b.length-v.length-1]||!/[\p{L}\p{M}]/u.test(b[b.length-v.length-1])));
  if(a){add(a,m[1]);continue;}const g=generic.exec(before);if(g)add(g[1],m[1]);
 }
 return found;
}
function identity(c,r){
 const n=c.names[0];
 if(!r.person){const full=c.names.join(" and ");return !c.multi&&(r.names[0]===n||r.names[0]===full||r.aliases.includes(n));}
 if(c.multi)return n===r.names[0]&&(r.names.length>=3||r.etal);
 return r.names.length===c.names.length&&c.names.every((v,i)=>v===r.names[i]);
}
function audit(text,raw){
 const {entries,warnings}=parseRef(raw),cites=parseCites(text,entries),used=new Set(),review=new Set();
 const rows=cites.map(c=>{
  const same=entries.filter(r=>identity(c,r)),exact=same.filter(r=>r.year===c.year);
  exact.forEach(r=>used.add(r));
  if(exact.length)return {...c,status:exact.length===1?"matched":"ambiguous",refs:exact};
  if(same.length){same.forEach(r=>review.add(r));return {...c,status:"year",refs:same};}
  const partial=entries.filter(r=>r.names[0]===c.names[0]||r.aliases.includes(c.names[0]));
  if(partial.length){partial.forEach(r=>review.add(r));return {...c,status:"authors",refs:partial};}
  return {...c,status:"missing",refs:[]};
 });
 const unused=entries.filter(r=>!used.has(r)&&!review.has(r)),duplicates=[],disorder=[],doiWarnings=[],keys=new Map();
 for(const r of entries){
  const d=r.text.match(/(?:https?:\/\/(?:dx\.)?doi\.org\/|doi:\s*)(10\.\d{4,9}\/\S+)/i),key=d?"doi:"+norm(d[1]).replace(/[.,;]+$/,""):"text:"+norm(r.text);
  if(keys.has(key))duplicates.push(r);else keys.set(key,r);
  if(/\bdoi\s*:|https?:\/\/dx\.doi\.org|https?:\/\/doi\.org\/(?!10\.\d{4,9}\/\S+)/i.test(r.text))doiWarnings.push(r);
 }
 for(let i=1;i<entries.length;i++)if(entries[i-1].names[0].localeCompare(entries[i].names[0],"en",{sensitivity:"base"})>0)disorder.push([entries[i-1],entries[i]]);
 return {rows,unused,duplicates,disorder,doiWarnings,warnings,count:entries.length};
}
const presets={
 essay:[["Introduction","Giriş",10],["Main argument","Temel argüman",40],["Critical discussion","Eleştirel tartışma",40],["Conclusion","Sonuç",10]],
 report:[["Introduction","Giriş",10],["Background / literature","Arka plan / literatür",25],["Analysis","Analiz",35],["Discussion","Tartışma",20],["Conclusion","Sonuç",10]],
 dissertation:[["Introduction","Giriş",10],["Literature review","Literatür taraması",25],["Methodology","Yöntem",15],["Findings","Bulgular",20],["Discussion","Tartışma",20],["Conclusion","Sonuç",10]],
 case:[["Introduction","Giriş",10],["Case background","Vaka arka planı",15],["Problem analysis","Sorun analizi",30],["Options and recommendations","Alternatifler ve öneriler",35],["Conclusion","Sonuç",10]],
 review:[["Introduction","Giriş",10],["Scope / search approach","Kapsam / tarama yaklaşımı",10],["Thematic synthesis","Tematik sentez",50],["Critical evaluation","Eleştirel değerlendirme",20],["Conclusion","Sonuç",10]]
};
function allocate(total,weights){
 if(!Number.isSafeInteger(total)||total<1||total>1000000||!weights.length||weights.some(w=>!Number.isFinite(w)||w<0||w>100)||Math.abs(weights.reduce((a,b)=>a+b,0)-100)>0.000001)throw Error("INPUT");
 const exact=weights.map(w=>total*w/100),out=exact.map(Math.floor);
 const order=exact.map((v,i)=>({i,f:v-out[i]})).sort((a,b)=>b.f-a.f||a.i-b.i);
 let remaining=total-out.reduce((a,b)=>a+b,0);for(let i=0;i<remaining;i++)out[order[i%order.length].i]++;
 return out;
}
if(typeof module!=="undefined"&&module.exports){module.exports={audit,allocate,presets};return;}
const $=id=>document.getElementById(id),tr=document.documentElement.lang==="tr",L=(a,b)=>tr?b:a;
const el=(tag,text,cls)=>{const n=document.createElement(tag);if(text!==undefined)n.textContent=text;if(cls)n.className=cls;return n;};
const download=(text,name)=>{const u=URL.createObjectURL(new Blob([text],{type:"text/plain;charset=utf-8"})),a=el("a");a.href=u;a.download=name;a.click();setTimeout(()=>URL.revokeObjectURL(u),1000);};
async function copy(text,status){try{await navigator.clipboard.writeText(text);status.textContent=L("Copied.","Kopyalandı.");}catch{status.textContent=L("Clipboard unavailable; use Download.","Pano kullanılamıyor; İndir seçeneğini kullanın.");}}
if($("rcc-form")){
 const status=$("rcc-status"),labels={matched:L("Matching author and year","Yazar ve yıl eşleşiyor"),ambiguous:L("Multiple possible references","Birden fazla olası kaynak"),year:L("Possible year mismatch","Olası yıl uyuşmazlığı"),authors:L("Review author names / et al.","Yazar adları / et al. kontrolü"),missing:L("No matching reference detected","Eşleşen kaynak bulunamadı")};
 let report="";
 function reset(){report="";$("rcc-output").hidden=true;status.textContent="";}
 const name=r=>r.author+" ("+r.year+")";
 function show(r){
  const dest=$("rcc-detail");dest.replaceChildren();
  const matched=r.rows.filter(x=>x.status==="matched").length,missing=r.rows.filter(x=>x.status==="missing").length;
  [matched,missing,r.rows.length-matched-missing,r.unused.length].forEach((v,i)=>$("rcc-n"+i).textContent=String(v));
  const summary=L("Unique citation candidates: ","Benzersiz atıf adayları: ")+r.rows.length+" · "+L("Parsed reference entries: ","Ayrıştırılan kaynaklar: ")+r.count;
  $("rcc-summary").textContent=summary;const lines=[summary];
  const section=(title,items)=>{if(!items.length)return;dest.append(el("h3",title));const ul=el("ul",undefined,"stu-findings");for(const [head,detail] of items){const li=el("li");li.append(el("strong",head));if(detail)li.append(el("p",detail,"stu-hint"));ul.append(li);lines.push(head+(detail?" — "+detail:""));}dest.append(ul);};
  if(!r.rows.length||!r.count){const warn=L("No citation candidates or no reference entries were detected. Review the input format; this is not proof of correct referencing.","Atıf adayı veya kaynakça kaydı bulunamadı. Girdi biçimini inceleyin; bu sonuç hatasızlık kanıtı değildir.");dest.append(el("p",warn));lines.push(warn);}
  section(L("Citations to review","İncelenecek atıflar"),r.rows.filter(x=>x.status!=="matched").map(x=>[name(x),labels[x.status]+(x.refs.length?" — "+x.refs.map(name).join("; "):"")]));
  section(L("Potentially unused references","Olası kullanılmayan kaynaklar"),r.unused.map(x=>[name(x),x.text]));
  section(L("Possible duplicates","Olası tekrarlar"),r.duplicates.map(x=>[name(x),x.text]));
  section(L("Alphabetical order","Alfabetik sıralama"),r.disorder.map(x=>[name(x[0])+" → "+name(x[1]),""]));
  section(L("DOI format review","DOI biçimi kontrolü"),r.doiWarnings.map(x=>[name(x),"https://doi.org/…"]));
  section(L("Unparsed lines","Ayrıştırılamayan satırlar"),r.warnings.map(x=>[L("Line ","Satır ")+x.line,x.text]));
  section(L("Detected matches","Tespit edilen eşleşmeler"),r.rows.filter(x=>x.status==="matched").map(x=>[name(x),labels[x.status]]));
  report=lines.join("\n")+ "\n\n"+L("Heuristic review; not proof of correct referencing.","Yaklaşık kontrol; kaynakların doğruluğunun kanıtı değildir.");
  $("rcc-output").hidden=false;status.textContent=L("Review complete. Check flagged items manually.","Kontrol tamamlandı. İşaretlenen kayıtları elle inceleyin.");
 }
 $("rcc-form").addEventListener("submit",e=>{e.preventDefault();const a=$("rcc-text").value,b=$("rcc-refs").value;reset();if(!a.trim()||!b.trim()){status.textContent=L("Enter both texts.","Her iki metni de girin.");return;}if(a.length>300000||b.length>150000){status.textContent=L("Review a smaller section.","Daha küçük bölümleri kontrol edin.");return;}show(audit(a,b));});
 for(const id of ["rcc-text","rcc-refs"])$(id).addEventListener("input",reset);
 $("rcc-example").addEventListener("click",()=>{$("rcc-text").value=L("Digital marketing affects behaviour (Smith, 2022). Jones (2021) highlights trust. Related research (Brown, 2023) supports this.","Dijital pazarlama davranışı etkiler (Smith, 2022). Jones (2021) güveni vurgular. İlgili araştırma (Brown, 2023) bu görüşü destekler.");$("rcc-refs").value="Smith, J. (2022). Digital marketing strategies.\nJones, M. (2020). Consumer trust.\nWilson, A. (2019). Consumer psychology.";reset();status.textContent=L("Fictional example loaded.","Kurgusal örnek yüklendi.");});
 $("rcc-clear").addEventListener("click",()=>{$("rcc-form").reset();reset();$("rcc-text").focus();});
 $("rcc-copy").addEventListener("click",()=>copy(report,status));$("rcc-download").addEventListener("click",()=>download(report,"reference-review.txt"));
}
if($("wcp-form")){
 const status=$("wcp-status"),list=$("wcp-sections");let report="";
 function update(){
  report="";$("wcp-copy").disabled=true;$("wcp-download").disabled=true;$("wcp-result").hidden=true;status.textContent="";
  const rows=[...list.querySelectorAll(".stu-word-row")],total=Number($("wcp-total").value),weights=rows.map(r=>r.querySelector(".stu-weight").value.trim()===""?NaN:Number(r.querySelector(".stu-weight").value));
  const sum=weights.reduce((a,b)=>a+b,0);$("wcp-sum").textContent=Number.isFinite(sum)?sum.toLocaleString(tr?"tr-TR":"en-IE",{maximumFractionDigits:2})+"%":"—";
  let words;try{words=allocate(total,weights);}catch{status.textContent=L("Enter a whole word limit and make the section percentages add up to 100%.","Tam sayı kelime sınırı girin ve bölüm oranlarını toplam %100 yapın.");rows.forEach(r=>{r.querySelector("output").textContent="—";r.querySelector("progress").value=0;});return;}
  const nf=new Intl.NumberFormat(tr?"tr-TR":"en-IE");const lines=[];
  rows.forEach((r,i)=>{const label=r.querySelector(".stu-name").value.trim()||L("Section ","Bölüm ")+(i+1);r.querySelector("output").textContent=nf.format(words[i]);r.querySelector("progress").value=weights[i];lines.push(label+": "+nf.format(words[i])+" "+L("words","kelime")+" ("+weights[i]+"%)");});
  const tol=Number($("wcp-tolerance").value),summary=nf.format(total)+" "+L("words","kelime");$("wcp-target").textContent=summary;
  $("wcp-range").textContent=tol?L("Illustrative permitted range (only if your brief allows it): ","Örnek izin verilen aralık (yalnızca yönerge izin veriyorsa): ")+nf.format(Math.ceil(total*(1-tol/100)))+" – "+nf.format(Math.floor(total*(1+tol/100))):L("No tolerance assumed.","Tolerans varsayılmadı.");
  $("wcp-result").hidden=false;report=summary+"\n"+lines.join("\n")+"\n"+$("wcp-range").textContent;
  $("wcp-copy").disabled=false;$("wcp-download").disabled=false;
 }
 function load(){list.replaceChildren();presets[$("wcp-type").value].forEach((p,i)=>{
  const row=el("div",undefined,"stu-word-row"),name=el("input",undefined,"stu-name"),weight=el("input",undefined,"stu-weight"),out=el("output","—"),bar=el("progress");
  name.value=p[tr?1:0];name.setAttribute("aria-label",L("Section name ","Bölüm adı ")+(i+1));weight.type="number";weight.min="0";weight.max="100";weight.step="0.5";weight.value=p[2];weight.setAttribute("aria-label",L("Percentage for section ","Bölüm yüzdesi ")+(i+1));bar.max=100;bar.setAttribute("aria-label",L("Section share","Bölüm payı"));
  row.append(name,weight,out,bar);list.append(row);
 });update();}
 list.addEventListener("input",update);$("wcp-total").addEventListener("input",update);$("wcp-type").addEventListener("change",load);$("wcp-tolerance").addEventListener("change",update);$("wcp-reset").addEventListener("click",load);
 $("wcp-form").addEventListener("submit",e=>{e.preventDefault();update();});$("wcp-copy").addEventListener("click",()=>copy(report,status));$("wcp-download").addEventListener("click",()=>download(report,"word-count-plan.txt"));load();
}
})();