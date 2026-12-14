const cards = [...document.querySelectorAll('.pkg')];
async function recommend(){
 const ua=navigator.userAgentData;
 const platform=ua?.platform||navigator.platform;
 if(/iPhone|iPad|Android/.test(navigator.userAgent)||(/Mac/.test(platform)&&navigator.maxTouchPoints>1))return;
 const start=/Win/.test(platform)?0:/Mac/.test(platform)?2:-1;
 if(start<0)return;
 let ids=[start,start+1];
 try{
 const {architecture,bitness}=await ua.getHighEntropyValues(['architecture','bitness']);
 if(bitness==='32')return;
 if(bitness==='64'&&['arm','x86'].includes(architecture))ids=[start+(architecture==='arm'?(start?0:1):(start?1:0))];
 }catch{}
 ids.forEach(i=>cards[i].classList.add('pick'));
 const da=document.documentElement.lang==='da';
 document.querySelector('#hint').textContent=ids.length===1?(da?'Anbefalet til din enhed · ':'Recommended for this device · ')+cards[ids[0]].dataset.label:(da?'Tjek processoren før du vælger en af de markerede pakker.':'Check your processor before choosing a highlighted package.');
}
recommend();
async function stable(){
 const res=await fetch('https://api.github.com/repos/Bib007/JWPUB_Studio/releases/latest',{credentials:'omit',referrerPolicy:'no-referrer'});
 if(!res.ok)return;
 const r=await res.json();
 if(r.prerelease!==false||r.draft!==false||!/^v\d+\.\d+\.\d+$/.test(r.tag_name))return;
 const links=[...document.querySelectorAll('[data-file]')];
 const urls=links.map(a=>'https://github.com/Bib007/JWPUB_Studio/releases/download/'+r.tag_name+'/'+a.dataset.file);
 if(!urls.every(url=>r.assets.some(a=>a.browser_download_url===url&&a.state==='uploaded'&&a.size>0)))return;
 links.forEach((a,i)=>a.href=urls[i]);
 document.querySelector('#version').textContent=r.tag_name;
}
stable().catch(()=>{});