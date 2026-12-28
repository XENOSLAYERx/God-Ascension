#!/bin/bash
# Every suite against real Bedrock servers, WIDTH at a time. Usage: tests/run_all.sh [results-file]
cd "$(dirname "$0")/.."; R=${1:-/tmp/gs_results.txt}; : > "$R"; W=${WIDTH:-12}; J=()
add(){ [ -n "$SKIP" ] && [[ "$1 $2" =~ $SKIP ]] && { echo "left out: $1 $2"; return; }; J+=("$1|$2|$3"); }  # SKIP=regex leaves suites out, and says so
for a in thunder fire water nature light darkness war earth death soul space creation destruction fate time void; do add abil $a 100; done
for b in herald warden vaelkor karthos elyssar aurelion ignara chronael zerakh silence umbraxis; do add bosses $b:moves 160; add bosses $b:win 100; done
for i in $(seq 0 19); do add scenes $i/20 120; done; for i in 0 1 2 3; do add gods $i/4 90; done; for i in 1 4 8 10; do add menus $i 100; done; add stage '' 100; add settings '' 100; add look '' 60
for s in 1-1 2-2 3-3 4-4 5-5 6-6 7-7 8-8 9-9 10-10:0 10.2-10:1 10.2-10:2; do add story $s 170; done
for s in race+green+soul choir steps+odds lights+honest appointment+letters+discipline+hearth trial; do add sides $s 200; done; add sides trial3 280
for s in depth slow climb night listen; do add holds $s 190; done
for s in crowd bless ignore pray realm; do add worship $s 110; done; for s in army gods:0 gods:1 gods:2 gods:3 fight:aurelion fight:umbraxis; do add war $s 120; done; for s in star duel:help duel:cheer raid raid:lost caravan clock; do add events $s 120; done; add power "" 150; add power move 100; add power blade 100; add power leave 110
add realm build1 200; for s in build2 build3 live; do add realm $s 130; done; for s in boot input perf multi dev; do add $s "" 110; done
for g in ancient_altar:72:56+hidden_shrine:75:165 fallen_village:198:102+celestial_gateway:161:153 forgotten_temple:100:23+ruined_city:145:65 god_fortress:260:100+divine_dungeon:8:232; do add gen $g 90; done
for r in tide ember hour grave; do add realms $r 280; done; add realms tide:die 110; add titan '' 200; for s in shake pass horn; do add titan $s 260; done
for x in dungeon world titan; do add pair $x 280; done; for b in stormwolf phoenix drake; do add beast $b 130; done; for s in 1 2 3; do add delve $s 280; done; for s in room:pit room:seals room:memory room:vault room:hold room:elite room:den lose leave plan; do add delve $s 120; done
for s in all:0 all:1 all:2 ally answers lose ring; do add rival $s 240; done; for s in day night talk board where $(for j in bandits hounds supplies lost cull troll siege race duel; do echo job-$j; done); do add folk $s 240; done; for s in hits suits altar; do add arms $s 120; done; add walk '' 110; add walk boss 110
for s in access crawl me check items spawn folk story builds events; do add kit $s 140; done; for s in models rooms effects town:vale town:dune worlds:tide worlds:ember worlds:hour worlds:grave realm boss:herald+warden+vaelkor boss:karthos+elyssar+aurelion boss:ignara+chronael+zerakh boss:silence+umbraxis boss:broodmother+gaoler boss:nerevane+brannok boss:lastsecond+morrigal; do add kit $s 300; done
for i in $(seq 0 7); do add kit powers:$i/8 230; done; for i in $(seq 0 9); do add kit scenes:$i/10 280; done
one(){ IFS='|' read s a t <<< "$2"; n=all$1; o=$(python3 tests/bds.py $n --suite $s --arg "$a" --seconds $t --port $((21000+$1*4)) 2>&1); r=$(grep -o "RESULT.*" <<< "$o" || echo "DID NOT FINISH"); u=$(grep "^\(x[0-9]* \)\?\[Scripting\].*Error" <<< "$o" | grep -vc "\[GS\]\|\[GS-TEST\]"); [ "$u" -gt 0 ] && r="$r, but $u uncaught script errors"; { echo "$s $a: $r"; grep "FAIL\|\[GS\]\|Error\|ERROR" <<< "$o" | grep -v "RESULT\|corrupt save" | cut -c1-400 | sed 's/^/    /'; } >> "$3"; rm -rf /opt/gd/run/$n/worlds; }
export -f one; for i in "${!J[@]}"; do echo "$i ${J[$i]}"; done | xargs -P "$W" -d '\n' -I{} bash -c 'x="{}"; one "${x%% *}" "${x#* }" "'"$R"'"'
# Two halves on the same world, with a real server stop between them.
again(){ n=again$1$RANDOM; for h in "$3" "$4"; do IFS='|' read s a <<< "$h"; o=$(python3 tests/bds.py $n --keep --suite $s --arg "$a" --seconds 110 --port $((21900+$1*8)) 2>&1); { echo "$s $a: $(grep -o "RESULT.*" <<< "$o" || echo "DID NOT FINISH")"; grep "FAIL\|\[GS\]" <<< "$o" | cut -c1-400 | sed 's/^/    /'; } >> "$2"; done; rm -rf /opt/gd/run/$n/worlds; }
again 1 "$R" 'persist1|' 'persist2|' & again 2 "$R" 'titan|crash1' 'titan|crash2' & wait; J+=(x x x x)
echo "suites: ${#J[@]}  clean: $(grep -c ', 0 failed$' "$R")"; grep -v ', 0 failed$' "$R" | head -60
