/* SkillVerse 3D Learning World
   Procedural 3D avatars and an interactive Python-learning environment.
*/
(function(){
'use strict';
let root,scene,camera,renderer,clock,controls,hero,monster,mode='world',anim=[],fireflies=[],soldiers=[],villageGroup,forestGroup,embers=[],smoke=[];
const keys={}; const state={battleMode:false,monsterHp:100,heroHp:100,journeyStarted:false};
const C={night:0xf1f7fb,forest:0xeaf4f8,green:0xd7edf8,gold:0xffd43b,steel:0x5c7990,skin:0xd89d7d,skin2:0x9b6b57,cloth:0x3776ab,leather:0x6e8291,red:0xe97956,eye:0x3776ab};
function M(c,r=.7,m=.05,e=0,i=0){return new THREE.MeshStandardMaterial({color:c,roughness:r,metalness:m,emissive:e,emissiveIntensity:i});}
function mesh(g,parent=scene){parent.add(g);g.castShadow=true;g.receiveShadow=true;return g;}
function box(w,h,d,m){return new THREE.Mesh(new THREE.BoxGeometry(w,h,d),m)}
function cyl(a,b,h,m,s=12){return new THREE.Mesh(new THREE.CylinderGeometry(a,b,h,s),m)}
function sph(r,m,s=20){return new THREE.Mesh(new THREE.SphereGeometry(r,s,s),m)}
function limb(group,x,y,z,len,r,m,rot=0){let q=cyl(r,r*1.05,len,m,12);q.position.set(x,y,z);q.rotation.z=rot;mesh(q,group);return q}
function human({enemy=false,scale=1}={}){
 const g=new THREE.Group(), skin=M(enemy?C.skin2:C.skin,.85,.02), hair=M(enemy?0x1a1715:0x5d6266,.7,.05), armor=M(enemy?0x20252a:0x171a1f,.55,.35), cloth=M(enemy?0x30191b:C.cloth,.9,.02), metal=M(enemy?0x555d65:C.steel,.35,.75), leather=M(C.leather,.9,.05), gold=M(C.gold,.35,.6);
 // boots + legs
 [-.22,.22].forEach(x=>{limb(g,x,.52,0,.75,.13,leather);limb(g,x,1.05,0,.55,.15,armor);});
 const pelvis=box(.62,.32,.4,leather);pelvis.position.y=1.45;mesh(pelvis,g);
 const torso=new THREE.Mesh(new THREE.CylinderGeometry(.42,.48,1.12,12),armor);torso.position.y=1.95;mesh(torso,g);
 const tunic=box(.75,.65,.43,cloth);tunic.position.set(0,1.72,.01);mesh(tunic,g);
 // neck/head
 limb(g,0,2.48,0,.22,.13,skin); const head=sph(.32,skin,20);head.position.y=2.72;mesh(head,g);
 const haircap=sph(.35,hair,20);haircap.scale.set(1.05,.65,1.05);haircap.position.set(0,2.86,-.02);mesh(haircap,g);
 // face details
 const eyeM=M(0x111111,.5,.1), white=M(0xe6ded4,.5,0);
 [-.11,.11].forEach(x=>{let e=sph(.035,white,8);e.position.set(x,2.75,.29);mesh(e,g);let p=sph(.014,eyeM,8);p.position.set(x,2.75,.323);mesh(p,g);});
 const nose=cyl(.025,.045,.12,skin,8);nose.rotation.x=Math.PI/2;nose.position.set(0,2.68,.31);mesh(nose,g);
 // arms / shoulders
 [-.53,.53].forEach(x=>{let sh=sph(.16,armor,12);sh.position.set(x,2.22,0);mesh(sh,g);limb(g,x,1.85,0,.72,.13,armor,x>0?-.12:.12);limb(g,x,1.48,0,.35,.12,leather,x>0?-.12:.12);});
 // belt
 const belt=box(.78,.1,.46,gold);belt.position.y=1.47;mesh(belt,g);
 // sword
 const sw=new THREE.Group();let blade=box(.075,1.25,.055,metal);blade.position.y=.7;mesh(blade,sw);let guard=box(.45,.06,.1,gold);guard.position.y=.08;mesh(guard,sw);let grip=cyl(.05,.05,.4,leather);grip.position.y=-.15;mesh(grip,sw);sw.rotation.z=-.55;sw.position.set(.58,1.05,.05);mesh(sw,g);
 g.scale.setScalar(scale);g.userData.parts={head,torso,sword:sw}; return g;
}
function createHero(){let g=human({scale:1.08});g.position.set(0,0,6);g.rotation.y=Math.PI;return g;}
function createMonster(){
 const g=new THREE.Group(); const hide=M(0x17151a,.78,.18,0x18050a,.35), hide2=M(0x29232b,.7,.15), horn=M(0xb29b79,.6,.2), eye=M(C.eye,.2,.1,C.eye,3), claw=M(0x57515a,.5,.35);
 const body=sph(.9,hide,24);body.scale.set(.9,1.35,.72);body.position.y=1.2;mesh(body,g);
 const chest=sph(.72,hide2,20);chest.scale.set(1,.75,.75);chest.position.set(0,1.6,.28);mesh(chest,g);
 const head=sph(.58,hide,22);head.position.y=2.65;mesh(head,g);
 [-.25,.25].forEach(x=>{let h=cyl(.07,.2,.72,horn,9);h.position.set(x,3.1,.02);h.rotation.z=x>0?-.35:.35;mesh(h,g);let e=sph(.065,eye,10);e.position.set(x,2.68,.51);mesh(e,g);});
 [-.95,.95].forEach(x=>{limb(g,x,1.35,0,1.5,.22,hide2,x>0?-.55:.55);let hand=sph(.25,claw,12);hand.position.set(x*1.08,.65,.02);mesh(hand,g);for(let i=0;i<3;i++){let c=box(.05,.25,.05,horn);c.position.set(x*1.08+(i-1)*.08,.48,.18);c.rotation.x=-.6;mesh(c,g);}});
 [-.34,.34].forEach(x=>limb(g,x,.45,0,1.0,.25,hide2));
 const ring=new THREE.Mesh(new THREE.RingGeometry(1.15,1.35,48),new THREE.MeshBasicMaterial({color:C.red,transparent:true,opacity:.45,side:THREE.DoubleSide}));ring.rotation.x=-Math.PI/2;ring.position.y=.03;mesh(ring,g);g.userData.aura=ring;g.position.set(0,0,-9);g.scale.setScalar(1.35);return g;
}
function tree(x,z,s=1){let g=new THREE.Group();let trunk=cyl(.25,.38,4,M(0x2b2018,.98,.02),9);trunk.position.y=2;mesh(trunk,g);for(let i=0;i<5;i++){let c=sph(1.45,M(i%2?0x10271b:0x163020,.98,.02),12);c.position.set((i%2-.5)*1.2,3.7+(i%3)*.5,(i-2)*.25);c.scale.set(1.2,.9,1.15);mesh(c,g);}g.position.set(x,0,z);g.scale.setScalar(s);mesh(g,forestGroup || scene);}
function ruin(x,z,h=5){let st=M(0x363b3d,.9,.3);let p=box(1.3,h,1.3,st);p.position.set(x,h/2,z);mesh(p,forestGroup || scene);}
function torch(x,z){let p=new THREE.PointLight(C.gold,3,18);p.position.set(x,2.5,z);(forestGroup || scene).add(p);let f=sph(.14,M(C.gold,.3,.1,C.gold,3));f.position.set(x,2.5,z);mesh(f,forestGroup || scene);}
function soldier(x,z,scale=.8){let s=human({enemy:true,scale});s.position.set(x,0,z);s.rotation.y=Math.PI;mesh(s,forestGroup || scene);soldiers.push(s);}

function makeFire(x,z,scale=1){
 const g=new THREE.Group();
 const core=sph(.16,M(C.gold,.25,.05,C.gold,5),10);
 core.position.y=.34;mesh(core,g);
 const flame=sph(.28,M(0xff6a22,.3,.05,0xff3b10,4),12);
 flame.scale.set(.65,1.35,.65);flame.position.y=.48;mesh(flame,g);
 const light=new THREE.PointLight(C.gold,2.8,9);light.position.y=1.1;g.add(light);
 g.position.set(x,0,z);g.scale.setScalar(scale);mesh(g,villageGroup || scene);return g;
}
function makeSmoke(x,z){
 const g=new THREE.Group();
 for(let i=0;i<5;i++){
  const puff=sph(.32+i*.09,new THREE.MeshStandardMaterial({color:0x3b3d3d,transparent:true,opacity:.18,roughness:1}),10);
  puff.position.set((Math.random()-.5)*.55,1.1+i*.48,(Math.random()-.5)*.35);
  mesh(puff,g); smoke.push({m:puff,phase:Math.random()*6.28,baseY:puff.position.y});
 }
 g.position.set(x,0,z);mesh(g,villageGroup || scene);return g;
}
function buildVillage(){
 villageGroup=new THREE.Group(); scene.add(villageGroup);
 const ground=new THREE.Mesh(new THREE.PlaneGeometry(90,90),M(0x0b0d0d,1,.02));
 ground.rotation.x=-Math.PI/2;ground.receiveShadow=true;villageGroup.add(ground);
 const ash=new THREE.Mesh(new THREE.PlaneGeometry(44,28),M(0x161616,1,.01));
 ash.rotation.x=-Math.PI/2;ash.position.set(0,.015,1);villageGroup.add(ash);
 // burned houses: walls + collapsed beams
 const wallMat=M(0x292727,.98,.02), roofMat=M(0x161313,.98,.02), beamMat=M(0x211611,.95,.02);
 [-9,0,9].forEach((x,i)=>{
   const hut=new THREE.Group();
   const w=4.2,h=2.5;
   [[0,-1.8],[0,1.8],[-1.9,0],[1.9,0]].forEach(([px,pz],j)=>{
     const wall=box(.35,h,3.5,wallMat); wall.position.set(px,1.25,pz); mesh(wall,hut);
   });
   const roof=box(4.7,.3,4.2,roofMat);roof.position.y=2.55;roof.rotation.z=(i%2?-.06:.06);mesh(roof,hut);
   const beam=box(4.9,.22,.25,beamMat);beam.position.set(0,1.7,0);beam.rotation.z=(i%2?-.35:.35);mesh(beam,hut);
   hut.position.set(x,0,-2+(i%2)*2);villageGroup.add(hut);
   makeFire(x+(i-1)*.5,-2.2+(i%2),.8+i*.08);
   makeSmoke(x+(i-1)*.5,-2.2+(i%2));
 });
 // broken carts and fence silhouettes
 for(let i=-3;i<=3;i++){
   const post=box(.12,1.2,.12,beamMat);post.position.set(i*1.4,.6,6);mesh(post,villageGroup);
   const rail=box(10,.12,.12,beamMat);rail.position.set(0,.8,6);mesh(rail,villageGroup);
 }
 for(let i=0;i<90;i++){
   const e=sph(.018,M(C.gold,.3,.05,C.gold,4),6);
   e.position.set((Math.random()-.5)*32,.3+Math.random()*7,(Math.random()-.5)*22);
   mesh(e,villageGroup);embers.push({m:e,phase:Math.random()*9,speed:.25+Math.random()*.8});
 }
 // distant burning ridge / silhouette
 const ridge=new THREE.Mesh(new THREE.PlaneGeometry(70,18),new THREE.MeshBasicMaterial({color:0x050606}));
 ridge.position.set(0,7,-17);ridge.rotation.x=0;villageGroup.add(ridge);
 const moon=new THREE.Mesh(new THREE.SphereGeometry(2.1,24,24),new THREE.MeshBasicMaterial({color:0xd8d4c5}));
 moon.position.set(-18,15,-24);villageGroup.add(moon);
 const moonLight=new THREE.PointLight(0x9eb5d8,1.2,50);moonLight.position.copy(moon.position);villageGroup.add(moonLight);
}
function showVillage(){
 if(villageGroup)villageGroup.visible=true;
 if(forestGroup)forestGroup.visible=false;
 if(monster)monster.visible=false;
}
function showForest(){
 if(villageGroup)villageGroup.visible=false;
 if(forestGroup)forestGroup.visible=true;
}

function buildForest(){
 forestGroup=new THREE.Group(); scene.add(forestGroup);
 const ground=new THREE.Mesh(new THREE.PlaneGeometry(90,90),M(C.forest,1,.02));ground.rotation.x=-Math.PI/2;ground.receiveShadow=true;forestGroup.add(ground);
 const path=box(6,.08,40,M(0xd7e7ef,.92,.08));path.position.set(0,.03,-3);mesh(path,forestGroup);
 const gridMat=new THREE.LineBasicMaterial({color:0x9ccbe7,transparent:true,opacity:.35});
 for(let i=-9;i<=9;i++){let g=new THREE.BufferGeometry().setFromPoints([new THREE.Vector3(-22,.08,i*2),new THREE.Vector3(22,.08,i*2)]);forestGroup.add(new THREE.Line(g,gridMat));let g2=new THREE.BufferGeometry().setFromPoints([new THREE.Vector3(i*2,.08,-18),new THREE.Vector3(i*2,.08,18)]);forestGroup.add(new THREE.Line(g2,gridMat));}
 for(let i=0;i<18;i++){let p=new THREE.Mesh(new THREE.BoxGeometry(.9,.9,.9),new THREE.MeshStandardMaterial({color:i%2?0x3776ab:0xffd43b,roughness:.3,metalness:.35,transparent:true,opacity:.8}));p.position.set((Math.random()-.5)*26,.5+Math.random()*2,-15+Math.random()*30);p.rotation.y=Math.random()*Math.PI;forestGroup.add(p);movingPlatforms.push({mesh:p,baseY:p.position.y,phase:Math.random()*6.28,speed:.4+.5*Math.random()});}
 soldier(-3,-2,.75);soldier(3,-5,.8);soldier(-4,-9,.85);soldier(4,-12,.85);
 for(let i=0;i<42;i++){let f=sph(.035,M(C.gold,.2,.1,C.gold,3));f.position.set((Math.random()-.5)*35,1+Math.random()*8,(Math.random()-.5)*32);mesh(f,forestGroup);fireflies.push({m:f,t:Math.random()*9});}
}
function setup(){scene=new THREE.Scene();scene.background=new THREE.Color(C.night);scene.fog=new THREE.FogExp2(0xeaf4f8,.013);clock=new THREE.Clock();
 camera=new THREE.PerspectiveCamera(48,root.clientWidth/root.clientHeight,.1,180);camera.position.set(0,5.5,17);
 renderer=new THREE.WebGLRenderer({antialias:true,powerPreference:'high-performance'});renderer.setSize(root.clientWidth,root.clientHeight);renderer.setPixelRatio(Math.min(devicePixelRatio,2));renderer.shadowMap.enabled=true;renderer.shadowMap.type=THREE.PCFSoftShadowMap;renderer.toneMapping=THREE.ACESFilmicToneMapping;renderer.toneMappingExposure=1.05;root.appendChild(renderer.domElement);
 if(THREE.OrbitControls){controls=new THREE.OrbitControls(camera,renderer.domElement);controls.enableDamping=true;controls.enablePan=false;controls.minDistance=8;controls.maxDistance=24;controls.maxPolarAngle=Math.PI*.48;controls.target.set(0,1.5,0);}
 scene.add(new THREE.HemisphereLight(0xffffff,0xc3d8e6,1.3));let moon=new THREE.DirectionalLight(0xffffff,1.65);moon.position.set(-10,18,10);moon.castShadow=true;moon.shadow.mapSize.set(2048,2048);scene.add(moon);buildVillage();buildForest();showForest();hero=createHero();mesh(hero);hero.visible=true;monster=createMonster();mesh(monster);monster.visible=false;
 window.addEventListener('resize',resize);window.addEventListener('keydown',down);window.addEventListener('keyup',up);animate();}
function init(id){
 root=document.getElementById(id);
 if(!root||!window.THREE)return false;
 root.innerHTML='';
 try{setup();return true;}
 catch(err){
   console.error('[SkillVerse] 3D world failed to initialize:',err);
   root.classList.add('world-fallback');
   return false;
 }
}
function cinematicHide(){if(hero)hero.visible=false;if(monster)monster.visible=false;}
function revealHero(){if(!hero)return;showForest();hero.visible=true;hero.position.set(0,0,5);hero.rotation.y=Math.PI;camera.position.set(0,3.8,10);if(controls)controls.target.set(0,1.7,4);}
function oathPose(){if(!hero)return;hero.rotation.y=Math.PI;camera.position.set(5,3.6,9);if(controls)controls.target.set(0,1.5,4);}
function resize(){if(!renderer)return;camera.aspect=root.clientWidth/root.clientHeight;camera.updateProjectionMatrix();renderer.setSize(root.clientWidth,root.clientHeight);}
function down(e){keys[e.key.toLowerCase()]=true;if(['w','a','s','d',' '].includes(e.key.toLowerCase()))e.preventDefault();}
function up(e){keys[e.key.toLowerCase()]=false;}
function journey(){state.journeyStarted=true;mode='journey';showForest();if(window.SoundEngine)SoundEngine.playJourney();document.body.classList.add('journey-live');}
function enterBattle(){mode='battle';state.battleMode=true;monster.visible=true;monster.position.z=-9;if(window.SoundEngine)SoundEngine.playBattle();if(window.SkillVerseUI)SkillVerseUI.showBattle();}
function castSpell(){if(!state.battleMode)return;state.monsterHp=Math.max(0,state.monsterHp-25);monster.userData.hit=.35;if(window.SoundEngine)SoundEngine.playAttack();if(window.SkillVerseUI)SkillVerseUI.updateMonster(state.monsterHp);if(state.monsterHp===0){setTimeout(()=>{state.battleMode=false;mode='victory';monster.visible=false;if(window.SoundEngine)SoundEngine.playVictory();if(window.SkillVerseUI)SkillVerseUI.victory();},500);}}
function animate(){requestAnimationFrame(animate);let dt=Math.min(clock.getDelta(),.05),t=clock.elapsedTime;if(controls)controls.update();
 if(hero){let sp=dt*4;if(keys.w)hero.position.z-=sp;if(keys.s)hero.position.z+=sp;if(keys.a)hero.position.x-=sp;if(keys.d)hero.position.x+=sp;hero.position.x=Math.max(-8,Math.min(8,hero.position.x));hero.position.z=Math.max(-14,Math.min(9,hero.position.z));hero.position.y=Math.sin(t*4)*.015;if(hero.userData.parts)hero.userData.parts.sword.rotation.z=-.55+Math.sin(t*3)*.025;}
 if(monster&&monster.visible){monster.userData.aura.rotation.z=t*.8;if(monster.userData.hit){monster.position.x=Math.sin(t*55)*monster.userData.hit*.25;monster.userData.hit-=dt;if(monster.userData.hit<=0)monster.position.x=0;}}
 fireflies.forEach(f=>{f.m.position.y+=Math.sin(t*1.5+f.t)*dt*.12;});embers.forEach(e=>{e.m.position.y+=dt*e.speed;e.m.position.x+=Math.sin(t*.7+e.phase)*dt*.08;if(e.m.position.y>8){e.m.position.y=.2;} });smoke.forEach(s=>{s.m.position.y=s.baseY+Math.sin(t*.35+s.phase)*.18;s.m.position.x+=dt*.03;});soldiers.forEach((s,i)=>{s.position.x+=Math.sin(t*.45+i)*dt*.12;});movingPlatforms.forEach(p=>{p.mesh.position.y=p.baseY+Math.sin(t*p.speed+p.phase)*.35;p.mesh.rotation.y+=dt*.25;});renderer.render(scene,camera);}
window.World3D={init,journey,enterBattle,castSpell,cinematicHide,revealHero,oathPose,state};
})();
