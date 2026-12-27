"""Version 3: everybody and everything that lives in the world outside the story. Data only; models are in beings.py."""
CITIZENS = {  # look: name of the trade, robe, trim, skin, hair, face, hair shape, extra
 'farmer': ('Farmer', '#7a8a4a', '#d8b870', '#c98f66', '#6a4424', 'calm', 'short', 'strawhat'), 'gardener': ('Gardener', '#b05a4a', '#f0e0b0', '#e0ae88', '#a8582a', 'calm', 'long', 'basket'),
 'smith': ('Smith', '#5a4a44', '#c87a30', '#9a6240', '#201814', 'beard', 'short', 'apron'), 'innkeep': ('Innkeeper', '#8a5a34', '#f0ece0', '#e8b890', '#c87830', 'calm', 'short', 'apron'),
 'guard': ('Guard', '#7c8698', '#b03a3a', '#b88058', '#33241a', 'stern', None, 'guard'), 'sentry': ('Sentry', '#6a7488', '#3a6aa8', '#e0ae88', '#8a4a20', 'stern', None, 'guard2'),
 'merchant': ('Merchant', '#6a3a7a', '#ffd070', '#a87048', '#1c1410', 'calm', 'short', 'turban'), 'scholar': ('Scholar', '#34506e', '#d8c890', '#e8c0a0', '#d8d4cc', 'beard', 'long', 'book'),
 'boy': ('Child', '#4a8a9a', '#f0d890', '#d8a27a', '#5a3018', 'calm', 'wild', None), 'girl': ('Child', '#d87a9a', '#fff0d0', '#8a5a3a', '#201410', 'calm', 'long', None),
 'elder': ('Elder', '#4a3a5a', '#e0b84a', '#d8a27a', '#ece8e0', 'beard', 'short', 'cane'), 'sister': ('Sister', '#ece6d8', '#c8a050', '#7a4a30', '#2a1a10', 'closed', 'long', 'lantern'),
 'hunter': ('Hunter', '#4a5a3a', '#a87a48', '#c08a62', '#7a3a1c', 'stern', 'swept', 'hood'), 'baker': ('Baker', '#e8dcc8', '#c86a4a', '#e8b890', '#d89a48', 'calm', 'short', 'cap'),
}
RIVALS = {  # look: name, title, torso, robe, trim, skin, hair, face, hair shape, weapon, weapon colours, shoulders, extra
 'bram': ('Bram Ironjaw', 'Strongest in Three Valleys', 'armor', '#6a625c', '#c87a30', '#c98f66', '#8a3a18', 'beard', 'wild', 'hammer', ('#ffb060', '#8a8078', '#3a2a20'), 'big', None),
 'sable': ('Lady Sable Voss', 'First Blade of the Court', 'robe', '#2a2438', '#d8c8e8', '#ecc8b0', '#18141e', 'calm', 'long', 'rapier', ('#e8e0ff', '#8a6ad0', '#201830'), 'robe', 'cape'),
 'kael': ('Kael the Unbeaten', 'Undefeated, He Says', 'armor', '#3a5a8a', '#ffd866', '#e0ae88', '#f0c850', 'stern', 'swept', 'greatsword', ('#bfe4ff', '#ffd866', '#203048'), 'spike', 'cape'),
 'harrow': ('Old Harrow', 'Taught Everyone You Fear', 'robe', '#5a5a50', '#a89a70', '#d8a27a', '#e8e4dc', 'beard', 'long', 'spear', ('#d0e0d8', '#8a9a8a', '#3a3a30'), 'robe', None),
 'thistle': ('Sister Thistle', 'Collector of Last Words', 'robe', '#3a4a40', '#9ac8a0', '#d8c0b0', '#6a7a6a', 'closed', 'long', 'scythe', ('#a8f0c0', '#4a6a5a', '#1a2420'), 'leaf', 'cape'),
 'dorrin': ('Dorrin Goldhand', 'Owner of This Road', 'armor', '#d8a83c', '#fff0b8', '#e8b890', '#4a2a18', 'calm', 'short', 'sword', ('#fff0a0', '#ffc840', '#6a4a10'), 'big', 'cape'),
 'wren': ('Wren Quickfoot', 'You Will Not See Them', 'robe', '#2e4438', '#8ac86a', '#b07850', '#c85a20', 'calm', 'swept', 'dagger', ('#c8ffb0', '#5a9a5a', '#1a2a20'), 'leaf', 'hood'),
 'olvane': ('Magister Olvane', 'Doctor of Impossible Arts', 'robe', '#3a2a6a', '#8fdcff', '#ecd0b8', '#cfd4e8', 'beard', 'long', 'staff', ('#8fe8ff', '#5a6af0', '#1a1440'), 'robe', 'wizard'),
 'grukka': ('Grukka Bear-Eater', 'It Was Two Bears', 'armor', '#7a4a34', '#e0d0b0', '#a86a48', '#2a1a14', 'war', 'wild', 'axe', ('#ff8a6a', '#a84030', '#301410'), 'rock', None),
 'mask': ('The Masked Fourth', 'The Other Three Lost', 'robe', '#1c1c24', '#e84a4a', '#f0ece8', '#141418', 'mask', 'short', 'scythe', ('#ff6a6a', '#8a1a2a', '#140a10'), 'spike', 'cape'),
 'rhosyn': ('Captain Rhosyn', 'Of the Hundred Banners', 'armor', '#c8ccd8', '#c83a5a', '#c08a62', '#5a2418', 'stern', 'long', 'glaive', ('#ffd0d8', '#e04a6a', '#3a1420'), 'big', 'cape'),
 'tobin': ('Tobin the Baker', 'He Has Had Enough', 'robe', '#ece4d4', '#c86a4a', '#e8b890', '#d89a48', 'war', 'short', 'staff', ('#e8c88a', '#b08a50', '#5a4020'), 'robe', 'cap'),
}
# id: (model, name, hp, dmg, speed, scale, width, height, home, family)
MOBS3 = {
 'skyray': ('skyray', 'Sky Ray', 30, 6, .3, 1, 1.6, .7, 'tide', 'fly'), 'coral_knight': ('coral_knight', 'Coral Knight', 54, 8, .25, 1.1, .8, 2.2, 'tide', 'walk'), 'siren': ('siren', 'Cloud Siren', 36, 7, .28, 1.05, .7, 2.1, 'tide', 'walk'),
 'cinder_imp': ('cinder_imp', 'Cinder Imp', 22, 6, .36, .8, .6, 1.5, 'ember', 'walk'), 'forge_brute': ('forge_brute', 'Forge Brute', 90, 12, .2, 1.25, 1.3, 2.6, 'ember', 'walk'), 'magma_hound': ('magma_hound', 'Magma Hound', 38, 8, .36, 1.2, .9, 1.1, 'ember', 'walk'),
 'clock_sentinel': ('clock_sentinel', 'Clockwork Sentinel', 66, 9, .22, 1.15, .9, 2.4, 'hour', 'walk'), 'time_wisp': ('time_wisp', 'Lost Minute', 24, 7, .32, .9, .6, 1.8, 'hour', 'walk'),
 'bonehound': ('bonehound', 'Bonehound', 26, 6, .37, 1.05, .8, 1, 'grave', 'walk'), 'grave_knight': ('grave_knight', 'Grave Knight', 60, 9, .24, 1.1, .8, 2.2, 'grave', 'walk'), 'wraith': ('wraith', 'Wraith', 34, 8, .32, 1, .6, 1.9, 'grave', 'walk'),
 'stone_troll': ('stone_troll', 'Stone Troll', 84, 10, .21, 1.2, 1.3, 2.7, 'world', 'walk'), 'bandit': ('bandit', 'Road Bandit', 28, 5, .28, 1, .6, 1.9, 'world', 'walk'), 'mimic': ('mimic', 'Mimic', 44, 9, .34, 1, .9, .9, 'dungeon', 'walk'), 'broodling': ('broodling', 'Broodling', 18, 5, .36, .6, .9, .7, 'dungeon', 'walk'),
}
BOSSES3 = {
 'rival': ('rival_kael', 'A Challenger', 220, 7, .3, 1.06, .7, 2, 'walk'),
 'nerevane': ('nerevane', 'Nerevane, the Drowned Crown', 900, 12, .3, 1.55, 1, 3.1, 'walk'), 'brannok': ('brannok', 'Brannok, the Anvil King', 1000, 14, .24, 1.2, 2.2, 4, 'walk'),
 'lastsecond': ('lastsecond', 'The Last Second', 900, 13, .32, 1.6, 1, 3.2, 'walk'), 'morrigal': ('morrigal', 'Morrigal, Shepherd of the Dead', 950, 13, .29, 1.6, 1, 3.3, 'walk'),
 'gaoler': ('gaoler', 'The Gaoler', 520, 10, .24, 1.45, 1.2, 3.2, 'walk'), 'broodmother': ('broodmother', 'Vessa, Mother of Webs', 480, 9, .3, 1.5, 3, 2, 'walk'),
}
BEASTS = {'phoenix': ('Phoenix', 60, 9), 'stormwolf': ('Storm Wolf', 90, 11), 'drake': ('Young Dragon', 110, 13)}
CALM = {'lumen_deer': ('lumen_deer', 'Lumen Stag', 20, .3, 1, .9, 1.6, 'walk'), 'sky_whale': ('sky_whale', 'Sky Whale', 200, .1, 2.6, 4, 3, 'fly'), 'glowmoth': ('glowmoth', 'Glowmoth', 4, .2, 1, .5, .5, 'fly')}
WORLDS = {'tide': 'The Sky Ocean', 'ember': 'The Burning Forge', 'hour': 'The Frozen Moment', 'grave': 'The Land of the Dead'}
ARMS = {  # id: name, shape, blade, accent, damage, what it does on its own, name of the skill, what the skill does, cooldown in seconds
 'tidecaller': ('Tidecaller', 'trident', '#7ff0ff', '#2a8ad8', 11, 'Every third hit throws a wave at everyone near.', 'High Tide', 'A wall of water that runs ahead of you.', 9),
 'anvilbreaker': ('Anvilbreaker', 'hammer', '#ffb040', '#e0501a', 14, 'Hits set the ground on fire.', 'Hammerfall', 'Leap, and land like a falling forge.', 12),
 'hourblade': ('Hourblade', 'rapier', '#ffeaa0', '#c8a040', 10, 'Every fifth hit stops the target.', 'One Free Second', 'Everything near you stops. You do not.', 16),
 'last_harvest': ('Last Harvest', 'scythe', '#9affc8', '#3a9a70', 12, 'Heals you for part of the damage.', 'Reap', 'A wide cut that takes more from the weak.', 11),
 'titancleaver': ('Titancleaver', 'greatsword', '#ffe0a0', '#b08a50', 16, 'Hits harder the healthier the target is.', 'Mountain Split', 'The ground opens in a line.', 13),
 'moonfang': ('Moonfang', 'dagger', '#dfe4ff', '#7a7ae8', 9, 'Hits from behind do more than double.', 'Between Shadows', 'Appear behind your target.', 6),
 'sunpiercer': ('Sunpiercer', 'glaive', '#ffd860', '#ff8a2a', 12, 'Burning targets take half as much again.', 'Dawn Wheel', 'Spin forward through everything.', 9),
 'kingless_axe': ('Kingless Axe', 'axe', '#ff8a7a', '#a83a3a', 13, 'Stronger the less health you have.', 'Come Back', 'Throw it. It returns.', 8),
 'winterspine': ('Winterspine', 'spear', '#d0f4ff', '#6ab0e8', 11, 'Hits slow. The third freezes.', 'Hailstorm', 'Spears of ice fall ahead of you.', 11),
 'starcaller': ('Starcaller', 'staff', '#fff0c0', '#8a7aff', 8, 'Hits call a small star down.', 'Falling Sky', 'Seven stars, one after another.', 14),
}
SETS = {  # id: name, plate, trim, gem, protection, material, bonus for all four
 'tideguard': ('Tideguard', '#2a7a9a', '#d8f0e8', '#7ff0ff', (3, 7, 5, 3), 'tide_pearl', 'You heal in water and rain, and breathe anywhere.'),
 'emberplate': ('Emberplate', '#3a3038', '#ff8a2a', '#ffd060', (4, 8, 6, 3), 'living_ember', 'Fire cannot hurt you. Whoever hits you burns.'),
 'hourmail': ('Hourmail', '#c8b88a', '#8a6a2a', '#fff0b0', (3, 8, 6, 3), 'still_second', 'Once a minute a deadly hit simply has not happened yet.'),
 'gravewarden': ('Gravewarden', '#3a4448', '#a8b8a8', '#8affc0', (4, 8, 6, 3), 'grave_ash', 'Kills heal you, and the dead leave you alone at night.'),
 'titanbone': ('Titanbone', '#cbbf9c', '#7a6a4a', '#ffd060', (5, 9, 7, 4), 'titan_bone', 'Nothing can push you, and you hit back harder.'),
}
WIDE = {  # kinds of divine enchantment. id: name, colour, what it does at levels 1, 2, 3, which items
 'chain': ('Chain Lightning', '#ffe96a', 'Lightning jumps to {} more enemies.', (2, 3, 5)), 'soul': ('Soul Drinker', '#b06aff', 'Drinks {}% of your damage as health.', (4, 7, 11)), 'echo': ('Echo', '#8fe8ff', '{}% chance that a hit lands twice.', (25, 45, 70)),
 'ember': ('Everburn', '#ff8a2a', 'Burns for {} seconds.', (3, 5, 8)), 'frost': ('Winterbite', '#bfe8ff', '{}% chance to freeze.', (12, 20, 30)), 'quake': ('Aftershock', '#c89a5a', 'Every fourth hit shakes the ground for {}% damage.', (50, 80, 120)),
 'grave': ('Grave Call', '#8affc0', '{}% chance that a kill rises to fight for you.', (15, 25, 40)), 'star': ('Starfall', '#fff0c0', '{}% chance to call a star.', (10, 16, 24)), 'giant': ('Giantbane', '#ffb0a0', '{}% more damage to bosses and titans.', (15, 25, 40)),
 'hunger': ('Hunger', '#ff5a6a', 'Each kill adds 4% damage, up to {}%.', (20, 32, 48)), 'time': ('Stolen Time', '#ffe48a', 'Hits shorten your cooldowns by {} tenths of a second.', (3, 5, 8)), 'mercy': ('Last Light', '#fff6d8', 'Under a third health, {}% more damage.', (25, 45, 70)),
}
