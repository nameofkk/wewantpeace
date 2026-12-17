cd "$(dirname "$0")"   # run from the work folder (site/, frames/, clips/)
L=layBk
( NAME=war SIGN=pro PLAN='[[0.2,"toastoff"],[0.3,"click:#warBtn"],[5.5,"end"]]' node cab5.js > rec-war.log 2>&1
  NAME=tm SIGN=pro PLAN='[[0.4,"js:document.querySelector(\"#tm button[data-r=\\\"7\\\"]\").click()"],[2.6,"js:document.querySelector(\"#tm button[data-r=\\\"30\\\"]\").click()"],[5.0,"end"]]' node cab5.js > rec-tm.log 2>&1
  NAME=tab PLAN='[[0.3,"click:#suBtn"],[3.6,"end"]]' node cab5.js > rec-tab.log 2>&1
  echo laneA done ) &
( NAME=lay SIGN=pro PLAN='[[0.2,"toastoff"],[0.3,"click:#layBtn"],[0.6,"click:#layBk .lpb[data-l=night]"],[1.9,"click:#layBk .lpb[data-l=night]"],[1.9,"click:#layBk .lpb[data-l=damage]"],[3.2,"click:#layBk .lpb[data-l=damage]"],[3.2,"click:#layBk .lpb[data-l=displaced]"],[4.5,"click:#layBk .lpb[data-l=displaced]"],[4.5,"click:#layBk .lpb[data-l=airspace]"],[5.8,"click:#layBk .lpb[data-l=airspace]"],[5.8,"click:#layBk .lpb[data-l=fires]"],[8.6,"end"]]' node cab5.js > rec-lay.log 2>&1
  NAME=tour SIGN=pro PLAN='[[0.2,"toastoff"],[0.3,"key:shelf"],[2.3,"key:plans"],[4.3,"hash:widgets"],[6.3,"hash:settings"],[8.3,"hash:account"],[10.3,"js:window.__fd.open()"],[12.6,"end"]]' node cab5.js > rec-tour.log 2>&1
  echo laneB done ) &
wait
echo all done
