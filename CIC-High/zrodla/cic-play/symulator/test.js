// node test.js PLIK.html KATALOG: klika symulator tak, jak zrobi to kierowca
const {chromium}=require('playwright');(async()=>{const b=await chromium.launch(),p=await b.newPage({viewport:{width:1320,height:900}});let zle=0;const bl=[];p.on('pageerror',e=>bl.push(e.message));
const ok=(c,w)=>{console.log(w?'OK ':'ZLE',c);if(!w)zle++};await p.goto('file://'+require('path').resolve(process.argv[2]));await p.waitForTimeout(500);
const k=t=>p.getByRole('button',{name:t,exact:true}).click(),kom=()=>p.textContent('#kn'),ek=()=>p.evaluate(()=>document.getElementById('c').toDataURL()),z=n=>p.screenshot({path:process.argv[3]+'/sym-'+n+'.png'});
await z(1);await k('MEDIA (CD)');ok('bez przypisania przycisk jest fabryczny',(await kom()).includes('fabrycznie'));
const u=async()=>{for(let i=0;i<3;i++)await p.click('#p');await p.click('#ok');for(let i=0;i<5;i++)await p.click('#p')};await u();const a=await ek();await p.click('#ok');ok('czeka na przycisk',await ek()!=a);await z(2);await k('MEDIA (CD)');await z(3);
await k('MENU');await k('MEDIA (CD)');ok('przypisany przycisk otwiera CarPlay',(await kom()).includes('otworzył'));await k('Głośniej');await z(4);
await k('MEDIA (CD)');ok('na ekranie CarPlay przycisk jest fabryczny',(await kom()).includes('fabrycznie'));await k('BACK');await z(5);
await u();await k('Głośniej');await z(6);await p.click('#ok');await p.click('#ok');await k('MEDIA (CD)');ok('drugie wcisniecie usuwa przypisanie',(await kom()).includes('fabrycznie'));
await p.click('#t1');await p.waitForTimeout(1800);await z(7);await p.click('#ok');await p.waitForTimeout(3000);await z(8);
const tekst=async n=>{await p.waitForTimeout(n);return z.call(null,'aa'+(++nr))};let nr=0;
await p.click('#ce');await p.click('#n');await p.waitForTimeout(1500);await tekst(0);await p.click('#ok');await tekst(1500);await p.waitForTimeout(500);const blad=await ek();
await p.click('#ce');await p.waitForTimeout(1500);await p.click('#p');await p.click('#p');await p.click('#ok');await tekst(3000);ok('Android Auto: bez certyfikatu blad, z nim postep',await ek()!=blad);
await p.click('#a');await p.waitForTimeout(1500);await tekst(0);ok('bez bledow strony',!bl.length);if(bl.length)console.log(bl);await b.close();console.log(zle?'BLEDY: '+zle:'Wszystko dobrze (0 bledow)');process.exit(zle?1:0)})()
