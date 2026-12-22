// Chuyển ngữ Việt - Anh. Từ điển ở data/en.json, khóa là nguyên văn tiếng Việt.
// Sửa câu tiếng Việt mà chưa sửa bản dịch thì trang Anh hiện lại câu tiếng Việt, tránh dùng bản dịch cũ.
const NN=(()=>{
  let s=new URLSearchParams(location.search).get("lang");
  try{s=s||localStorage.getItem("ngon-ngu");if(s)localStorage.setItem("ngon-ngu",s==="en"?"en":"vi")}catch{}
  return s==="en"?"en":"vi"})();
let TD={};
const THIEU=new Set();
const COVIET=/[ăâđêôơưàáảãạằắẳẵặầấẩẫậèéẻẽẹềếểễệìíỉĩịòóỏõọồốổỗộờớởỡợùúủũụừứửữựỳýỷỹỵ]/i;
function t(s,b){
  let r=s;
  if(NN==="en"&&s&&TD[s])r=TD[s];
  else if(NN==="en"&&s&&COVIET.test(s))THIEU.add(s);
  if(b)for(const k in b)r=r.replace("{"+k+"}",()=>b[k]);
  return r}
const THANG=["Jan","Feb","Mar","Apr","May","Jun","Jul","Aug","Sep","Oct","Nov","Dec"];
function ngayChu(d){if(!d)return"";const[y,m,n]=d.split("-");return NN==="en"?+n+" "+THANG[m-1]+" "+y:n+"/"+m+"/"+y}
const themNN=u=>NN==="en"?u+(u.includes("?")?"&":"?")+"lang=en":u;
async function napNgonNgu(){
  const b=document.createElement("button");b.type="button";b.className="nn";
  b.textContent=NN==="en"?"Tiếng Việt":"English";b.lang=NN==="en"?"vi":"en";
  b.onclick=()=>{const u=new URL(location.href);u.searchParams.set("lang",NN==="en"?"vi":"en");location.href=u};
  document.querySelector("nav").append(b);
  if(NN!=="en")return;
  const r=await fetch("data/en.json",{cache:"no-cache"});if(!r.ok)throw Error("en.json "+r.status);
  TD=await r.json();
  document.documentElement.lang="en";document.title=t(document.title);
  const w=document.createTreeWalker(document.body,NodeFilter.SHOW_TEXT);
  while(w.nextNode()){const n=w.currentNode,s=n.data.trim();if(s&&n.parentElement.tagName!=="SCRIPT"&&n.parentElement!==b)n.data=n.data.replace(s,()=>t(s))}
  for(const e of document.querySelectorAll("[placeholder],[aria-label]"))for(const a of["placeholder","aria-label"])if(e.hasAttribute(a))e.setAttribute(a,t(e.getAttribute(a)));
  for(const a of document.querySelectorAll('nav a[href$=".html"]'))a.href=themNN(a.getAttribute("href"));
}
// Ghi chú ở bản Anh khi còn đoạn chưa dịch
function baoThieu(){
  if(NN!=="en")return;
  let p=document.getElementById("thieu");
  if(!p){p=document.createElement("p");p.id="thieu";p.className="phu";document.querySelector("header").append(p)}
  p.textContent="Unofficial translation. The Vietnamese original prevails."+(THIEU.size?" Some recent items have not been translated yet and are shown in Vietnamese.":"")}
