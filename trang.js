const $=i=>document.getElementById(i);let list=[],at=0;
function show(i){at=(i+list.length)%list.length;const a=list[at],m=new Image();m.alt=a.firstElementChild.alt;m.src=a.href;$("cap").textContent=m.alt;$("stage").replaceChildren(m);$("prev").hidden=$("next").hidden=false;if(!$("dlg").open)$("dlg").showModal()}
document.addEventListener("click",e=>{const a=e.target.closest("a.o");if(!a||e.ctrlKey||e.metaKey)return;e.preventDefault();list=[...a.closest("[data-bo]").querySelectorAll("a.o")];show(list.indexOf(a))});
document.querySelectorAll("#tabs button").forEach(b=>b.onclick=()=>{document.querySelectorAll("#tabs button").forEach(x=>x.setAttribute("aria-pressed",x===b));document.querySelectorAll(".nhom").forEach(n=>n.hidden=n.dataset.bo!==b.dataset.k)});
document.querySelectorAll(".clip").forEach(b=>b.onclick=()=>{const f=document.createElement("iframe");f.src="https://www.youtube-nocookie.com/embed/"+b.dataset.id+"?autoplay=1";f.allow="autoplay; encrypted-media; fullscreen";f.title=b.innerText;$("prev").hidden=$("next").hidden=true;$("cap").textContent=b.innerText;$("stage").replaceChildren(f);list=[];$("dlg").showModal()});
$("prev").onclick=()=>show(at-1);$("next").onclick=()=>show(at+1);$("close").onclick=()=>$("dlg").close();$("dlg").onclose=()=>$("stage").replaceChildren();
$("dlg").onkeydown=e=>{if(!list.length)return;if(e.key==="ArrowLeft")show(at-1);if(e.key==="ArrowRight")show(at+1)};
let x0;$("stage").ontouchstart=e=>x0=e.touches[0].clientX;$("stage").ontouchend=e=>{const d=e.changedTouches[0].clientX-x0;if(list.length&&Math.abs(d)>50)show(at+(d<0?1:-1))};
