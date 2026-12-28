// GOD SYSTEM: DIVINE ASCENSION. Entry point: registration, event wiring, tickers, and recovery after death, travel or logout.
import { world, system, CommandPermissionLevel, CustomCommandStatus, EntityComponentTypes } from '@minecraft/server';
import { VERSION } from './data/gen.js';
import { V, add, up, right, dirOf, actor, fx, drop, now, go, wait, later, safe, log, alive, reapFx, burst, wave, aura, REALM, BEYOND, part, flash, setQ } from './core/util.js';
import { data, run, touch, flush, flushAll, forget, reset } from './core/store.js';
import { pumpToasts, say, remark, toast, g, tell } from './core/text.js';
import { play, restore, skip, abort, cineButton, inScene } from './systems/cinematic.js';
import './data/scenes.js';
import './systems/dev.js';
import { onHurtBefore, onKill, onDeathNear, swing, dodge, sneakInput, passives, dismiss, sweepMarks, setRain, caster, armed, mainhand, energy, heal, isP, ts, onDodge, burning, held, isBoss, carry, eff } from './systems/combat.js';
import { cast, cycle, selected, hud, AB } from './abilities/index.js';
import { sweepBridges } from './abilities/mystic.js';
import { healWorld, healTick, setReact } from './core/vfx.js';
import { presenceTick, pressure, leap } from './systems/presence.js';
import { worshipTick, touchPilgrim } from './systems/worship.js';
import { transform, revert, strip, formTick, jumpInput, flyTick, land, formed } from './systems/transform.js';
import { bossHurtBefore, bossDied, orphan, fightOf, sendBack, inArena, arenaSafety } from './systems/bosses.js';
import { addXp, vitals, nametag, kit, need, give, count, take, ascend, grant, essence } from './systems/progress.js';
import { onTouch, beacon, unmark } from './systems/sites.js';
import { onHeart } from './systems/lights.js';
import { stopActivity } from './systems/activity.js';
import { talkTo, citizenDied } from './systems/town.js';
import { touchRival } from './systems/rivals.js';
import { skill, suitTick, armTick } from './systems/arms.js';
import './systems/soul.js';
import './data/foes.js';
import { dungeonTick, inDungeon } from './systems/dungeon.js';
import { beastTick, beastItems } from './systems/beasts.js';
import { worldTick, worldOf } from './systems/worlds.js';
import { titanItems } from './systems/titans.js';
import { storyTick, sideTick, echoTick, emit, onKillEvent, hidden, advance } from './systems/quests.js';
import { talk, isPresent, visit } from './systems/gods.js';
import { eventTick } from './systems/events.js';
import { charge, council, hornKit } from './systems/army.js';
import { strayFollower, enter, leave, inRealm, realmTick, realmSafety, lifeTick, chat, followerOf, followerDied, marchTick, regroup, incTick, dismissAll, depopulate, miracle, blv } from './systems/realm.js';
import { menu } from './systems/ui.js';
import { testMenu, again, allowed, hooks } from './systems/tester.js';
import { TABLETS } from './data/quests.js';

system.beforeEvents.startup.subscribe(ev => {
  ev.dimensionRegistry.registerCustomDimension(REALM); ev.dimensionRegistry.registerCustomDimension(BEYOND); ev.blockComponentRegistry.registerCustomComponent('gs:touch', { onPlayerInteract: onTouch }); ev.blockComponentRegistry.registerCustomComponent('gs:heart', { onTick: onHeart });
  const C = (name, description, f) => ev.customCommandRegistry.registerCommand({ name: 'gs:' + name, description, permissionLevel: CommandPermissionLevel.Any, cheatsRequired: false }, o => { const p = o.sourceEntity; if (!isP(p)) return { status: CustomCommandStatus.Failure, message: 'Only a player can do that.' }; system.run(() => go(() => f(p))); return { status: CustomCommandStatus.Success }; });
  C('skip', 'Skip the current cinematic', p => { if (!skip(p)) p.sendMessage('§7Nothing is playing.'); }); C('menu', 'Open the Divine System', p => menu(p)); C('text', 'Switch between painted and plain text', p => { const S = data(p).set; S.text = S.text === 'plain' ? 'drawn' : 'plain'; touch(p); p.sendMessage(`§7Text and menus are now §f${S.text === 'plain' ? 'plain' : 'painted'}§7. Type §f/gs:text§7 to switch back.`); }); C('look', 'Show one model of each kind, to see whether your device draws them', p => look(p)); C('test', 'Test Kit: try and spawn everything', p => { if (allowed(p) && !count(p, 'test_kit')) give(p, 'test_kit', 1, { keep: true }); return testMenu(p); }); C('fix', 'Restore camera, controls and items if something looks stuck', p => fix(p, true));
});
/** Field of view and sky colours that an effect may have been in the middle of changing. */
const view = p => { safe(() => p.camera.setFov()); safe(() => p.fogSettings.remove('gs:heavens')); };
/** Effects are shared by everybody who is near, so the lightest setting on the server is the one that counts. */
export function quality() { let q = 2, x = true; for (const p of world.getAllPlayers()) { const s = data(p).set; q = Math.min(q, s.fx ?? 2); x &&= s.react !== false; } setQ(q); setReact(x); }
/** Which version is running: the scripts, and the pictures and models. The second number comes from the resource pack itself, so an old one gives itself away. */
const version = p => p.sendMessage({ rawtext: [{ text: `§b§lGod System§r §7Scripts §f${VERSION}§7, pictures §f` }, { translate: 'gs.pictures' }, { text: '§7. Both numbers should be the same.' }] });
/** One of every way a model is drawn, side by side for fifteen seconds. A server cannot see whether a device draws them; a screenshot can. */
function look(p) {
  version(p);
  const y = p.getRotation().y, f = dirOf(y), r = right(f), at = add(p.location, f, 6), put = (n, e) => { if (e) { e.nameTag = n; later(300, () => drop(e)); } return e; }, P = s => add(at, r, s);
  put('1 God', actor(p.dimension, 'god_aurelion', P(-4), { yaw: y + 180, life: 320 })); put('2 Spirit', actor(p.dimension, 'god_nyxara', P(-1.5), { yaw: y + 180, ghost: 'void', life: 320 }));
  put('3 Effect', fx(p.dimension, 'crystal', P(1.5), { size: 1, life: 320 })); put('4 Follower', p.dimension.spawnEntity('gs:follower', P(4))); p.sendMessage('§fYou should see four things in front of you: §e1 God, 2 Spirit, 3 Effect, 4 Follower§f. They leave after 15 seconds.');
}
/** Puts a player back into a clean state. Safe to call at any time. */
function fix(p, told) { abort(p.id); stopActivity(p); restore(p); land(p); const r = run(p); r.menu = false; r.busyStep = false; r.guest = null; r.realmBusy = false; r.building = false; r.toastBusy = false; r.entered = null; if (r.form) revert(p, true); strip(p); safe(() => p.stopMusic()); safe(() => p.fogSettings.remove('gs:fight')); view(p); kit(p); vitals(p); if (told) tell(p, '§aEverything has been put back where it belongs.'); }
hooks.fix = fix;
const ready = new Set();
async function join(p) {
  const d = data(p); restore(p); strip(p); view(p); quality(); safe(() => p.fogSettings.remove('gs:fight')); safe(() => p.stopMusic()); run(p).safeT = now() + 60; vitals(p); nametag(p); unmark(p); await wait(30); if (!p.isValid) return;
  if (d.ver !== VERSION) { d.ver = VERSION; touch(p); version(p); }
  if (inArena(p) || inDungeon(p) || worldOf(p)) { sendBack(p); await wait(30); } ready.add(p.id); if (!p.isValid) return;
  if (!d.intro) { d.scenes.opening ??= 0; for (let i = 0; i < 80 && !(alive(p) && p.isOnGround); i++) await wait(10); if (!p.isValid) return; if (d.set.cine !== 'off') { const f = await intro(p); if (f) await play(p, 'opening'); } if (!p.isValid) return; d.intro = 1; touch(p); kit(p); toast(p, 'chapter', 'The Unknown System', '§7Chapter 1'); }
  kit(p);
}
/** The opening is optional: the first form asks, and closing it simply plays the scene. */
async function intro(p) { const { ActionFormData } = await import('./core/form.js'), { show } = await import('./systems/cinematic.js'); await wait(30); const r = await show(p, new ActionFormData().title('§b§lDIVINE ASCENSION').body('§fSomething is about to fall out of the sky.\n\n§7The opening lasts about ninety seconds.\nTap §fJump§7 to go faster. Tap §fSneak§7 twice to skip.').button('§lWatch the opening').button('Skip to the game')); return r.selection !== 1; }
world.afterEvents.playerSpawn.subscribe(({ player: p, initialSpawn }) => { if (initialSpawn) go(() => join(p)); else { const d = data(p); d.stats.deaths++; touch(p); fix(p); run(p).safeT = now() + 60; run(p).blocking = false; if (d.awake) { energy(p, 60); later(40, () => remark(p, 'death', 200)); } nametag(p); } });
world.beforeEvents.playerLeave.subscribe(({ player: p }) => { flush(p); dismiss(p); dismissAll(p); const id = p.id; abort(id); stopActivity(p); system.run(() => { depopulate(id); ready.delete(id); }); });
world.afterEvents.playerLeave.subscribe(({ playerId }) => { system.runTimeout(() => { if (!world.getAllPlayers().some(q => q.id === playerId)) forget(playerId); }, 20); });
world.afterEvents.playerDimensionChange.subscribe(({ player: p }) => { land(p); view(p); unmark(p); regroup(p); if (!inScene(p)) safe(() => p.camera.clear()); });
// Input ---------------------------------------------------------------------------------------------------
world.afterEvents.playerButtonInput.subscribe(({ player: p, button, newButtonState: s }) => { run(p).buttons = true; const down = s === 'Pressed'; if (inScene(p)) { if (down) cineButton(p, button); return; } if (button === 'Sneak') sneakInput(p, down); else if (button === 'Jump') jumpInput(p, down); });
world.afterEvents.playerSwingStart.subscribe(({ player: p, swingSource }) => { if (!/Attack|Mine|None/.test(String(swingSource ?? 'Attack'))) return; const r = run(p), t = r.swingT; swing(p); if (r.swingT !== t) { if (r.combo % 4 === 3) emit(p, 'combo'); } });
formed.push(p => emit(p, 'transform'));
const USE = { ...beastItems, ...titanItems,
  'gs:system_interface': p => p.isSneaking ? transform(p) : menu(p), 'gs:realm_key': p => inRealm(p) ? leave(p) : enter(p), 'gs:war_horn': p => p.isSneaking ? charge(p) : council(p),
  'gs:test_kit': p => p.isSneaking ? again(p) : testMenu(p),
  'gs:dormant_artifact': async p => { const d = data(p); if (d.story.ch === 1 && d.story.step === 0) { part(p.dimension, 'runes', up(p.location, .2), { color: [.4, .85, 1] }); say(p, '...h... ...st...', true); run(p).toastBusy = false; emit(p, 'artifact'); } else tell(p, '§7It is only a shell now. The rest of it is in you.'); },
  'gs:divine_nectar': p => { if (!take(p, 'divine_nectar', 1)) return; energy(p, 60); heal(p, 8); part(p.dimension, 'heal', up(p.location, 1)); safe(() => p.playSound('random.drink')); }, 'gs:essence_shard': p => { const n = p.isSneaking ? count(p, 'essence_shard') : 1; if (take(p, 'essence_shard', n)) { essence(p, n); safe(() => p.playSound('random.orb', { pitch: 1.4 })); run(p).msg = { t: now() + 30, m: `${g('star')} §b+${n} Essence §8(${Math.floor(data(p).essence)})` }; } },
  'gs:lantern_mourne': p => tell(p, '§2It is warm on the side that faces you. §7Carry it: once every ten minutes, it refuses your death.'),
  'gs:orivane_letter': async p => { const { show } = await import('./systems/cinematic.js'), { ActionFormData } = await import('./core/form.js'); await show(p, new ActionFormData().title('A letter, unsealed').body('§7§oTo whoever is fourteenth,\n\nI am sorry about the noise.\n\nIf you have reached the end, then you will have met it by now, and you will know what I should have done. I should have asked. It was already here, and I walked in and turned on the lights.\n\nThe small one in your head is the best of me. I never told it. Would you?\n\nThe kettle is by the door.\n\n— O.').button('Fold it carefully')); if (data(p).story.ch > 8 && !data(p).seen.told) { data(p).seen.told = 1; touch(p); say(p, '...Oh. ...I need a moment. I did not know that I could need one.', true); } },
  'gs:silent_bell': p => { const r = run(p); if ((r.cd.bell ?? 0) > now()) return tell(p, '§7It is still ringing. You cannot hear it.'); r.cd.bell = now() + 1200; wave(p.dimension, 'void', p.location, 30); safe(() => p.playSound('gs.cine_bell', { pitch: .5 })); for (const e of p.dimension.getEntities({ location: p.location, maxDistance: 16, families: ['hollow'] })) { ts(e, 1).held = now() + 160; eff(e, 'slowness', 160, 6); eff(e, 'weakness', 160, 4); part(p.dimension, 'silence', up(e.location, 1)); } },
};
world.afterEvents.itemUse.subscribe(({ source: p, itemStack: i }) => {
  if (!isP(p) || inScene(p) || !i) return; const id = i.typeId, r = run(p); if ((r.last.use ?? -9) + 4 > now()) return; r.last.use = now(); if (USE[id]) return go(() => USE[id](p)); if (id.startsWith('gs:sigil_')) return void cast(p, id.slice(9));
  if (!caster(id) && skill(p)) return;
  if (caster(id)) { if (r.talkT > now()) return; const d = data(p); if (!d.awake) return; if (!d.auth) { r.msg = { t: now() + 30, m: '§7It is waiting for an Authority' }; return; } if (p.isSneaking) { const b = cycle(p); if (b) r.msg = { t: now() + 2, m: '' }; return; } const b = selected(p); if (b) cast(p, b.id); }
});
world.beforeEvents.playerInteractWithEntity.subscribe(ev => { const { player: p, target: e } = ev, id = e.typeId; if (id !== 'gs:follower' && id !== 'gs:citizen' && !(id === 'gs:boss_rival' && e.hasTag('gs_wait')) && !id.startsWith('gs:god_') && !(id.startsWith('minecraft:villager') && ev.itemStack?.typeId === 'gs:divine_focus')) return; ev.cancel = true; const r = run(p); r.talkT = now() + 10; if (inScene(p) || r.menu || (r.last.chat ?? -99) + 20 > now()) return; r.last.chat = now(); system.run(() => go(async () => { if (!e.isValid) return; if (id === 'gs:follower') { if (e.hasTag('gs_pilgrim')) touchPilgrim(p, e); else if (!e.hasTag('gs_temp')) await chat(p, e); } else if (id === 'gs:citizen') { if (!e.hasTag('gs_temp')) await talkTo(p, e); } else if (id === 'gs:boss_rival') { if (!fightOf(p)) await touchRival(p, e); } else if (id.startsWith('minecraft:')) await miracle(p, e); })); });
world.afterEvents.playerPlaceBlock.subscribe(({ player: p, block: b }) => { const id = b.typeId; if (/sapling|flower|tulip|poppy|dandelion|orchid|allium|bluet|daisy|lily|torchflower|azalea|propagule|sunflower|rose|peony|lilac|cornflower/.test(id)) emit(p, 'plant'); if (/torch|lantern|lamp|glowstone|sea_lantern|campfire|candle|froglight|shroomlight/.test(id)) { const t = world.getTimeOfDay(); if (t > 12600 || t < 200 || safe(() => b.dimension.getSkyLightLevel(b.location) < 8)) emit(p, 'light'); } });
// Combat --------------------------------------------------------------------------------------------------------
// Inside this event the engine already shows health with the damage taken off, so the true value is worked out once, here.
world.beforeEvents.entityHurt.subscribe(ev => { try { const c = ev.hurtEntity.getComponent('minecraft:health'), h = c ? Math.min(c.effectiveMax, c.currentValue + ev.damage) : 0; onHurtBefore(ev, h); if (!ev.cancel && ev.hurtEntity.typeId.startsWith('gs:boss_')) bossHurtBefore(ev, h); } catch (e) { log('hurt', e); } });
world.afterEvents.entityDie.subscribe(({ deadEntity: e, damageSource: s }) => {
  const id = safe(() => e.typeId) ?? '', by = s.damagingEntity; if (id === 'minecraft:player') { run(e).lostT = now(); stopActivity(e); return; } safe(() => bossDied(e)); if (id === 'gs:follower') followerDied(e); if (id === 'gs:citizen') citizenDied(e); const pos = safe(() => ({ ...e.location })), dim = safe(() => e.dimension); if (pos && dim) { onDeathNear(e, pos, dim); for (const q of dim.getPlayers({ location: pos, maxDistance: 14 })) emit(q, 'death'); }
  let p = isP(by) ? by : null; if (!p && by) p = safe(() => by.getComponent('minecraft:tameable')?.tamedToPlayer) ?? null; if (!p) { const h = ts(e)?.last; if (h) p = world.getAllPlayers().find(q => q.id === h) ?? null; } if (!p?.isValid || id.startsWith('gs:boss_')) return; const d = data(p); if (!d.awake) return;
  const extra = { burning: safe(() => burning(e)) || (ts(e)?.burn ?? 0) > now() - 20, held: safe(() => held(e)), dead: id }; onKill(p, e); onKillEvent(p, id, extra); const hp = safe(() => e.getComponent('minecraft:health').effectiveMax) ?? 10; if (hp < 4) return; addXp(p, Math.min(140, hp) ** .72 * (.9 + d.level * .1) * (1 + blv(d, 'library') * .1)); if (d.level > 5 && Math.random() < .12 && id.startsWith('gs:')) essence(p, 1);
});
world.afterEvents.entityLoad.subscribe(({ entity: e }) => { const id = safe(() => e.typeId) ?? ''; if (!id.startsWith('gs:')) return; orphan(e); if (id.startsWith('gs:god_')) later(3, () => e.isValid && !isPresent(e) && e.remove()); if (id === 'gs:citizen' && e.hasTag('gs_temp')) later(3, () => e.isValid && e.remove()); if (id === 'gs:follower') later(3, () => { if (e.isValid && (e.hasTag('gs_temp') || e.dimension.id !== REALM)) e.remove(); else if (e.isValid) strayFollower(e); }); });
world.afterEvents.weatherChange.subscribe(({ newWeather }) => setRain(newWeather !== 'Clear'));
world.afterEvents.worldLoad.subscribe(() => { safe(() => world.tickingAreaManager.getAllTickingAreas().forEach(x => x.identifier.startsWith('gs_') && world.tickingAreaManager.removeTickingArea(x.identifier))); safe(() => sweepBridges(world, true)); safe(healWorld); system.runTimeout(() => { for (const p of world.getAllPlayers()) if (!ready.has(p.id)) go(() => join(p)); }, 20); });
// Tickers. Work is spread across ticks, and everything heavy is per player and per second ------------------------
let T = 0, saveT = 0; const each = f => { for (const p of world.getAllPlayers()) if (ready.has(p.id)) try { f(p); } catch (e) { log('tick', e); } };
system.runInterval(() => {
  T++; each(p => { const r = run(p); if (!r.buttons && r.wasSneak !== p.isSneaking) { r.wasSneak = p.isSneaking; if (inScene(p)) { if (r.wasSneak) cineButton(p, 'Sneak'); } else sneakInput(p, r.wasSneak); } /* devices that never report buttons */ if (p.isOnGround) r.groundT = now(); if (r.fly) flyTick(p); presenceTick(p, T); if (r.dodgeT && r.dodgeT !== r.dodgeSeen) { r.dodgeSeen = r.dodgeT; emit(p, 'dodge'); } });
  if (T % 2 === 0) each(p => { const r = run(p); if (T % 10 === 0 || r.heldS !== p.selectedSlotIndex) { r.heldS = p.selectedSlotIndex; r.held = mainhand(p); r.casterHeld = caster(r.held); } hud(p); pumpToasts(p); });
  if (T % 5 === 0) each(p => formTick(p, T)); if (T % 10 === 0) { each(p => { if (alive(p)) { passives(p, T); beacon(p, T); } realmSafety(p); arenaSafety(p); dungeonTick(p); beastTick(p, T); }); reapFx(); }
  if (T % 10 === 5) each(sideTick); if (T % 20 === 15) each(p => { if (alive(p) && !inScene(p)) { pressure(p); worshipTick(p); } }); if (T % 20 === 3) each(p => { if (alive(p)) storyTick(p); }); if (T % 20 === 7) each(p => { echoTick(p); marchTick(p); }); if (T % 20 === 9) each(p => { if (alive(p) && !inScene(p)) suitTick(p); }); if (T % 5 === 3) each(p => { if (alive(p) && !inScene(p)) armTick(p, T); }); if (T % 20 === 13) each(worldTick); if (T % 20 === 11) flushAll(); if (T % 40 === 13) each(lifeTick); if (T % 100 === 17) each(p => { realmTick(p); incTick(p); vitals(p); if (!inScene(p) && !run(p).act && !fightOf(p)) { kit(p); hornKit(p); } }); if (T % 200 === 19) { sweepMarks(); safe(() => sweepBridges(world, false)); safe(healTick); safe(quality); }
  if (T % 1200 === 600) each(p => { const r = run(p), d = data(p); if (d.awake && !fightOf(p) && !inScene(p)) remark(p, 'idle', 7000); safe(() => eventTick(p)); const n = r.visitT ??= now() + 12000 + Math.random() * 12000; if (now() > n) { r.visitT = now() + 18000 + Math.random() * 14000; go(() => visit(p)); } });
}, 1);
