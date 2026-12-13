"use strict";
(()=>{
const $=id=>document.getElementById(id),form=$("energy-form"),out=$("energy-results");
if(!form||!out)return;
const eur=n=>typeof n==="number"&&Number.isFinite(n)?n.toLocaleString("en-IE",{style:"currency",currency:"EUR"}):"Not available";
const add=(parent,tag,text)=>{const el=document.createElement(tag);el.textContent=text;parent.append(el);return el;};
function link(parent,label,url){try{const u=new URL(url);if(u.protocol!=="https:")return;const a=add(parent,"a",label);a.href=u.href;a.target="_blank";a.rel="noopener noreferrer";}catch{}}
function sync(){const fuel=$("fuel").value, meter=$("meter").value;
$("electricity").disabled=fuel==="gas";$("gas").disabled=fuel==="electricity";
for(const id of ["meter","profile","night-share","peak-share","weekend-share"])$(id).disabled=fuel==="gas"||(id.includes("share")&&meter==="24h")||(id==="peak-share"&&meter==="day_night");}
$("fuel").addEventListener("change",sync);$("meter").addEventListener("change",sync);sync();
form.addEventListener("submit",async e=>{
e.preventDefault();const button=form.querySelector('button[type="submit"]');if(button.disabled)return;
const v=id=>Number($(id).value),fuel=$("fuel").value,meter=$("meter").value,night=v("night-share")/100,peak=meter==="smart"?v("peak-share")/100:0;
if(fuel!=="gas"&&meter!=="24h"&&night+peak>1){out.textContent="Night plus peak usage cannot exceed 100%.";return;}
const params=new URLSearchParams({market:"roi",fuel,meter,region:$("region").value,payment:$("payment").value,usage_profile:$("profile").value,one_per_supplier:$("one").value,limit:"100"});
if(fuel!=="gas"){params.set("electricity_kwh",String(v("electricity")));if(meter!=="24h"){params.set("night_share",String(night));params.set("peak_share",String(peak));params.set("weekend_share",String(v("weekend-share")/100));}}
if(fuel!=="electricity")params.set("gas_kwh",String(v("gas")));
const current=$("current").value===""?null:v("current");
button.disabled=true;out.textContent="Retrieving current supplier estimates…";
const controller=new AbortController(),timeout=setTimeout(()=>controller.abort(),15000);
try{
const response=await fetch("https://api.alvacompare.com/v1/energy/quote?"+params,{signal:controller.signal,credentials:"omit",referrerPolicy:"no-referrer"});
if(!response.ok)throw Error("API unavailable");
const data=await response.json(),rows=Array.isArray(data.results)?data.results.filter(r=>Number.isFinite(r.first_year_cost)).sort((a,b)=>a.first_year_cost-b.first_year_cost):[];
out.replaceChildren();if(!rows.length){add(out,"p","No matching tariff estimates were returned. Try another meter or payment type.");return;}
add(out,"strong",rows.length+" matching plans · lowest estimated first-year cost first");
const date=new Date(data.data_as_of);add(out,"p","Source: Alva Compare · Data as of: "+(Number.isFinite(date.getTime())?date.toLocaleString("en-IE",{timeZone:"Europe/Dublin"}):"Not provided")+" · VAT included.");
if(!Number.isFinite(date.getTime())||Date.now()-date.getTime()>3*86400000)add(out,"p","Warning: data freshness cannot be confirmed or is older than three days. Verify prices directly.");
for(const [i,r] of rows.entries()){
const card=add(out,"section","");card.className="brt-panel";add(card,"h3",(i+1)+". "+String(r.supplier||"Supplier")+" — "+String(r.tariff_name||"Plan"));
add(card,"p","First year: "+eur(r.first_year_cost)+" · Ongoing annual cost: "+eur(r.ongoing_annual_cost));
if(current!==null)add(card,"p","Estimated first-year saving versus current cost: "+eur(current-r.first_year_cost));
if(Number.isFinite(r.discount_pct))add(card,"p","Reported discount: "+r.discount_pct+"%");
if(r.contract_months!=null)add(card,"p","Contract: "+String(r.contract_months)+" months");
if(typeof r.exit_fee==="number")add(card,"p","Reported exit fee: "+eur(r.exit_fee));
if(Array.isArray(r.flags)&&r.flags.length)add(card,"p","Provider flags this plan for additional checks; confirm eligibility and price.");
if(typeof r.source_url==="string")link(card,"View supplier price list",r.source_url);
}
if(Array.isArray(data.suppliers_without_result)&&data.suppliers_without_result.length)add(out,"p","Some suppliers did not return an eligible tariff for these inputs. The ranking is limited to returned plans.");
}catch{
out.replaceChildren();add(out,"strong","Live tariff data is unavailable.");add(out,"p","No prices have been substituted. You can compare directly at the data provider or choose a CRU-accredited site.");
link(out,"Open Alva Compare","https://www.alvacompare.com/energy/compare");add(out,"p","");link(out,"CRU-accredited comparison websites","https://www.cru.ie/en-ie/consumer-information/switch-supplier/price-comparison-websites/");
}finally{clearTimeout(timeout);button.disabled=false;}
});
})();
