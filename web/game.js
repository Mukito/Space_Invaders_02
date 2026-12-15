(() => {
  'use strict';
  const W = 600, H = 800, canvas = document.querySelector('#game'), ctx = canvas.getContext('2d');
  const $ = (s) => document.querySelector(s);
  const overlay = $('#overlay'), overlayTitle = $('#overlayTitle'), overlayCopy = $('#overlayCopy');
  const images = {};
  const asset = (key, src) => { const img = new Image(); img.src = src; images[key] = img; };
  asset('ship', 'imagens/nave/nave2.png'); asset('bg', 'imagens/cenario/bg.png');
  for (let i=1;i<=4;i++) asset(`scout${i}`, `imagens/aliens/nivel_1/harlien${i}.png`);
  for (let i=1;i<=5;i++) asset(`heavy${i}`, `imagens/aliens/nivel_2/alien${i}.png`);

  const story = {
    intro: ['Após séculos de silêncio, a Frota Xylar emerge da órbita lunar.', 'Sinais de rádio antigos serviram de isca. A linha atmosférica está exposta.', 'Você pilota a Valkyrie-01, última unidade de interceptação orbital.', 'Contenha a invasão. A Terra não terá uma segunda linha de defesa.'],
    waves: [
      ['RÁDIO // ONDA 1: CONTENÇÃO DA VANGUARDA','Os drones Xylar estão mapeando nossas defesas.'],
      ['RÁDIO // ONDA 2: ENXAME BLINDADO','Leituras térmicas confirmam unidades de blindagem pesada.'],
      ['RÁDIO // ONDA 3: NÚCLEO DE COMANDO','O sinal vem da própria frota. Intercepte o núcleo.'],
      ['RÁDIO // ONDA 4: ÚLTIMA BARREIRA','A frota está se reorganizando. Mantenha a posição.'],
      ['RÁDIO // ONDA 5: ECO DO VAZIO','O núcleo de comando está vulnerável. Esta é a última ofensiva.']
    ]
  };
  const mission = [
    ['Contenha a vanguarda.','Drones leves sondam as defesas orbitais. Elimine a formação antes que ela desça.','VANGUARDA XYLAR'],
    ['O enxame blindado.','Unidades pesadas avançam atrás dos flankers. Dois impactos para romper a blindagem.','CLASSE PESADA'],
    ['Encontre o núcleo.','A formação Xylar protege seu centro de comando. Sobreviva e abra caminho.','NÚCLEO XYLAR'],
    ['A frota se reorganiza.','Novas unidades de ataque descem sobre a órbita terrestre.','ESQUADRÃO DE ATAQUE'],
    ['Última linha de defesa.','Destrua a formação final e proteja a atmosfera.','COMANDO XYLAR']
  ];
  const radioLines = ['“Valkyrie-01, responda. Temos contato no lado oculto da Lua.”','“A vanguarda está rompendo o perímetro. Segure a linha.”','“Blindagem pesada detectada. Mire novamente no mesmo alvo.”','“Leitura do núcleo confirmada. Você é nossa única chance.”'];

  let audio = null, muted = false, state = 'intro', score = 0, best = 0;
  try { best = Number(localStorage.getItem('sentinelaBest') || 0) || 0; } catch(_e) { best = 0; }
  let wave = 1, lives = 3, shipX = W/2, elapsed = 0, roundTime = 0, lastTime = 0, radioTimer = 0;
  let aliens=[], shots=[], enemyShots=[], barriers=[], pickups=[], particles=[], ufo=null;
  let direction=1, alienSpeed=48, fireTimer=.8, shotTimer=0, ufoTimer=10, marchTimer=0, power=null, powerTime=0, invulnerable=0;
  let keys = new Set(), touch = {left:false,right:false,fire:false};
  const powerNames = {rapid:'RAPID FIRE',twin:'TIRO DUPLO',aegis:'AEGIS SHIELD',emp:'PULSO EMP',overdrive:'OVERDRIVE'};
  const powerColors = {rapid:'#ffcf69',twin:'#70e2ff',aegis:'#8ba7ff',emp:'#ff80dc',overdrive:'#78f2a8'};
  const clamp=(x,a,b)=>Math.max(a,Math.min(b,x)), rand=(a,b)=>a+Math.random()*(b-a);
  const hit=(a,b)=>a.x < b.x+b.w && a.x+a.w>b.x && a.y<b.y+b.h && a.y+a.h>b.y;

  function makeAudio(){
    if(audio) return;
    try {
      const AC = window.AudioContext || window.webkitAudioContext;
      if(!AC) return;
      audio = new AC();
      const master=audio.createGain(); master.gain.value=.16; master.connect(audio.destination); audio.master=master;
      audio.play=(name)=>{
        if(muted || audio.state==='closed') return;
        try {
          const now=audio.currentTime, osc=audio.createOscillator(), gain=audio.createGain();
          const configs={shot:[760,130,.075,'sawtooth'],alien:[220,80,.12,'square'],player:[115,50,.3,'sawtooth'],ufo:[420,600,.12,'triangle'],wave:[380,900,.14,'sine'],power:[580,900,.11,'square'],march:[100,75,.055,'square'],hit:[260,160,.055,'triangle']};
          const [freq,end,duration,type]=configs[name]||configs.hit; osc.type=type; osc.frequency.setValueAtTime(freq,now);
          if(name==='shot'||name==='alien'||name==='player') osc.frequency.exponentialRampToValueAtTime(Math.max(35,end),now+duration);
          gain.gain.setValueAtTime(.0001,now); gain.gain.exponentialRampToValueAtTime(master.gain.value,now+.008); gain.gain.exponentialRampToValueAtTime(.0001,now+duration);
          osc.connect(gain); gain.connect(master); osc.start(now); osc.stop(now+duration+.02);
        } catch(_e) { /* Som é opcional; gameplay não depende do dispositivo. */ }
      };
    } catch(_e) { audio=null; }
  }
  function sound(name){ if(audio && !muted) audio.play(name); }
  function toggleMute(){ muted=!muted; $('#muteLabel').textContent=muted?'SOM OFF':'SOM ON'; $('#muteButton').setAttribute('aria-pressed',String(muted)); }

  function setPanel(kicker,title,lines,button,foot){
    $('#overlayKicker').textContent=kicker; overlayTitle.innerHTML=title; overlayCopy.innerHTML=lines.map(x=>`<p>${x}</p>`).join('');
    $('#overlayAction').innerHTML=`${button} <span>↗</span>`; $('#overlayFoot').textContent=foot; overlay.classList.remove('hidden');
  }
  function hidePanel(){overlay.classList.add('hidden');}
  function showIntro(){
    state='intro';
    setPanel('SINAL DE SOCORRO RECEBIDO','OPERAÇÃO<br><em>SENTINELA</em>',story.intro,'INICIAR MISSÃO','ENTER OU ESPAÇO PARA AVANÇAR');
  }
  function showWave(){
    state='story'; const lines=story.waves[wave-1];
    setPanel('TRANSMISSÃO DE RÁDIO',`ONDA <em>${String(wave).padStart(2,'0')}</em>`,lines,'INICIAR INTERCEPTAÇÃO','ENTER OU ESPAÇO PARA AVANÇAR');
    const m=mission[wave-1]; $('#missionTitle').textContent=m[0]; $('#missionText').textContent=m[1]; $('#threat').textContent=m[2];
    $('#radioMessage').textContent=`“${lines[1]}”`;
    $('#threatMeter').style.width=`${15+wave*15}%`; $('#wave').innerHTML=`${String(wave).padStart(2,'0')} <small>/ 05</small>`;
  }
  function resetRound(resetPilot=false){
    if(resetPilot){shipX=W/2;lives=3;}
    aliens=[]; shots=[]; enemyShots=[]; barriers=[]; pickups=[]; particles=[]; ufo=null;
    direction=1; alienSpeed=40+wave*8; fireTimer=.7; shotTimer=0; ufoTimer=8; marchTimer=.1; power=null; powerTime=0; invulnerable=0; roundTime=0;
    for(let r=0;r<5;r++) for(let c=0;c<7;c++){
      const kind=wave>=2&&r===0?'armored':wave>=2&&r===1?'flanker':'scout';
      aliens.push({x:77+c*73,y:93+r*50,w:42,h:34,kind,hp:kind==='armored'?2:1,baseY:93+r*50,phase:Math.random()*6.28,img:Math.ceil(Math.random()*(kind==='armored'?5:4))});
    }
    for(const center of [94,231,369,506]) for(let r=0;r<5;r++) for(let c=0;c<9;c++){
      if(r>=2&&c>=2&&c<=6)continue;
      barriers.push({x:center-45+c*10,y:605+r*10,w:9,h:9,hp:3});
    }
    updateHUD();
  }
  function startGame(){makeAudio();if(audio?.state==='suspended')audio.resume();score=0;wave=1;resetRound(true);state='playing';hidePanel();sound('wave');}
  function beginWave(){resetRound(false);state='playing';hidePanel();sound('wave');}
  function updateHUD(){
    $('#score').textContent=String(score).padStart(6,'0'); best=Math.max(best,score); $('#best').textContent=String(best).padStart(6,'0');
    $('#lives').innerHTML=Array.from({length:lives},()=>'<span class="life-dot">◆</span>').join('');
    $('#shieldStatus').textContent=power==='aegis'?`ATIVO · ${Math.ceil(powerTime)}s`:'INATIVO';
  }
  function saveBest(){best=Math.max(best,score);try{localStorage.setItem('sentinelaBest',String(best));}catch(_e){}updateHUD();}
  function endGame(victory){state=victory?'victory':'gameover';saveBest();
    if(victory){setPanel('SETOR ORBITAL PROTEGIDO','MISSÃO<br><em>CUMPRIDA</em>',[`A Frota Xylar foi contida. A Terra permanece segura.`,`Pontuação final: <strong>${score}</strong>`],'JOGAR NOVAMENTE','R PARA REINICIAR A MISSÃO');}
    else {setPanel('SINAL DA VALKYRIE-01 PERDIDO','FIM DE<br><em>MISSÃO</em>',[`A linha atmosférica foi alcançada pela Frota Xylar.`,`Pontuação final: <strong>${score}</strong>`],'TENTAR NOVAMENTE','R PARA REINICIAR A MISSÃO');}
  }
  function spawnParticles(x,y,color,count=10){for(let i=0;i<count;i++)particles.push({x,y,vx:rand(-100,100),vy:rand(-100,100),life:rand(.25,.55),max:.55,color});}
  function fire(){
    if(roundTime-shotTimer<(power==='rapid'?.23:.42)||shots.length>8)return;
    if(power==='twin'){shots.push({x:shipX-14,y:H-71,w:5,h:19,vy:-620},{x:shipX+10,y:H-71,w:5,h:19,vy:-620});}
    else shots.push({x:shipX-2.5,y:H-70,w:5,h:19,vy:-620});
    shotTimer=roundTime;sound('shot');
  }
  function addPower(x,y,kind){pickups.push({x:x-11,y:y-11,w:22,h:22,vy:125,kind});}
  function activate(kind){power=kind;powerTime=8;sound('power');if(kind==='emp')enemyShots=enemyShots.filter(b=>Math.abs(b.x-shipX)>215);}
  function hitBarrier(bullet){const i=barriers.findIndex(b=>hit(bullet,b));if(i<0)return false;barriers[i].hp--;if(barriers[i].hp<=0)barriers.splice(i,1);return true;}
  function update(dt){
    if(state!=='playing')return;
    elapsed+=dt;roundTime+=dt;radioTimer+=dt;invulnerable=Math.max(0,invulnerable-dt);
    if(power){powerTime-=dt;if(powerTime<=0)power=null;}
    const left=keys.has('ArrowLeft')||keys.has('KeyA')||touch.left, right=keys.has('ArrowRight')||keys.has('KeyD')||touch.right;
    shipX=clamp(shipX+(Number(right)-Number(left))*(power==='overdrive'?540:390)*dt,38,W-38);
    if(keys.has('Space')||keys.has('ArrowUp')||keys.has('KeyW')||touch.fire)fire();
    for(const s of shots)s.y+=s.vy*dt;shots=shots.filter(s=>s.y+s.h>0);
    for(const b of enemyShots)b.y+=b.vy*dt;enemyShots=enemyShots.filter(b=>b.y<H+20);
    for(const p of pickups)p.y+=p.vy*dt;pickups=pickups.filter(p=>p.y<H+10);
    if(ufo){ufo.x+=ufo.vx*dt;if(ufo.x>W+65)ufo=null;}
    alienSpeed=(40+Math.min(150,wave*8))*(1+(1-aliens.length/35)*2.2);
    const dx=direction*alienSpeed*dt;
    if(aliens.some(a=>a.x+dx<=8||a.x+a.w+dx>=W-8)){
      direction*=-1;for(const a of aliens){a.y+=17;a.baseY+=17;}
    } else for(const a of aliens)a.x+=dx;
    for(const a of aliens)if(a.kind==='flanker')a.y=a.baseY+Math.sin(roundTime*3+a.phase)*13;
    if(aliens.some(a=>a.y+a.h>=H-106)){endGame(false);return;}
    fireTimer-=dt;if(fireTimer<=0&&aliens.length){const shooter=aliens[Math.floor(Math.random()*aliens.length)];enemyShots.push({x:shooter.x+shooter.w/2-2.5,y:shooter.y+shooter.h,w:5,h:17,vy:220+wave*12});fireTimer=Math.max(.34,1.05-wave*.055)*rand(.7,1.25);}
    ufoTimer-=dt;if(ufoTimer<=0&&!ufo){ufo={x:-60,y:68,w:58,h:26,vx:150};ufoTimer=rand(16,23);sound('ufo');}
    marchTimer-=dt;if(marchTimer<=0&&aliens.length){sound('march');marchTimer=Math.max(.14,.52-alienSpeed/650);}

    // Player shots: one projectile is consumed by only its first target.
    for(let si=shots.length-1;si>=0;si--){const s=shots[si];let target=aliens.find(a=>hit(s,a));
      if(target){shots.splice(si,1);target.hp--;sound(target.hp===0?'alien':'hit');if(target.hp<=0){score+=target.kind==='armored'?35:target.kind==='flanker'?20:10;spawnParticles(target.x+target.w/2,target.y+target.h/2,'#ffbb73');const {x,y,kind}=target;aliens.splice(aliens.indexOf(target),1);if(Math.random()<(kind==='armored'?.2:.07)){const ks=Object.keys(powerNames);addPower(x+20,y+16,ks[Math.floor(Math.random()*ks.length)]);}}continue;}
      if(ufo&&hit(s,ufo)){shots.splice(si,1);score+=150;spawnParticles(ufo.x+29,ufo.y+13,'#ff80dc',16);if(Math.random()<.65)addPower(ufo.x+29,ufo.y+13,Object.keys(powerNames)[Math.floor(Math.random()*5)]);ufo=null;continue;}
      if(hitBarrier(s))shots.splice(si,1);
    }
    // Enemy shots and the player have precise rectangle hitboxes.
    for(let i=enemyShots.length-1;i>=0;i--){const b=enemyShots[i];if(hitBarrier(b)){enemyShots.splice(i,1);continue;}if(hit(b,{x:shipX-30,y:H-64,w:60,h:43})){enemyShots.splice(i,1);if(power!=='aegis'&&invulnerable<=0){lives--;invulnerable=1.1;sound('player');spawnParticles(shipX,H-42,'#ff7089');if(lives<=0){endGame(false);return;}}}}
    for(let i=pickups.length-1;i>=0;i--)if(hit(pickups[i],{x:shipX-30,y:H-64,w:60,h:43})){activate(pickups[i].kind);pickups.splice(i,1);}
    for(const p of particles){p.x+=p.vx*dt;p.y+=p.vy*dt;p.life-=dt;}particles=particles.filter(p=>p.life>0);
    if(!aliens.length){score+=100*wave;if(wave>=5){endGame(true);return;}wave++;saveBest();sound('wave');showWave();}
    updateHUD();
  }

  function draw(){
    ctx.clearRect(0,0,W,H);
    if(images.bg?.complete&&images.bg.naturalWidth){ctx.globalAlpha=.34;ctx.drawImage(images.bg,0,0,W,H);ctx.globalAlpha=1;}
    // Starfield drift gives depth even if the source background is missing.
    for(let i=0;i<52;i++){const x=(i*137.7+Math.sin(i*9.1)*16)%W;const y=(i*97.3+elapsed*(8+i%4)*3)%H;ctx.globalAlpha=.22+(i%4)*.1;ctx.fillStyle=i%7===0?'#78dfff':'#bdc9ed';ctx.fillRect(x,y,1.4,1.4);}ctx.globalAlpha=1;
    if(['playing','paused','story','gameover','victory'].includes(state)){
      // defense blocks darken as they take damage
      for(const b of barriers){ctx.fillStyle=['','#36b978','#27975f','#1b754d'][b.hp];ctx.fillRect(b.x,b.y,b.w,b.h);ctx.fillStyle='#b8ffd6';ctx.globalAlpha=.22;ctx.fillRect(b.x,b.y,b.w,1);ctx.globalAlpha=1;}
      for(const a of aliens){const key=`${a.kind==='armored'?'heavy':'scout'}${a.img}`,img=images[key];
        if(img?.complete&&img.naturalWidth){ctx.save();if(a.kind==='flanker')ctx.filter='hue-rotate(145deg) saturate(1.25)';ctx.drawImage(img,a.x,a.y,a.w,a.h);ctx.restore();}
        else {ctx.fillStyle=a.kind==='armored'?'#e8a34b':a.kind==='flanker'?'#58d8ff':'#69e887';ctx.beginPath();ctx.ellipse(a.x+a.w/2,a.y+17,a.w/2,14,0,0,Math.PI*2);ctx.fill();ctx.fillStyle='#07121d';ctx.fillRect(a.x+9,a.y+14,5,4);ctx.fillRect(a.x+28,a.y+14,5,4);}
        if(a.kind==='armored'){ctx.strokeStyle=a.hp===2?'#ffd47a':'#ff775c';ctx.lineWidth=2;ctx.strokeRect(a.x+1,a.y+1,a.w-2,a.h-2);}
      }
      for(const s of shots){ctx.shadowColor='#fff374';ctx.shadowBlur=12;ctx.fillStyle='#fff8a6';ctx.fillRect(s.x,s.y,s.w,s.h);ctx.shadowBlur=0;}
      for(const b of enemyShots){ctx.shadowColor='#ff587c';ctx.shadowBlur=9;ctx.fillStyle='#ff7587';ctx.fillRect(b.x,b.y,b.w,b.h);ctx.shadowBlur=0;}
      if(ufo){ctx.fillStyle='#ff5bb1';ctx.beginPath();ctx.ellipse(ufo.x+29,ufo.y+15,28,10,0,0,Math.PI*2);ctx.fill();ctx.fillStyle='#ffe4fa';ctx.beginPath();ctx.ellipse(ufo.x+29,ufo.y+7,10,8,0,Math.PI,Math.PI*2);ctx.fill();}
      for(const p of pickups){ctx.shadowColor=powerColors[p.kind];ctx.shadowBlur=14;ctx.fillStyle=powerColors[p.kind];ctx.beginPath();ctx.arc(p.x+p.w/2,p.y+p.h/2,10,0,Math.PI*2);ctx.fill();ctx.shadowBlur=0;ctx.fillStyle='#081020';ctx.font='bold 11px monospace';ctx.textAlign='center';ctx.fillText(p.kind[0].toUpperCase(),p.x+11,p.y+15);}
      for(const p of particles){ctx.globalAlpha=clamp(p.life/p.max,0,1);ctx.fillStyle=p.color;ctx.beginPath();ctx.arc(p.x,p.y,Math.max(1,p.life*6),0,Math.PI*2);ctx.fill();}ctx.globalAlpha=1;
      const ship=images.ship;
      if(power==='aegis'){ctx.strokeStyle='#77cfff';ctx.lineWidth=2;ctx.shadowColor='#58c9ff';ctx.shadowBlur=14;ctx.beginPath();ctx.ellipse(shipX,H-42,46,34,0,0,Math.PI*2);ctx.stroke();ctx.shadowBlur=0;}
      if(invulnerable<=0||Math.floor(elapsed*12)%2===0){if(ship?.complete&&ship.naturalWidth)ctx.drawImage(ship,shipX-35,H-64,70,46);else drawShip(shipX,H-42);}
      if(power){ctx.fillStyle=powerColors[power];ctx.font='bold 12px monospace';ctx.textAlign='center';ctx.fillText(`${powerNames[power]}  ${Math.ceil(powerTime)}s`,W/2,133);ctx.fillStyle='#263955';ctx.fillRect(210,145,180,4);ctx.fillStyle=powerColors[power];ctx.fillRect(210,145,180*clamp(powerTime/8,0,1),4);}
    }
    ctx.textAlign='left';
  }
  function drawShip(x,y){ctx.fillStyle='#72dcff';ctx.beginPath();ctx.moveTo(x,y-27);ctx.lineTo(x+30,y+20);ctx.lineTo(x,y+11);ctx.lineTo(x-30,y+20);ctx.closePath();ctx.fill();ctx.fillStyle='#e9fbff';ctx.fillRect(x-3,y-7,6,14);}
  function frame(timestamp){const dt=lastTime?Math.min((timestamp-lastTime)/1000,.05):0;lastTime=timestamp;update(dt);draw();requestAnimationFrame(frame);}

  function advance(){if(state==='intro'){startGame();}else if(state==='story'){beginWave();}else if(state==='gameover'||state==='victory'){startGame();}}
  $('#overlayAction').addEventListener('click',advance);
  $('#muteButton').addEventListener('click',()=>{makeAudio();toggleMute();});
  window.addEventListener('keydown',e=>{
    if(['ArrowLeft','ArrowRight','ArrowUp','Space'].includes(e.code))e.preventDefault();
    keys.add(e.code);
    if(e.repeat)return;
    if(e.code==='KeyM'){makeAudio();toggleMute();}
    if(e.code==='KeyP'||e.code==='Escape'){if(state==='playing'){state='paused';setPanel('PAUSA TÁTICA','JOGO<br><em>PAUSADO</em>',['A Valkyrie-01 aguarda seu comando.'],'RETOMAR MISSÃO','P OU ESC PARA CONTINUAR');}else if(state==='paused'){state='playing';hidePanel();}}
    if(e.code==='Enter'||e.code==='Space'){if(state==='intro'||state==='story'||state==='gameover'||state==='victory')advance();else if(state==='paused'){state='playing';hidePanel();}}
    if(e.code==='KeyR'&&(state==='gameover'||state==='victory'))startGame();
  });
  window.addEventListener('keyup',e=>keys.delete(e.code));
  window.addEventListener('blur',()=>{keys.clear();touch={left:false,right:false,fire:false};if(state==='playing'){state='paused';setPanel('PAUSA TÁTICA','JOGO<br><em>PAUSADO</em>',['Jogo pausado enquanto a janela está em segundo plano.'],'RETOMAR MISSÃO','P OU ESC PARA CONTINUAR');}});
  document.querySelectorAll('[data-control]').forEach(btn=>{
    const k=btn.dataset.control;
    const down=e=>{e.preventDefault();btn.classList.add('active');touch[k]=true;if(k==='fire'){makeAudio();if(audio?.state==='suspended')audio.resume();}};
    const up=e=>{e.preventDefault();btn.classList.remove('active');touch[k]=false;};
    btn.addEventListener('pointerdown',down);btn.addEventListener('pointerup',up);btn.addEventListener('pointercancel',up);btn.addEventListener('pointerleave',up);
  });
  $('#best').textContent=String(best).padStart(6,'0');$('#score').textContent='000000';$('#lives').innerHTML='<span class="life-dot">◆</span>'.repeat(3);showIntro();requestAnimationFrame(frame);
})();
