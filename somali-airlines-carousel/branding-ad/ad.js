const {chromium}=require('playwright'),fs=require('fs');
const B='/tmp/claude-0/s/518169355190/scratchpad/book/', F='/tmp/claude-0/s/518169355190/scratchpad/car/fonts/';
const pg=n=>`file://${B}p${n}-${String(n).padStart(n>=10?2:2,'0')}.png`;
// crop(page,[x,y,w,h],BW,BH) -> style showing that page region covering a BWxBH box
const crop=(n,[x,y,w,h],BW,BH)=>{const s=Math.max(BW/w,BH/h),ox=(BW-w*s)/2,oy=(BH-h*s)/2;return `width:${BW}px;height:${BH}px;background:url(${pg(n)}) no-repeat;background-size:${2000*s}px ${1125*s}px;background-position:${ox-x*s}px ${oy-y*s}px`};
const logo=(BW)=>`<div style="${crop(1,[115,105,665,165],BW,BW*165/665)}"></div>`;
const N=11;
const EV='/tmp/claude-0/s/518169355190/scratchpad/event/';
const img=(f,BW,BH,pos='center')=>`width:${BW}px;height:${BH}px;background:url(file://${EV}${f}.jpg) ${pos}/cover no-repeat`;
const band=(i,kick,head,body,bg='#4189DD',col='#fff')=>`<div style="position:absolute;left:0;right:0;bottom:0;top:${i};background:${bg};color:${col};padding:64px 72px">
 <p class="k">${kick}</p><h2 class="h">${head}</h2>${body?`<p class="b">${body}</p>`:''}</div>`;
const num=(i,c='#fff')=>`<div class="n" style="color:${c}">${i} / ${N}</div>`;
const slides=[
`<div style="${crop(3,[580,10,1350,700],1080,560)}"></div>
 <div style="position:absolute;left:0;right:0;top:560px;bottom:0;background:#4189DD;padding:90px 72px">${logo(380)}
 <h1 class="h" style="font-size:100px;margin-top:70px;color:#fff">How we built<br>the Somali Airlines<br>brand.</h1></div>
 <div class="n">Swipe →</div>`,
`<div style="position:absolute;inset:0;background:#4189DD"></div><div style="position:absolute;right:-40px;top:0;${crop(1,[1100,60,640,1065],620,1032)}"></div>
 <div style="position:absolute;left:72px;top:110px;width:560px;color:#fff"><p class="k">01 · THE IDEA</p><h2 class="h" style="font-size:84px">One star.<br>One flight path.</h2>
 <p class="b" style="margin-top:40px">The S is a flight path climbing towards the star of the Somali flag. Simple enough for a tail fin and an app icon.</p></div>${num(2)}`,
`<div style="${crop(12,[0,0,2000,1125],1080,640)}"></div>${band('640px','02 · THE LOGO','Clear on blue, white or navy.','Four versions, one rule: white on logo blue first. The Arabic name sits beside it, never inside it.')}${num(3)}`,
`<div style="${crop(15,[0,0,2000,1125],1080,608)}"></div>${band('608px','03 · COLOUR','Blue you can see from across the street.','Logo blue leads. Deep blue, navy, pale blue and a little gold support it. Flat colour only.','#fff','#0B2545')}${num(4,'#0B2545')}`,
`<div style="${crop(19,[0,0,2000,640],1080,620)}"></div>${band('620px','04 · TYPE AND PATTERN','Wings, waves and the star.','Montserrat for headlines, Rubik for reading. The pattern is built on a square grid and always cropped at the edge.')}${num(5)}`,
`<div style="${crop(22,[800,230,1110,800],1080,780)}"></div>${band('780px','05 · THE AIRCRAFT','Our biggest piece of branding.','White body, a blue stripe nose to tail, and the S and star on a blue fin.','#0B2545')}${num(6)}`,
`<div style="position:absolute;left:0;top:0;display:grid;grid-template-columns:540px 540px">
 <div style="grid-column:1/3;${crop(29,[0,180,1480,620],1080,420)}"></div><div style="${crop(32,[700,60,1300,1065],540,380)}"></div><div style="${crop(38,[1080,180,800,945],540,380)}"></div></div>
 ${band('800px','06 · THE BRAND IN USE','On every ticket, shirt and screen.','Boarding passes, staff wear, the app and social posts. One look, everywhere a passenger looks.')}${num(7)}`,
`<div style="${img('cover',1080,700)}"></div>${band('700px','07 · LAUNCH DAY','From the brand book to the apron.','We designed the whole ceremony site in 3D first: the aircraft stand, red carpet, stage and six guest bays.','#0B2545')}${num(8)}`,
`<div style="${img('seats',1080,760)}"></div>${band('760px','08 · THE GUESTS','Every seat faces the aircraft.','200 guest chairs under bays draped in the brand blue and white, with the aircraft behind the stage.')}${num(9)}`,
`<div style="display:grid;grid-template-columns:1fr;"><div style="${img('gift',1080,380)}"></div><div style="${img('vip',1080,380)}"></div></div>${band('760px','09 · THE VIPS','The brand on every seat.','30 lounge chairs with a Somali Airlines stole and cap waiting for each guest of honour.','#0B2545')}${num(10)}`,
`<div style="position:absolute;inset:0;background:#4189DD"></div><div style="position:absolute;right:0;bottom:0;${crop(59,[1050,250,950,875],600,560)}"></div>
 <div style="position:absolute;left:72px;top:120px;right:72px;color:#fff"><p class="k">ONE BRAND · ONE DAY</p><h2 class="h" style="font-size:96px">Our skies.<br>Our pride.<br>Our future.</h2>
 <p class="b" style="margin-top:36px;max-width:520px">A 59-page brand book and a national ceremony, from one team.</p></div>
 <p style="position:absolute;left:72px;top:660px;color:#fff;font:700 32px M">Branding and event by<br>Maamuus Event Management</p><img src="file://../maamuus-brand/contact-bar.png" style="position:absolute;left:72px;top:1150px;width:936px;border-radius:14px;box-shadow:0 12px 30px #0005;z-index:5">${num(11)}`
];
const html=`<html><head><style>@font-face{font-family:M;src:url(file://${F}m.woff2);font-weight:100 900}@font-face{font-family:R;src:url(file://${F}r.woff2);font-weight:300 900}
*{margin:0;box-sizing:border-box}body{background:#777}.s{width:1080px;height:1350px;position:relative;overflow:hidden;background:#fff;font-family:R}
.h{font-family:M;font-weight:800;line-height:1;letter-spacing:-.02em;font-size:68px}.k{font:700 24px M;letter-spacing:.06em;margin-bottom:20px;opacity:.85}.b{font-size:30px;line-height:1.4;margin-top:24px;max-width:900px}
.n{position:absolute;right:56px;bottom:48px;font:700 24px M;color:#fff}</style></head><body>${slides.map((s,i)=>`<section class="s" id="s${i+1}">${s}</section>`).join('')}</body></html>`;
fs.writeFileSync('ad.html',html);
(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:1080,height:1350}});await p.goto('file://'+process.cwd()+'/ad.html');await p.evaluate(()=>document.fonts.ready);
for(let i=1;i<=slides.length;i++)await p.locator('#s'+i).screenshot({path:`/home/user/slmanbdulahi/somali-airlines-carousel/branding-ad/ad-slide-${i}.png`});await b.close()})();
