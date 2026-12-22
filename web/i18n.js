// Chuyển ngữ Việt - Anh - Hàn. Từ điển ở data/en.json và data/ko.json, khóa là nguyên văn tiếng Việt.
// Sửa câu tiếng Việt mà chưa sửa bản dịch thì bản nước ngoài hiện lại câu tiếng Việt, tránh dùng bản dịch cũ.
const NGU={vi:"Tiếng Việt",en:"English",ko:"한국어"};
const NN=(()=>{
  let s=new URLSearchParams(location.search).get("lang");
  try{s=s||localStorage.getItem("ngon-ngu");if(s)localStorage.setItem("ngon-ngu",NGU[s]?s:"vi")}catch{}
  return NGU[s]?s:"vi"})();
let TD={};
const THIEU=new Set();
const COVIET=/[ăâđêôơưàáảãạằắẳẵặầấẩẫậèéẻẽẹềếểễệìíỉĩịòóỏõọồốổỗộờớởỡợùúủũụừứửữựỳýỷỹỵ]/i;
function t(s,b){
  let r=s;
  if(NN!=="vi"&&s&&TD[s])r=TD[s];
  else if(NN!=="vi"&&s&&COVIET.test(s))THIEU.add(s);
  if(b)for(const k in b)r=r.replace("{"+k+"}",()=>b[k]);
  return r}
const THANG=["Jan","Feb","Mar","Apr","May","Jun","Jul","Aug","Sep","Oct","Nov","Dec"];
function ngayChu(d){if(!d)return"";const[y,m,n]=d.split("-");return NN==="en"?+n+" "+THANG[m-1]+" "+y:NN==="ko"?y+". "+ +m+". "+ +n+".":n+"/"+m+"/"+y}
const themNN=u=>NN==="vi"?u:u+(u.includes("?")?"&":"?")+"lang="+NN;
async function napNgonNgu(){
  const h=document.createElement("div");h.className="nn";
  for(const k in NGU){
    const b=document.createElement("button");b.type="button";b.lang=k;b.textContent=NGU[k];
    if(k===NN)b.setAttribute("aria-current","true");
    b.onclick=()=>{const u=new URL(location.href);u.searchParams.set("lang",k);location.href=u};
    h.append(b)}
  document.querySelector("nav").append(h);
  if(NN==="vi")return;
  const r=await fetch("data/"+NN+".json",{cache:"no-cache"});if(!r.ok)throw Error(NN+".json "+r.status);
  TD=await r.json();
  document.documentElement.lang=NN;document.title=t(document.title);
  const w=document.createTreeWalker(document.body,NodeFilter.SHOW_TEXT);
  while(w.nextNode()){const n=w.currentNode,s=n.data.trim();if(s&&n.parentElement.tagName!=="SCRIPT"&&!h.contains(n))n.data=n.data.replace(s,()=>t(s))}
  for(const e of document.querySelectorAll("[placeholder],[aria-label]"))for(const a of["placeholder","aria-label"])if(e.hasAttribute(a))e.setAttribute(a,t(e.getAttribute(a)));
  for(const a of document.querySelectorAll('nav a[href$=".html"]'))a.href=themNN(a.getAttribute("href"));
}
// Ghi chú ở bản dịch khi còn đoạn chưa dịch
function baoThieu(){
  if(NN==="vi")return;
  let p=document.getElementById("thieu");
  if(!p){p=document.createElement("p");p.id="thieu";p.className="phu";document.querySelector("header").append(p)}
  const c=NN==="ko"?["비공식 번역입니다. 베트남어 원문이 우선합니다."," 최근 추가된 일부 항목은 아직 번역되지 않아 베트남어로 표시됩니다."]
    :["Unofficial translation. The Vietnamese original prevails."," Some recent items have not been translated yet and are shown in Vietnamese."];
  p.textContent=c[0]+(THIEU.size?c[1]:"")}
