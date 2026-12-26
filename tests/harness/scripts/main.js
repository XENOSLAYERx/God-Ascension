import {world,system} from '@minecraft/server';
import * as gt from '@minecraft/server-gametest';
console.warn('[GS-TEST] exports '+Object.keys(gt).join(','));
world.afterEvents.worldLoad.subscribe(()=>system.runTimeout(()=>{
 try{const p=gt.spawnSimulatedPlayer({dimension:world.getDimension('overworld'),x:0,y:100,z:0},'Tester');console.warn('[GS-TEST] sp',p.name,p.isValid);
 system.runTimeout(()=>{ try{p.camera.setCamera('minecraft:free',{location:{x:0,y:120,z:0},rotation:{x:10,y:0}});p.playAnimation('animation.x');console.warn('[GS-TEST] cam ok',JSON.stringify(p.location))}catch(e){console.warn('[GS-TEST] '+e)} console.warn('[GS-TEST] DONE')},40);
 }catch(e){console.warn('[GS-TEST] ERR '+e);console.warn('[GS-TEST] DONE')}},40));
