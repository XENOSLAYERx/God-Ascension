import {world,system} from '@minecraft/server';
system.beforeEvents.startup.subscribe(e=>{e.dimensionRegistry.registerCustomDimension('gs:divine_realm');});
world.afterEvents.worldLoad.subscribe(()=>console.warn('[GS] boot',world.getDimension('gs:divine_realm').heightRange.min));
