/* 자동 생성 파일 — 손으로 고치지 마세요.
 * 원본: design/prototype/index.html (개편 시안), 생성: scripts/sync_v2.py */
window.__WWP_FONTS=["https://fonts.googleapis.com/css2?family=Newsreader:opsz,wght@6..72,400;6..72,500&family=UnifrakturMaguntia&family=Old+Standard+TT:ital,wght@0,400;0,700;1,400&family=PT+Serif:ital,wght@0,400;0,700;1,400&family=Libre+Franklin:wght@400;500;600;700&family=Inter:wght@400;500;600&family=JetBrains+Mono:wght@400;500;700&family=Share+Tech+Mono&family=Doto:wght@700;900&display=swap"];
window.__wwpBoot=function(root){
root.innerHTML="<canvas id=\"gl\" aria-hidden=\"true\"></canvas>\n<div id=\"skel\"><span id=\"skelT\">Loading satellite imagery</span></div>\n<div id=\"css3d\"></div>\n<div id=\"flat\"></div>\n<div id=\"wLab\" aria-hidden=\"true\"></div><div id=\"labels\"></div>\n<div id=\"wf\" aria-hidden=\"true\"></div>\n\n<header class=\"top\">\n <a class=\"brand\" href=\"#home\" aria-label=\"WeWantPeace home\"><svg class=\"mark\" viewBox=\"0 0 28 28\" aria-hidden=\"true\"><path d=\"M3.92 19.6Q14 11.8 24.08 19.6L18.59 25.09H9.41Z\" fill=\"currentColor\" opacity=\".2\"/><path d=\"M3.92 19.6Q14 11.8 24.08 19.6\" fill=\"none\" stroke=\"currentColor\" stroke-width=\"1.4\"/><path d=\"M9.41 2.91H18.59L25.09 9.41V18.59L18.59 25.09H9.41L2.91 18.59V9.41Z\" fill=\"none\" stroke=\"currentColor\" stroke-width=\"1.6\"/><circle cx=\"18\" cy=\"9.6\" r=\"1.8\" fill=\"currentColor\"/></svg><span>WeWantPeace</span></a>\n <div class=\"status\"><span><span class=\"dot\" aria-hidden=\"true\"></span><span><span class=\"hide-s\">Updated </span><b class=\"num ago\" data-t=\"cap\">3 min</b> ago</span></span><span class=\"hide-s\"><b class=\"num\" id=\"hVer\">5</b> in today's brief</span></div>\n <div class=\"tkx\" id=\"tkx\" role=\"region\" aria-label=\"Confirmed changes\"><span class=\"tkh\"><i class=\"wled\" aria-hidden=\"true\"></i><span>Live</span></span><div class=\"tkv\"><div class=\"tkt\" id=\"tkt\"></div></div></div>\n <nav class=\"hnav\" aria-label=\"Site\"><a href=\"#how\" data-how>How it works</a><a href=\"#plans\">Plans</a><a href=\"#method\">Method</a><a href=\"#login\" class=\"keep\" data-out>Log in</a></nav>\n <div class=\"r\"><span class=\"clock num\" id=\"utc\">--:--:-- UTC</span><a class=\"btn solid sm\" id=\"suBtn\" href=\"#signup\" data-out>Sign up</a><a class=\"acc\" id=\"accBtn\" href=\"#signup\" hidden><span class=\"av\" id=\"accI\">Y</span><span>Account</span><span class=\"pp\" id=\"accP\" hidden></span></a></div>\n</header>\n\n<nav class=\"rail\" id=\"rail\" aria-label=\"Cabin\">\n <a class=\"key\" href=\"#window\" data-v=\"window\"><span class=\"hk\">1</span><span class=\"led\"></span><svg viewBox=\"0 0 24 24\" aria-hidden=\"true\"><path d=\"M8.3 3h7.4L21 8.3v7.4L15.7 21H8.3L3 15.7V8.3z\"/><path d=\"M5.2 15.6Q12 10.4 18.8 15.6\"/><circle class=\"f\" cx=\"15\" cy=\"8.4\" r=\"1.4\"/></svg>Window</a>\n <a class=\"key\" href=\"#board\" data-v=\"board\"><span class=\"hk\">2</span><span class=\"led\"></span><svg viewBox=\"0 0 24 24\" aria-hidden=\"true\"><rect x=\"3\" y=\"4\" width=\"18\" height=\"16\" rx=\"2\"/><path d=\"M6.5 9h5v6.5h-5zM13.5 9h4v8h-4z\"/><circle class=\"f\" cx=\"9\" cy=\"9\" r=\"1.2\"/><circle class=\"f\" cx=\"15.5\" cy=\"9\" r=\"1.2\"/></svg>Board</a>\n <a class=\"key\" href=\"#console\" data-v=\"console\"><span class=\"hk\">3</span><span class=\"led\"></span><svg viewBox=\"0 0 24 24\" aria-hidden=\"true\"><path d=\"M2.5 18.5L5 8.5h14l2.5 10z\"/><circle cx=\"8.6\" cy=\"13.6\" r=\"2.3\"/><path d=\"M8.6 13.6l1.3-1.3M14.5 11.5v4.5M17.5 11.5v4.5\"/><circle class=\"f\" cx=\"14.5\" cy=\"12.6\" r=\"1.1\"/><circle class=\"f\" cx=\"17.5\" cy=\"14.8\" r=\"1.1\"/></svg>Console</a>\n <a class=\"key\" href=\"#shelf\" data-v=\"shelf\"><span class=\"hk\">4</span><span class=\"led\"></span><svg viewBox=\"0 0 24 24\" aria-hidden=\"true\"><rect x=\"2.5\" y=\"5\" width=\"12\" height=\"8.5\" rx=\"1\"/><path d=\"M6.5 17h4M8.5 13.5V17\"/><rect x=\"16.5\" y=\"6\" width=\"5\" height=\"10\" rx=\"1.4\"/><path d=\"M1.5 20h21\"/></svg>Shelf</a>\n <a class=\"key\" href=\"#list\" data-v=\"list\"><span class=\"hk\">5</span><span class=\"led\"></span><svg viewBox=\"0 0 24 24\" aria-hidden=\"true\"><path d=\"M4 5h13v13.5a1.5 1.5 0 0 0 1.5 1.5h-13A1.5 1.5 0 0 1 4 18.5z\"/><path d=\"M17 9h3v9.5a1.5 1.5 0 0 1-3 0\"/><path d=\"M7 8.5h7M7 12h2.5M7 15h2.5\"/><rect x=\"11.5\" y=\"11.5\" width=\"2.5\" height=\"3.5\"/></svg>List</a>\n <span class=\"sep\" aria-hidden=\"true\"></span>\n <a class=\"key\" href=\"#plans\" data-v=\"plans\"><svg viewBox=\"0 0 24 24\" aria-hidden=\"true\"><path d=\"M3 7.5a1 1 0 0 1 1-1h16a1 1 0 0 1 1 1V10a2 2 0 0 0 0 4v2.5a1 1 0 0 1-1 1H4a1 1 0 0 1-1-1V14a2 2 0 0 0 0-4z\"/><path d=\"M15 7v1.6M15 11.2v1.6M15 15.4V17\"/></svg>Plans</a>\n <a class=\"key\" href=\"#method\" data-v=\"method\"><svg viewBox=\"0 0 24 24\" aria-hidden=\"true\"><circle cx=\"5\" cy=\"6\" r=\"2.2\"/><circle cx=\"19\" cy=\"6\" r=\"2.2\"/><circle cx=\"12\" cy=\"20\" r=\"2.2\"/><path d=\"M6.8 7.5l3.5 3M17.2 7.5l-3.5 3M12 17.8v-3.4\"/><circle class=\"f\" cx=\"12\" cy=\"12\" r=\"2\"/></svg>Method</a>\n</nav>\n<nav class=\"tabs\" id=\"tabs\" aria-label=\"Cabin\">\n <a class=\"key\" href=\"#window\" data-v=\"window\" aria-label=\"Window\"><span class=\"led\"></span><svg viewBox=\"0 0 24 24\" aria-hidden=\"true\"><path d=\"M8.3 3h7.4L21 8.3v7.4L15.7 21H8.3L3 15.7V8.3z\"/><path d=\"M5.2 15.6Q12 10.4 18.8 15.6\"/><circle class=\"f\" cx=\"15\" cy=\"8.4\" r=\"1.4\"/></svg>Window</a>\n <a class=\"key\" href=\"#board\" data-v=\"board\" aria-label=\"Board\"><span class=\"led\"></span><svg viewBox=\"0 0 24 24\" aria-hidden=\"true\"><rect x=\"3\" y=\"4\" width=\"18\" height=\"16\" rx=\"2\"/><path d=\"M6.5 9h5v6.5h-5zM13.5 9h4v8h-4z\"/><circle class=\"f\" cx=\"9\" cy=\"9\" r=\"1.2\"/><circle class=\"f\" cx=\"15.5\" cy=\"9\" r=\"1.2\"/></svg>Board</a>\n <a class=\"key\" href=\"#console\" data-v=\"console\" aria-label=\"Console\"><span class=\"led\"></span><svg viewBox=\"0 0 24 24\" aria-hidden=\"true\"><path d=\"M2.5 18.5L5 8.5h14l2.5 10z\"/><circle cx=\"8.6\" cy=\"13.6\" r=\"2.3\"/><path d=\"M8.6 13.6l1.3-1.3M14.5 11.5v4.5M17.5 11.5v4.5\"/><circle class=\"f\" cx=\"14.5\" cy=\"12.6\" r=\"1.1\"/><circle class=\"f\" cx=\"17.5\" cy=\"14.8\" r=\"1.1\"/></svg>Console</a>\n <a class=\"key\" href=\"#shelf\" data-v=\"shelf\" aria-label=\"Shelf\"><span class=\"led\"></span><svg viewBox=\"0 0 24 24\" aria-hidden=\"true\"><rect x=\"2.5\" y=\"5\" width=\"12\" height=\"8.5\" rx=\"1\"/><path d=\"M6.5 17h4M8.5 13.5V17\"/><rect x=\"16.5\" y=\"6\" width=\"5\" height=\"10\" rx=\"1.4\"/><path d=\"M1.5 20h21\"/></svg>Shelf</a>\n <a class=\"key\" href=\"#list\" data-v=\"list\" aria-label=\"List\"><span class=\"led\"></span><svg viewBox=\"0 0 24 24\" aria-hidden=\"true\"><path d=\"M4 5h13v13.5a1.5 1.5 0 0 0 1.5 1.5h-13A1.5 1.5 0 0 1 4 18.5z\"/><path d=\"M17 9h3v9.5a1.5 1.5 0 0 1-3 0\"/><path d=\"M7 8.5h7M7 12h2.5M7 15h2.5\"/><rect x=\"11.5\" y=\"11.5\" width=\"2.5\" height=\"3.5\"/></svg>List</a>\n <a class=\"key\" href=\"#plans\" data-v=\"plans\" aria-label=\"Plans\"><span class=\"led\"></span><svg viewBox=\"0 0 24 24\" aria-hidden=\"true\"><path d=\"M3 7.5a1 1 0 0 1 1-1h16a1 1 0 0 1 1 1V10a2 2 0 0 0 0 4v2.5a1 1 0 0 1-1 1H4a1 1 0 0 1-1-1V14a2 2 0 0 0 0-4z\"/><path d=\"M15 7v1.6M15 11.2v1.6M15 15.4V17\"/></svg>Plans</a>\n</nav>\n\n<main id=\"home\" aria-label=\"About WeWantPeace\">\n <section class=\"st l\" data-k=\"0\">\n  <div class=\"rp\"><span class=\"dot live\" aria-hidden=\"true\"></span><span id=\"rpT\">Live now</span></div>\n  <div class=\"rpb\" aria-hidden=\"true\"><i id=\"rpB\"></i></div>\n  <h1>What changed in the world today, and who reported it</h1>\n  <p id=\"heroP\"></p>\n  <p class=\"since\" id=\"since\"></p>\n  <div class=\"row\"><a class=\"btn solid\" href=\"#window\">Enter the cabin</a><span class=\"hint\">or scroll to see how it works</span></div>\n </section>\n <section class=\"st r\" data-k=\"1\" id=\"how\">\n  <h2>A pin appears when three outlets agree</h2>\n  <p>Watch Kyiv. The first report leaves a faint dashed ring and the second adds to it. When a third, independent outlet confirms, the pin turns solid. Only then can an alert go out.</p>\n  <ol class=\"vsteps\" id=\"vsteps\"><li>1 outlet</li><li>2 outlets</li><li>Verified at 3</li></ol>\n  <div class=\"legend\"><span><i style=\"background:var(--worse)\"></i>Getting worse</span><span><i style=\"background:var(--ease)\"></i>Easing</span><span><i style=\"background:var(--ink)\"></i>No clear trend</span><span><i style=\"border:1.5px dashed var(--dim)\"></i>Waiting for a third</span></div>\n </section>\n <section class=\"st l\" data-k=\"2\">\n  <h2>Every pin carries its receipt</h2>\n  <p>Each outlet that reported it, when, and a link to the report. When we fix a place or a count, the fix is logged in public.</p>\n  <div class=\"rcp\" id=\"homeRcp\"></div>\n  <a class=\"tlink\" href=\"#method\">How we count</a>\n </section>\n <section class=\"st r\" data-k=\"3\">\n  <h2>Five changes, then you're done</h2>\n  <p>No endless feed. Read today's brief, close it, come back tomorrow.</p>\n  <ol class=\"tour\" id=\"tour\"></ol>\n  <div class=\"caught\"><i aria-hidden=\"true\">✓</i><span><b>You're caught up</b><br>Next brief at 07:00 UTC, in <span class=\"num\" id=\"cdH\">--</span></span></div>\n </section>\n <section class=\"st l\" data-k=\"4\">\n  <h2>It speaks up only when it matters</h2>\n  <p>Follow up to 2 countries on Free. You hear about a verified change there, never the same event twice, and at most 5 a day.</p>\n  <div class=\"notif hn\" id=\"hNotif\"></div>\n  <div class=\"cap4\"><span>Today</span><i class=\"u\"></i><i></i><i></i><i></i><i></i><span class=\"num\">1 of 5</span></div>\n </section>\n <section class=\"st r\" data-k=\"5\">\n  <h2>It waits on your desktop and lock screen</h2>\n  <p>The globe becomes a widget on your desktop. When a country you follow changes, your iPhone shows it in the Dynamic Island for up to 8 hours, and a lock screen widget keeps the latest. Android gets a home screen widget.</p>\n </section>\n <section class=\"st c\" data-k=\"6\">\n  <h2>Trust is free. Depth is paid.</h2>\n  <div class=\"plansum\"><div><b>Free</b>Today's brief, every source, 2 countries, 7 days of history</div><div><b>Pro, <span class=\"num\">$6.99</span> a month</b>5 countries, your own alert rules, 30 days of history. 7 days free</div><div><b>Pro+, <span class=\"num\">$9.99</span> a month</b>Unlimited countries, 90 days, industry risk, weekly report</div></div>\n  <div class=\"prom\"><span><b>No ads.</b></span><span><b>No betting on wars.</b></span><span><b>The same sources for everyone.</b></span></div>\n  <div class=\"row\"><a class=\"btn solid\" href=\"#signup\" data-out>Create a free account</a><a class=\"btn\" href=\"#window\">Enter the cabin</a><a class=\"tlink\" href=\"#plans\">See all plans</a></div>\n </section>\n</main>\n\n<div class=\"hud\" id=\"hudT\"><span class=\"rdout\" role=\"status\" aria-live=\"polite\"><span class=\"dot\" aria-hidden=\"true\"></span><span class=\"rdl\" id=\"hudW\">Today</span><span class=\"rdv\" id=\"dateL\"></span></span><button type=\"button\" class=\"pbi\" id=\"warBtn\" aria-pressed=\"false\" aria-controls=\"warP\" aria-label=\"Conflict layer\"><span class=\"pl\" aria-hidden=\"true\">Conflict</span><span class=\"ps\" aria-hidden=\"true\"><b class=\"off\">Off</b><b class=\"on\">On</b></span></button><span class=\"kgrp\"><a class=\"key2\" href=\"#console\"><svg viewBox=\"0 0 16 16\" aria-hidden=\"true\"><path d=\"M2.6 8a5.4 5.4 0 1 0 1.6-3.8\" fill=\"none\" stroke=\"currentColor\" stroke-width=\"1.5\" stroke-linecap=\"round\"/><path d=\"M1.8 2.6v2.6h2.6\" fill=\"none\" stroke=\"currentColor\" stroke-width=\"1.5\" stroke-linecap=\"round\" stroke-linejoin=\"round\"/><path d=\"M8 5v3.2l2.2 1.4\" fill=\"none\" stroke=\"currentColor\" stroke-width=\"1.5\" stroke-linecap=\"round\"/></svg>Time machine</a><a class=\"key2 kl\" href=\"#list\"><svg viewBox=\"0 0 16 16\" aria-hidden=\"true\"><rect x=\"2\" y=\"2.5\" width=\"12\" height=\"11\" rx=\"1\" fill=\"none\" stroke=\"currentColor\" stroke-width=\"1.4\"/><path d=\"M4.5 5.5h7M4.5 8h7M4.5 10.5h4.5\" stroke=\"currentColor\" stroke-width=\"1.3\" stroke-linecap=\"round\"/></svg>List view</a></span></div>\n<div class=\"hud\" id=\"zoomC\" role=\"group\" aria-label=\"Zoom the globe\"><button type=\"button\" data-z=\"1\" aria-label=\"Zoom in\" title=\"Zoom in (+)\"><svg viewBox=\"0 0 16 16\" aria-hidden=\"true\"><path d=\"M8 3v10M3 8h10\"/></svg></button><output id=\"zoomV\" class=\"num\" aria-live=\"polite\">1.0×</output><button type=\"button\" data-z=\"-1\" aria-label=\"Zoom out\" title=\"Zoom out (−)\" disabled><svg viewBox=\"0 0 16 16\" aria-hidden=\"true\"><path d=\"M3 8h10\"/></svg></button></div>\n<div class=\"hud\" id=\"warP\" hidden role=\"region\" aria-label=\"Conflict layer\">\n <div class=\"wrow wleg\">\n  <span class=\"wk\"><i class=\"kf\"></i>Confirmed</span>\n  <span class=\"wk\"><i class=\"ke\"></i>Estimated</span>\n  <span class=\"wk\"><svg viewBox=\"0 0 22 12\" aria-hidden=\"true\"><path d=\"M1 11Q11 -3 21 11\" fill=\"none\" stroke=\"#ff6b57\" stroke-width=\"1.4\" stroke-dasharray=\"3 2\"/><circle cx=\"21\" cy=\"11\" r=\"1.8\" fill=\"#ffd9cf\"/></svg><span class=\"wl\">Strike path (24 h)</span><span class=\"ws\">Path, 24 h</span></span>\n  <span class=\"wk\"><i class=\"ka\"></i><span class=\"wl\">Launch area (est.)</span><span class=\"ws\">Launch area</span></span>\n </div>\n <div class=\"wrow wrep\">\n  <button type=\"button\" class=\"wplay\" id=\"wPlay\" aria-label=\"Replay this range\"></button>\n  <div class=\"wbars\" id=\"wBars\" role=\"img\" aria-label=\"Events over time\"></div>\n  <div class=\"wmeta\"><span class=\"wseg\" role=\"group\" aria-label=\"Range\"><button type=\"button\" data-r=\"0\" aria-pressed=\"true\">24 h</button><button type=\"button\" data-r=\"7\" aria-pressed=\"false\">7 d</button><button type=\"button\" data-r=\"30\" aria-pressed=\"false\">30 d</button><button type=\"button\" data-r=\"90\" aria-pressed=\"false\">90 d</button></span><span id=\"wCnt\"></span></div>\n </div>\n <div class=\"wrow wlyr\" id=\"lyrRow\" role=\"group\" aria-label=\"Map layers\"><span class=\"lyk\">Layers</span><span class=\"lyb\"><button type=\"button\" data-ly=\"night\" aria-pressed=\"false\"><span class=\"wl\">Night lights</span><span class=\"ws\">Night</span></button><button type=\"button\" data-ly=\"damage\" aria-pressed=\"false\"><span class=\"wl\">Damage maps</span><span class=\"ws\">Damage</span></button><button type=\"button\" data-ly=\"displacement\" aria-pressed=\"false\"><span class=\"wl\">Displaced people</span><span class=\"ws\">Displaced</span></button><button type=\"button\" data-ly=\"airspace\" aria-pressed=\"false\"><span class=\"wl\">Airspace warnings</span><span class=\"ws\">Airspace</span></button><button type=\"button\" data-ly=\"fires\" data-pro=\"\" aria-pressed=\"false\">Fires<span class=\"lockic\"></span></button><button type=\"button\" data-ly=\"outage\" data-pro=\"\" aria-pressed=\"false\">Outages<span class=\"lockic\"></span></button></span></div>\n <div class=\"wlyA\" id=\"lyrA\" hidden></div>\n <div class=\"wnote\"><span><span class=\"wl\">Sample events for review. Deaths appear only from UCDP records, weeks later.</span><span class=\"ws\">Sample events for review.</span></span><button type=\"button\" id=\"wDemo\">Simulate a new report</button></div>\n</div>\n\n\n<aside id=\"card\" role=\"dialog\" aria-labelledby=\"cardH\"><button class=\"x\" id=\"cardX\" aria-label=\"Close\">×</button><div id=\"cardC\"></div></aside>\n\n<div id=\"paper\" role=\"dialog\" aria-label=\"Today's paper\"><div class=\"pbar\"><span><b>Today's paper</b>The same brief and the same sources, printed</span><a class=\"btn sm pback\" id=\"pBack\" href=\"#window\"><svg viewBox=\"0 0 16 16\" aria-hidden=\"true\"><path d=\"M10 3 5 8l5 5\"/></svg><span id=\"pBackT\">Back to the globe</span></a></div><div class=\"pfr flat\" id=\"pfr\"><article class=\"paper\" id=\"ppr\" lang=\"en\"></article><i class=\"psheen\" aria-hidden=\"true\"></i></div></div>\n\n<div class=\"ov\" id=\"ovPlans\" role=\"dialog\" aria-labelledby=\"plH\"><div class=\"ovb plansb\"><button class=\"x\" data-close aria-label=\"Close\">×</button>\n <div class=\"plhead\"><div><h2 id=\"plH\">Plans</h2><p>Every source count, label and correction is free for everyone. You pay for more countries, your own alert rules and the globe's history.</p></div>\n  <div class=\"bill\" role=\"group\" aria-label=\"Billing period\"><span class=\"kn\" aria-hidden=\"true\"></span><button aria-pressed=\"true\" data-b=\"m\">Monthly</button><button aria-pressed=\"false\" data-b=\"y\">Yearly <span class=\"sv\">Save 25%</span></button><button aria-pressed=\"false\" data-b=\"l\">Lifetime</button></div></div>\n <table class=\"ptab\">\n  <thead><tr><th scope=\"col\">Compare plans</th>\n   <th scope=\"col\"><div class=\"pnm\">Free</div><div class=\"pr2\"><span class=\"roll\"><span>$0</span></span></div><span class=\"per\">For everyone, no card needed</span><a class=\"btn\" id=\"freeCta\" href=\"#signup\"><span class=\"lbl-l\">Create a free account</span><span class=\"lbl-s\">Sign up free</span></a></th>\n   <th scope=\"col\" class=\"pro\"><div class=\"pnm\">Pro <span class=\"tag\" id=\"proTag\">7 days free</span></div><div class=\"pr2\"><span class=\"roll\" data-pk=\"6.99|62.99|149.99\"><span>$6.99</span></span><span class=\"pu\">a month</span></div><span class=\"per\" data-per=\"5.25\"></span><a class=\"btn solid\" id=\"proCta\" href=\"#signup\"><span class=\"lbl-l\">Start 7-day free trial</span><span class=\"lbl-s\">Try 7 days free</span></a></th>\n   <th scope=\"col\"><div class=\"pnm\">Pro+</div><div class=\"pr2\"><span class=\"roll\" data-pk=\"9.99|89.99|199.99\"><span>$9.99</span></span><span class=\"pu\">a month</span></div><span class=\"per\" data-per=\"7.50\"></span><a class=\"btn\" id=\"plusCta\" href=\"#signup\">Choose Pro+</a></th></tr></thead>\n  <tbody>\n   <tr class=\"grp\"><th colspan=\"4\" scope=\"colgroup\">Free for everyone</th></tr>\n   <tr><th scope=\"row\">Today's brief, 3 to 5 verified changes</th><td><i class=\"ok\" role=\"img\" aria-label=\"Included\"></i></td><td class=\"pro\"><i class=\"ok\" role=\"img\" aria-label=\"Included\"></i></td><td><i class=\"ok\" role=\"img\" aria-label=\"Included\"></i></td></tr>\n   <tr><th scope=\"row\">Every source count, label and correction</th><td><i class=\"ok\" role=\"img\" aria-label=\"Included\"></i></td><td class=\"pro\"><i class=\"ok\" role=\"img\" aria-label=\"Included\"></i></td><td><i class=\"ok\" role=\"img\" aria-label=\"Included\"></i></td></tr>\n   <tr><th scope=\"row\">The 3D globe, today</th><td><i class=\"ok\" role=\"img\" aria-label=\"Included\"></i></td><td class=\"pro\"><i class=\"ok\" role=\"img\" aria-label=\"Included\"></i></td><td><i class=\"ok\" role=\"img\" aria-label=\"Included\"></i></td></tr>\n   <tr><th scope=\"row\">Weekly English email</th><td><i class=\"ok\" role=\"img\" aria-label=\"Included\"></i></td><td class=\"pro\"><i class=\"ok\" role=\"img\" aria-label=\"Included\"></i></td><td><i class=\"ok\" role=\"img\" aria-label=\"Included\"></i></td></tr>\n   <tr class=\"grp\"><th colspan=\"4\" scope=\"colgroup\">Following and alerts</th></tr>\n   <tr><th scope=\"row\">Countries you follow</th><td class=\"num\">2</td><td class=\"pro num\">5</td><td>Unlimited</td></tr>\n   <tr><th scope=\"row\">Alerts a day</th><td class=\"num\">5</td><td class=\"pro num\">20</td><td class=\"num\">100</td></tr>\n   <tr><th scope=\"row\">Your own alert rules and quiet hours</th><td><i class=\"no\" role=\"img\" aria-label=\"Not included\"></i></td><td class=\"pro\"><i class=\"ok\" role=\"img\" aria-label=\"Included\"></i></td><td><i class=\"ok\" role=\"img\" aria-label=\"Included\"></i></td></tr>\n   <tr class=\"grp\"><th colspan=\"4\" scope=\"colgroup\">History and depth</th></tr>\n   <tr><th scope=\"row\">Time machine</th><td>7 days</td><td class=\"pro\">30 days</td><td>90 days</td></tr>\n   <tr><th scope=\"row\">Trend line per country</th><td>7 days</td><td class=\"pro\">30 days</td><td>30 days</td></tr>\n   <tr><th scope=\"row\">Industry risk per issue</th><td><i class=\"no\" role=\"img\" aria-label=\"Not included\"></i></td><td class=\"pro\"><i class=\"no\" role=\"img\" aria-label=\"Not included\"></i></td><td><i class=\"ok\" role=\"img\" aria-label=\"Included\"></i></td></tr>\n   <tr><th scope=\"row\">Weekly report</th><td><i class=\"no\" role=\"img\" aria-label=\"Not included\"></i></td><td class=\"pro\"><i class=\"no\" role=\"img\" aria-label=\"Not included\"></i></td><td><i class=\"ok\" role=\"img\" aria-label=\"Included\"></i></td></tr>\n   <tr class=\"grp\"><th colspan=\"4\" scope=\"colgroup\">Devices and extras</th></tr>\n   <tr><th scope=\"row\">Widgets on desktop and phone</th><td class=\"num\">1</td><td class=\"pro\">More, pick their countries</td><td>More, pick their countries</td></tr>\n   <tr><th scope=\"row\">Daily email and small CSV exports</th><td><i class=\"no\" role=\"img\" aria-label=\"Not included\"></i></td><td class=\"pro\"><i class=\"ok\" role=\"img\" aria-label=\"Included\"></i></td><td><i class=\"ok\" role=\"img\" aria-label=\"Included\"></i></td></tr>\n   <tr><th scope=\"row\">Supporter list, monthly notes, new features first</th><td><i class=\"no\" role=\"img\" aria-label=\"Not included\"></i></td><td class=\"pro\"><i class=\"no\" role=\"img\" aria-label=\"Not included\"></i></td><td><i class=\"ok\" role=\"img\" aria-label=\"Included\"></i></td></tr>\n  </tbody>\n </table>\n <div class=\"acct\"><span>Already paying?</span><button class=\"btn sm\" data-acct=\"restore\">Restore a purchase</button><button class=\"btn sm\" data-acct=\"manage\">Manage or cancel</button></div>\n <div class=\"notes\"><span><b>No ads</b>, on any plan.</span><span><b>No betting</b> on wars, ever.</span><span>Trust signals are <b>never</b> behind a paywall.</span></div>\n</div></div>\n\n<div class=\"ov\" id=\"ovMethod\" role=\"dialog\" aria-labelledby=\"mtH\"><div class=\"ovb\"><button class=\"x\" data-close aria-label=\"Close\">×</button>\n <h2 id=\"mtH\">How we count and rank</h2><p>We stopped showing a 0 to 100 tension score: on 11 December every major country, and even the United Kingdom and Spain, sat at 100, so it told you nothing.</p>\n <div class=\"mth\">\n  <div><b>Verified means three independent outlets</b><p>We count outlets that report the same event, not every article about the country. Under three, the item stays unconfirmed and sends no alerts.</p></div>\n  <div><b>Severity</b><p>What happened, in four steps, with the reason always beside it. It is separate from red and green. A hollow mark means it can still change until three outlets confirm.</p><div class=\"sevk\" id=\"sevKey\"></div></div>\n  <div><b>Ranking</b><p>Places are ranked by how many independent outlets confirmed their changes in the last 7 days. The line beside each shows those 7 days against that country's own 30-day range.</p></div>\n  <div><b>Red and green</b><p>Red means reporting rose above the country's own recent range; green means it fell. It describes coverage, not who is right.</p></div>\n  <div><b>Corrections</b><p>When we fix a place, a count or a label, the fix is listed with its time. Nothing is changed silently.</p></div>\n  <div><b>Locations</b><p>Pins sit at city or region level. Military positions are shown only as a region, and only after a delay.</p></div>\n  <div><b>What the globe draws</b><p>Each event is drawn by its type: a storm as a cloud spiral, a strike as a flash, a missile as its path, a blockade as a line at sea. The shapes are symbols placed at the reported place, not satellite pictures.</p></div>\n  <div><b>Summaries</b><p>Every summary sentence comes from the linked reports. No source, no sentence.</p></div>\n  <div><b>Where the data comes from</b><p>About 230 news feeds, read in a full pass roughly every 20 minutes, plus GDELT and UCDP. Outlets are named in text; we show no logos and imply no partnership.</p></div>\n  <div><b>No ads, no betting</b><p>Nothing on the globe is for sale, and we will not turn wars into odds.</p></div>\n </div>\n</div></div>\n\n<div class=\"ov sh\" id=\"share\" role=\"dialog\" aria-labelledby=\"shH\"><div class=\"ovb shb\"><button class=\"x\" data-x aria-label=\"Close\">×</button><div class=\"shp\"><div class=\"sph\" id=\"sph\"><div class=\"sps\" id=\"sps\"></div></div></div><div class=\"shc\" id=\"shc\"></div></div></div>\n<div class=\"ov\" id=\"fbOv\" role=\"dialog\" aria-labelledby=\"fbH\"><div class=\"ovb sm\"><button class=\"x\" data-x aria-label=\"Close\">×</button><div id=\"fbC\"></div></div></div>\n<div class=\"ov\" id=\"buyOv\" role=\"dialog\" aria-labelledby=\"byH\"><div class=\"ovb sm\"><button class=\"x\" data-x aria-label=\"Close\">×</button><div id=\"byC\"></div></div></div>\n<div id=\"toast\" aria-live=\"polite\"></div>\n\n<div id=\"tab\" role=\"dialog\" aria-modal=\"true\" aria-label=\"Account\"><div class=\"tdim\"></div><div id=\"tHold\"><div class=\"tsc\" id=\"tSc\"><div class=\"tdev\" id=\"tDev\"><div id=\"tGlass\"><i class=\"trefl\"></i></div></div><svg class=\"tdeco\" id=\"tDeco\" aria-hidden=\"true\"></svg><svg class=\"hand\" id=\"hL\" aria-hidden=\"true\"></svg><svg class=\"hand\" id=\"hR\" aria-hidden=\"true\"></svg></div></div></div>\n\n<section id=\"list\" aria-label=\"Today's brief, list view\">\n <p class=\"why\" id=\"listWhy\">Showing the list view.</p>\n <article class=\"paper static\" id=\"listP\" lang=\"en\"></article>\n <div id=\"listB\"></div>\n</section>\n\n<div id=\"coach\" role=\"dialog\" aria-labelledby=\"coH\"><div class=\"ch\"><span id=\"coN\">1 of 5</span><button class=\"tlink\" id=\"coSkip\">Skip tour</button></div><h3 id=\"coH\"></h3><p id=\"coP\"></p><div class=\"cf\"><span class=\"dots\" id=\"coD\"></span><button class=\"btn sm\" id=\"coB\">Back</button><button class=\"btn sm solid\" id=\"coX\">Next</button></div></div>\n<div id=\"coRing\" aria-hidden=\"true\"></div>\n\n<!-- wall contents, placed on the cabin walls in 3D, then laid flat once the camera arrives -->\n<div class=\"walls-src\">\n <div class=\"wall board hw\" id=\"wBoard\"><i class=\"scan\"></i><i class=\"hrail\" aria-hidden=\"true\"></i>\n  <div class=\"whead\"><h2>Board</h2><div class=\"m\"><span>Today, <b id=\"bDate\"></b></span><span>Updated <b class=\"num ago\" data-t=\"cap\">3 min</b> ago</span><span><b class=\"num\" id=\"bChecked\"></b> stories checked</span></div><span class=\"lamp\"><span class=\"dot live\" aria-hidden=\"true\"></span>Live</span></div>\n  <div class=\"tkr\"><b><span class=\"led2 on\" aria-hidden=\"true\"></span>Incoming</b><div class=\"tkw\"><div class=\"tk\" id=\"tk\"></div></div></div>\n  <div class=\"pn brief\"><div class=\"ph\"><b>What changed today</b><span id=\"bCount\"></span></div>\n   <div class=\"flt\" role=\"group\" aria-label=\"Filter\"><input class=\"q\" id=\"q\" type=\"search\" placeholder=\"Search places or topics\" aria-label=\"Search the brief\" autocomplete=\"off\"><button class=\"chip\" data-f=\"all\" aria-pressed=\"true\">All</button><button class=\"chip\" data-f=\"worse\" aria-pressed=\"false\">Getting worse</button><button class=\"chip\" data-f=\"ease\" aria-pressed=\"false\">Easing</button><button class=\"chip\" data-f=\"u\" aria-pressed=\"false\">Unconfirmed</button></div>\n   <div class=\"pb\" id=\"brief\"><div class=\"empty\">Loading the brief</div></div><div class=\"pf\"><a href=\"#list\">Read the whole brief in today's paper</a></div></div>\n  <div class=\"pn bFol\"><div class=\"ph\"><b>Following</b><span class=\"num\" id=\"fCount\"></span></div><div class=\"pb\" id=\"follow\"></div><div class=\"pf\" id=\"fNote\">Lines show 7 days; 30-day lines come with Pro.</div></div>\n  <div class=\"pn bRk\"><div class=\"ph\"><b><span class=\"lbl-l\">Most verified reporting</span><span class=\"lbl-s\">Most verified</span></b><span>Last 7 days</span></div><div class=\"pb\" id=\"rank\"></div><div class=\"pf\"><span class=\"num\" id=\"rkN\"></span> stories checked, updated <span class=\"num\" id=\"updT\">21:20</span> UTC. <a href=\"#method\">How it's ranked</a></div></div>\n  <div class=\"pn bFx\"><div class=\"ph\"><b>Corrections</b><span>Public log</span></div><div class=\"pb\" id=\"fixes\"></div></div>\n  <div class=\"pn bCo\"><div class=\"ph\"><b>Collection</b><span>Live status</span></div><div class=\"pb\"><dl class=\"kv\" id=\"coll\"></dl></div><div class=\"pf\">Read from api.wewantpeace.live/health at <span class=\"num\" id=\"hlT\">21:20</span> UTC</div></div>\n </div>\n <div class=\"wall cons hw\" id=\"wCons\"><i class=\"scan\"></i><i class=\"vel a\" aria-hidden=\"true\"></i><i class=\"vel b\" aria-hidden=\"true\"></i><i class=\"vel c\" aria-hidden=\"true\"></i>\n  <div class=\"whead\"><h2>Console</h2><div class=\"m\"><span>Alerts, history and email</span></div><div class=\"lamps\"><span><span class=\"led2 on\" id=\"lpA\" aria-hidden=\"true\"></span><span id=\"lpAt\">Alerts on</span></span><span><span class=\"led2 on\" aria-hidden=\"true\"></span><span class=\"num\" id=\"sentN\">1 of 5</span> sent today</span><span><span class=\"led2\" id=\"lpQ\" aria-hidden=\"true\"></span><span id=\"lpQt\">Quiet hours off</span></span></div></div>\n  <div class=\"pn cAl\"><div class=\"ph\"><b>Alerts</b><span id=\"plnA\">Free plan</span></div><div class=\"pb\" id=\"alerts\"></div></div>\n  <div class=\"pn\"><div class=\"ph\"><b>Time machine</b><span id=\"tmR\">Globe shows today</span></div><div class=\"pb\">\n   <div class=\"tmsl\" id=\"tm\" role=\"group\" aria-label=\"History range\" style=\"--i:0\"><span class=\"th\" aria-hidden=\"true\"></span><button aria-pressed=\"true\" data-r=\"0\" data-n=\"0\">Today</button><button aria-pressed=\"false\" data-r=\"7\" data-n=\"1\">7 days</button><button aria-pressed=\"false\" data-r=\"30\" data-n=\"2\">30 days <span class=\"lockic\"></span></button><button aria-pressed=\"false\" data-r=\"90\" data-n=\"3\">90 days <span class=\"lockic\"></span></button></div>\n   <div id=\"tmNote\" class=\"empty\" style=\"padding:2px 0 8px\"></div>\n   <div id=\"tmDays\"></div></div></div>\n  <div class=\"pn scope\"><div class=\"ph\"><b>Scope</b><span title=\"Each dot is a story, at the hour of its latest report\"><span class=\"lbl-l\">Each dot is a story, at the hour of its latest report</span><span class=\"lbl-s\">Dots: stories by hour</span></span></div><div class=\"pb\"><div class=\"radar\" id=\"radar\" role=\"img\" aria-label=\"Stories placed by the hour of their latest report\"><i class=\"sweep\" id=\"sweep\"></i></div><div class=\"rdo\"><span>Next brief in</span><b id=\"cdS\">--:--:--</b><span>at 07:00 UTC</span><div class=\"lt\"><span>Latest report</span><b id=\"ltR\"></b></div></div></div></div>\n  <div class=\"pn\"><div class=\"ph\"><b>Email</b><span>English</span></div><div class=\"pb\">\n   <div class=\"sw\"><span>Weekly English brief<small>Sundays: what got worse or eased, and your countries. Free</small></span><span class=\"tgw\"><button class=\"tg\" role=\"switch\" aria-checked=\"true\" aria-label=\"Weekly brief\" data-on=\"Weekly brief on. It arrives on Sundays, in English.\" data-off=\"Weekly brief off. You can turn it back on here any time.\"></button><i class=\"tgl\" aria-hidden=\"true\"></i></span></div>\n   <div class=\"sw\"><span>Daily edition<small>Every morning at 07:00 UTC. Pro</small></span><span class=\"tgw\"><button class=\"tg\" role=\"switch\" aria-checked=\"false\" aria-label=\"Daily edition\" data-pro=\"Daily email editions are part of Pro.\" data-on=\"Daily edition on. It arrives at 07:00 UTC.\" data-off=\"Daily edition off.\"></button><i class=\"tgl\" aria-hidden=\"true\"></i></span></div></div></div>\n  <div class=\"pn\"><div class=\"ph\"><b><span class=\"lbl-l\">Next alert, preview</span><span class=\"lbl-s\">Next alert</span></b><span class=\"num\">1 of 5 today</span></div><div class=\"pb\"><div class=\"notif\" id=\"nPrev\"></div><div class=\"upsell\" id=\"backUp\"><span>You opened yesterday's alert. Pro lets you set your own rules.</span><a class=\"btn sm solid\" href=\"#plans\">Try 7 days free</a></div></div></div>\n </div>\n <div class=\"wall shelf hw\" id=\"wShelf\"><i class=\"scan\"></i><i class=\"lightbar\" aria-hidden=\"true\"></i>\n  <div class=\"whead\"><h2>Shelf</h2><div class=\"m\"><span>Where the globe goes with you</span></div></div>\n  <div class=\"dv\" id=\"dvLap\"></div>\n  <div class=\"dv\" id=\"dvPh\"></div>\n  <div class=\"dv\"><div class=\"scard\" id=\"scard\"></div></div>\n  <div class=\"plank\" aria-hidden=\"true\"><span>Laptop</span><span>Phone</span><span>Link preview</span><i class=\"br l\"></i><i class=\"br r\"></i><i class=\"cord\"></i></div>\n  <div class=\"plc\"><i class=\"straps\" aria-hidden=\"true\"></i><b>Desktop widget</b><span id=\"wNote\">Free includes one widget; more come with Pro.</span><div class=\"acts\"><button class=\"btn sm\" id=\"addW\">Add a widget</button></div>\n   <div class=\"pn sp\"><b>Weekly briefs read: <span class=\"num\">3</span> in a row</b>Miss a week and the run keeps going once. No guilt either way.<div class=\"prog\"><i class=\"f\"></i><i class=\"f\"></i><i class=\"f\"></i><i></i></div></div></div>\n  <div class=\"plc\"><i class=\"straps\" aria-hidden=\"true\"></i><b>Dynamic Island and lock screen</b><span>The island stays up to 8 hours after a change. The lock screen widget refreshes through the day. Android gets a home screen widget.</span></div>\n  <div class=\"plc\"><i class=\"straps\" aria-hidden=\"true\"></i><b>Share card</b><div class=\"acts\"><button class=\"btn sm\" data-share-app=\"x\">Post on X</button><button class=\"btn sm\" data-share-app=\"rd\">Reddit</button><button class=\"btn sm\" data-share-app=\"tg\">Telegram</button><button class=\"btn sm\" data-share-app=\"sheet\">More apps</button></div><span>The same 1200 by 630 image a shared link shows. Every card carries its source count.</span>\n   <div class=\"pn sp\"><b>Invite 3 friends, get a month of Pro</b>Paid in Pro time and a badge, never cash.<div class=\"prog\" id=\"invP\"><i class=\"f\"></i><i></i><i></i></div><div class=\"acts\"><span id=\"invN\"><span class=\"num\">1 of 3</span> joined</span><button class=\"btn sm solid\" data-invite>Invite friends</button></div></div>\n   <div class=\"pn sp\"><b>Help verify</b>Add a link to another outlet's report, or flag a wrong place or topic. Links that hold up earn a contributor badge.<div class=\"acts\"><button class=\"btn sm\" data-fb=\"src\">Add a link</button><button class=\"btn sm\" data-fb=\"bad\">Flag a mistake</button></div></div></div>\n </div>\n <div class=\"wall term hw\" id=\"wAuth\"><i class=\"scan\"></i>\n  <div class=\"tbar\"><svg class=\"mark\" viewBox=\"0 0 28 28\" aria-hidden=\"true\" style=\"width:22px;height:22px\"><path d=\"M3.92 19.6Q14 11.8 24.08 19.6\" fill=\"none\" stroke=\"currentColor\" stroke-width=\"1.6\"/><path d=\"M9.41 2.91H18.59L25.09 9.41V18.59L18.59 25.09H9.41L2.91 18.59V9.41Z\" fill=\"none\" stroke=\"currentColor\" stroke-width=\"1.8\"/><circle cx=\"18\" cy=\"9.6\" r=\"2\" fill=\"currentColor\"/></svg><b>Access</b><span id=\"tMode\">Create your account</span><span class=\"num\" id=\"tClk\">--:--:-- UTC</span><button class=\"tback\" data-close aria-label=\"Leave the terminal\">Back</button></div>\n  <div class=\"tscr\"><i class=\"br a\"></i><i class=\"br b\"></i><i class=\"br c\"></i><i class=\"br d\"></i>\n   <aside class=\"tside\"><ol class=\"tsteps\" id=\"tSteps\"></ol><div class=\"tfree\"><b>Free includes</b><ul><li>Today's brief and every source</li><li>Follow 2 countries</li><li>Up to 5 alerts a day</li><li>7 days of history</li></ul></div></aside>\n   <div class=\"tmain\"><div class=\"tstage\" id=\"tStage\"></div></div>\n  </div>\n </div>\n</div>";
var WWPH=window.WWPH||{og:function(){return''},ph:function(){return''}};

{
const D=window.WWP,S=D.stories,$=s=>document.querySelector(s),$$=s=>[...document.querySelectorAll(s)];
/* MATERIALS. Every surface gets a material, a light and an age (README, design rule).
   Small textures are painted once and handed to CSS as --tx-*; the cabin's 3D panels use the same painters.
   Wear always has a cause: hands at switch tips and card edges, tools around fasteners, lint along seams and vents,
   chipped paint on convex edges, hairline scratches along the direction things slide. Kept at "cleaned weekly" level. */
const MAT=(()=>{let s=11;const R=()=>(s=s*16807%2147483647)/2147483647;
 const can=(w,h)=>{const c=document.createElement('canvas');c.width=w;c.height=h||w;return c};
 const vnoise=n=>{const v=Array.from({length:n*n},R),sm=t=>t*t*(3-2*t);return(x,y)=>{x=(x%1+1)%1*n;y=(y%1+1)%1*n;const i=x|0,j=y|0,fx=sm(x-i),fy=sm(y-j),i1=(i+1)%n,j1=(j+1)%n,a=v[j*n+i],b=v[j*n+i1],c=v[j1*n+i],d=v[j1*n+i1];return a+(b-a)*fx+(c-a)*fy+(a-b-c+d)*fx*fy}};
 /* draw f at every tile offset whose box touches the canvas, so tiles join without seams */
 const wrap=(w,h,x0,y0,x1,y1,f)=>{for(const dx of[-w,0,w])for(const dy of[-h,0,h])if(x0+dx<w&&x1+dx>0&&y0+dy<h&&y1+dy>0)f(dx,dy)};
 const rot=(c,q)=>{const o=can(q%2?c.height:c.width,q%2?c.width:c.height),g=o.getContext('2d');g.translate(o.width/2,o.height/2);g.rotate(q*Math.PI/2);g.drawImage(c,-c.width/2,-c.height/2);return o};
 const P={rot};
 /* paint film: orange-peel speckle over slow blotches of thickness */
 P.grain=(w=256,amp=24)=>{const c=can(w),g=c.getContext('2d'),d=g.createImageData(w,w),p=d.data,n1=vnoise(5),n2=vnoise(23);
  for(let y=0;y<w;y++)for(let x=0;x<w;x++){const k=(y*w+x)*4,b=(n1(x/w,y/w)-.5)*.22+(n2(x/w,y/w)-.5)*.3+(R()-.5)*.9;p[k]=p[k+1]=p[k+2]=b>0?255:0;p[k+3]=Math.min(255,Math.abs(b)*amp)}
  g.putImageData(d,0,0);return c};
 /* brushed aluminium: long grit hairlines along x */
 P.brushed=(w=512,h=128,n=1500)=>{const c=can(w,h),g=c.getContext('2d');
  for(let k=0;k<n;k++){const y=(R()*h|0)+.5,x=R()*w,l=30+R()*w*.7,a=.014+R()*.06;g.strokeStyle=R()<.5?`rgba(255,255,255,${a})`:`rgba(0,0,0,${a})`;g.lineWidth=R()<.88?1:2;
   wrap(w,h,x,y-1,x+l,y+1,(dx,dy)=>{g.beginPath();g.moveTo(x+dx,y+dy);g.lineTo(x+l+dx,y+dy);g.stroke()})}return c};
 /* scratches: hairlines mostly along one direction, a few deep ones with a dark lip below the bright edge (light is up left), short scuff clusters */
 P.scratch=(w=640,dir=0,n=40,str=1)=>{const c=can(w),g=c.getContext('2d');g.lineCap='round';
  const one=(x,y,a,l,wd,al)=>{al*=str;const bx=x+Math.cos(a)*l,by=y+Math.sin(a)*l,cx=(x+bx)/2+(R()-.5)*l*.14,cy=(y+by)/2+(R()-.5)*l*.14,q=(t,p0,p1,pc)=>(1-t)*(1-t)*p0+2*(1-t)*t*pc+t*t*p1;
   wrap(w,w,Math.min(x,bx)-4,Math.min(y,by)-4,Math.max(x,bx)+4,Math.max(y,by)+4,(dx,dy)=>{for(let i=0;i<6;i++){const t0=i/6,t1=(i+1)/6,m=Math.sin(Math.PI*(t0+t1)/2),x0=q(t0,x,bx,cx)+dx,y0=q(t0,y,by,cy)+dy,x1=q(t1,x,bx,cx)+dx,y1=q(t1,y,by,cy)+dy;
    g.strokeStyle=`rgba(0,0,0,${al*.6*m})`;g.lineWidth=wd;g.beginPath();g.moveTo(x0+.5,y0+.9);g.lineTo(x1+.5,y1+.9);g.stroke();
    g.strokeStyle=`rgba(255,255,255,${al*m})`;g.lineWidth=wd*.75;g.beginPath();g.moveTo(x0,y0);g.lineTo(x1,y1);g.stroke()}})};
  for(let k=0;k<n;k++)one(R()*w,R()*w,dir+(R()-.5)*.45,18+R()*150,.5+R()*.5,.09+R()*.16);
  for(let k=0;k<4;k++)one(R()*w,R()*w,dir+(R()-.5)*.8,70+R()*200,1+R()*.7,.22+R()*.18);
  for(let k=0;k<3;k++){const x=R()*w,y=R()*w,a=R()*Math.PI;for(let j=0;j<16;j++)one(x+(R()-.5)*34,y+(R()-.5)*14,a+(R()-.5)*.16,4+R()*15,.5,.1+R()*.12)}
  return c};
 /* dust and lint: specks and a few curled fibres; pale on dark surfaces, grey on pale ones */
 P.dust=(w=512,light=true,n=300,fib=16)=>{const c=can(w),g=c.getContext('2d'),col=light?'232,228,218':'92,84,70';
  for(let k=0;k<n;k++){const x=R()*w,y=R()*w,r=.35+R()*R()*1.25;g.fillStyle=`rgba(${col},${.1+R()*.38})`;g.beginPath();g.arc(x,y,r,0,7);g.fill()}
  for(let k=0;k<fib;k++){const x=20+R()*(w-40),y=20+R()*(w-40),l=5+R()*15,a=R()*7;g.strokeStyle=`rgba(${col},${.2+R()*.25})`;g.lineWidth=.45+R()*.4;g.beginPath();g.moveTo(x,y);
   g.bezierCurveTo(x+Math.cos(a)*l*.5+(R()-.5)*9,y+Math.sin(a)*l*.5+(R()-.5)*9,x+Math.cos(a+1)*l*.7,y+Math.sin(a+1)*l*.7,x+Math.cos(a)*l,y+Math.sin(a)*l);g.stroke()}
  return c};
 /* lint packed along a seam or a sill: dense at the bottom edge of the strip, thinning upward */
 P.seam=(w=600,h=16)=>{const c=can(w,h),g=c.getContext('2d');
  for(let k=0;k<260;k++){const x=R()*w,y=h-Math.pow(R(),2.2)*h,r=.3+R()*R()*1.1;g.fillStyle=`rgba(226,222,212,${(.08+R()*.3)*(y/h)})`;g.beginPath();g.arc(x,y,r,0,7);g.fill()}
  for(let k=0;k<12;k++){const x=R()*w,y=h-1-R()*4,l=4+R()*10;g.strokeStyle=`rgba(226,222,212,${.18+R()*.2})`;g.lineWidth=.5;g.beginPath();g.moveTo(x,y);g.quadraticCurveTo(x+l/2,y-2-R()*4,x+l,y-R()*2);g.stroke()}
  return c};
 /* fingerprints: oval ridge whorls with broken ridges, one side pressed harder, a faint grease halo */
 P.prints=(w=320,h=200,k=3,col='255,255,255',amp=1)=>{const c=can(w,h),g=c.getContext('2d');
  for(let i=0;i<k;i++){const cx=w*(.2+.6*R()),cy=h*(.3+.4*R()),rot=(R()-.5)*1.3,sc=.75+R()*.4,pa=R()*7;g.save();g.translate(cx,cy);g.rotate(rot);g.scale(sc,sc);
   const halo=g.createRadialGradient(0,0,2,0,0,28);halo.addColorStop(0,`rgba(${col},${.06*amp})`);halo.addColorStop(1,`rgba(${col},0)`);g.fillStyle=halo;g.beginPath();g.ellipse(0,0,21,28,0,0,7);g.fill();
   g.lineWidth=.8;for(let r=2;r<25;r+=1.6){g.setLineDash([3+R()*7,1+R()*2.2]);g.beginPath();for(let t=0;t<=72;t++){const a=t/72*Math.PI*2,wob=1+.05*Math.sin(a*3+r*.7)+.025*Math.sin(a*7+i),x=Math.cos(a)*r*.72*wob,y=Math.sin(a)*r*wob*(a>3.6&&a<5.8?.92:1);t?g.lineTo(x,y):g.moveTo(x,y)}
    const pr=.55+.45*Math.cos(pa);g.strokeStyle=`rgba(${col},${.11*amp*(1-r/27)*pr})`;g.stroke()}
   g.restore()}
  g.setLineDash([]);return c};
 /* Nomex plain weave: each thread shaded round, some threads a touch thicker and paler (slubs) */
 P.weave=(cell=3,n=32,amp=1)=>{const w=cell*n,c=can(w),g=c.getContext('2d'),tr=Array.from({length:n},()=>(R()-.5)*.6),tc=Array.from({length:n},()=>(R()-.5)*.6);
  for(let j=0;j<n;j++)for(let i=0;i<n;i++){const x=i*cell,y=j*cell,v=(i+j)%2,gr=v?g.createLinearGradient(x,0,x+cell,0):g.createLinearGradient(0,y,0,y+cell),t=v?tc[i]:tr[j];
   gr.addColorStop(0,`rgba(0,0,0,${.13*amp})`);gr.addColorStop(.38,`rgba(255,255,255,${(.2+t*.18)*amp})`);gr.addColorStop(1,`rgba(0,0,0,${.17*amp})`);g.fillStyle=gr;g.fillRect(x,y,cell,cell)}
  return c};
 /* velcro loop pile */
 P.loops=(w=48)=>{const c=can(w),g=c.getContext('2d');g.lineWidth=.55;
  for(let k=0;k<190;k++){const x=R()*w,y=R()*w,r=.7+R()*1.5,a=R()*7,b=a+2+R()*2.4,lt=R()<.55;g.strokeStyle=lt?'rgba(255,255,255,.34)':'rgba(0,0,0,.2)';wrap(w,w,x-r,y-r,x+r,y+r,(dx,dy)=>{g.beginPath();g.arc(x+dx,y+dy,r,a,b);g.stroke()})}return c};
 /* chipped paint along one edge (y=0): bare aluminium flecks with a dark paint lip, mostly tiny */
 P.chips=(w=600,h=10,n=24)=>{const c=can(w,h),g=c.getContext('2d');
  for(let k=0;k<n;k++){const x=R()*w,cw=1+R()*R()*13,ch=.6+R()*R()*(cw>7?5:2.4),pts=[];const m=4+(R()*4|0);for(let i=0;i<=m;i++){const t=i/m;pts.push([x+t*cw,Math.sin(t*Math.PI)*ch*(.55+R()*.7)])}
   for(const [col,oy] of[['rgba(0,0,0,.4)',.8],[`rgba(198,204,210,${.5+R()*.4})`,0]]){g.fillStyle=col;g.beginPath();g.moveTo(x,0);pts.forEach(p=>g.lineTo(p[0],p[1]+oy));g.closePath();g.fill()}}
  return c};
 /* polish and scuffs where hands keep landing: a soft sheen crossed by tiny random marks */
 P.scuff=(w=160)=>{const c=can(w),g=c.getContext('2d'),h=g.createRadialGradient(w/2,w/2,0,w/2,w/2,w/2);h.addColorStop(0,'rgba(255,255,255,.07)');h.addColorStop(1,'rgba(255,255,255,0)');g.fillStyle=h;g.fillRect(0,0,w,w);
  for(let k=0;k<90;k++){const r=Math.sqrt(R())*w*.42,a=R()*7,x=w/2+Math.cos(a)*r,y=w/2+Math.sin(a)*r,l=2+R()*9,b=R()*7;g.strokeStyle=`rgba(255,255,255,${.05+R()*.12})`;g.lineWidth=.5;g.beginPath();g.moveTo(x,y);g.lineTo(x+Math.cos(b)*l,y+Math.sin(b)*l);g.stroke()}return c};
 /* tool marks around a fastener: short arcs where a driver slipped */
 P.tool=(w=26)=>{const c=can(w),g=c.getContext('2d');g.lineCap='round';
  for(let k=0;k<7;k++){const r=6.5+R()*5,a=R()*7,l=.2+R()*.5;g.strokeStyle=`rgba(0,0,0,${.25+R()*.2})`;g.lineWidth=.8;g.beginPath();g.arc(w/2+.4,w/2+.7,r,a,a+l);g.stroke();g.strokeStyle=`rgba(255,255,255,${.2+R()*.25})`;g.lineWidth=.6;g.beginPath();g.arc(w/2,w/2,r,a,a+l);g.stroke()}return c};
 /* inventory barcode sticker, as on every ISS bag and panel */
 P.bar=(code='WWP 0412 7')=>{const c=can(124,34),g=c.getContext('2d');g.fillStyle='#f4f3ee';g.fillRect(0,0,124,34);let x=8;while(x<114){const b=1+(R()*3|0);g.fillStyle='#16181a';g.fillRect(x,5,b,18);x+=b+1+(R()*2.6|0)}
  g.font='7px monospace';g.fillText(code,10,31);const e=g.createLinearGradient(0,0,124,34);e.addColorStop(0,'rgba(120,104,72,.0)');e.addColorStop(.85,'rgba(120,104,72,.0)');e.addColorStop(1,'rgba(120,104,72,.25)');g.fillStyle=e;g.fillRect(0,0,124,34);return c};
 /* hand them to CSS as blob URLs (short strings, decoded once); data URLs only if blobs fail */
 const set=(k,c)=>{const put=u=>document.documentElement.style.setProperty('--tx-'+k,`url(${u})`);try{c.toBlob(b=>b?put(URL.createObjectURL(b)):put(c.toDataURL()))}catch(e){try{put(c.toDataURL())}catch(e2){}}};
 P.css=()=>{const ch=P.chips();
  set('grain',P.grain());set('grain2',P.grain(256,12));set('brushed',P.brushed());set('brushedv',rot(P.brushed(512,128,1200),1));
  set('scratch',P.scratch());set('scratch2',P.scratch(640,.6,26,.7));set('dustl',P.dust());set('dustg',P.dust(512,true,46,0));set('dusts',P.dust(512,true,120,3));set('dustd',P.dust(512,false,220,10));
  set('seam',P.seam());set('print',P.prints());set('printd',P.prints(320,200,2,'96,86,66',1.3));set('weave',P.weave());set('weave2',P.weave(2,40,.8));set('loops',P.loops());
  set('cht',ch);set('chb',rot(ch,2));set('chl',rot(P.chips(600,10,18),3));set('chr',rot(P.chips(600,10,18),1));
  set('scuff',P.scuff());set('tool',P.tool());set('bar',P.bar())};
 return P})();
(window.requestIdleCallback||setTimeout)(()=>MAT.css(),{timeout:600});
/* keep a number with its unit and with the short word before it ("17 outlets", "07:00 UTC", "in 8 h 00 min", "Pro 20"), so a line never ends on a bare number */
const NB=' ',G1=/(\d[\d.,:%]*) (?=[^\s\d])/g,G2=/(^|[\s(])([A-Za-z+$]{1,4}) (?=\$?\d)/g;
const lastT=t=>{const p=t.parentNode;if(!p)return false;let n=p.lastChild;while(n&&n.nodeType===3&&!n.data.trim())n=n.previousSibling;return n===t};
/* only visible text: the published page keeps its <style> and <script> inside <body>, and their text must stay untouched */
const SKIP=/^(SCRIPT|STYLE|NOSCRIPT|TEXTAREA|TITLE|CODE|PRE|svg|SVG)$/;
const glueT=t=>{const P=t.parentNode;if(!P||P.nodeType!==1||SKIP.test(P.nodeName)||P.closest('script,style,noscript,textarea,svg'))return;let v=t.data,o=v;v=v.replace(G1,'$1'+NB).replace(G2,'$1$2'+NB).replace(/(\w)-(?=\w)/g,'$1-\u2060');
 if(lastT(t)&&t.parentNode.textContent.trim().split(/\s+/).length>=4)v=v.replace(/(\S{1,14}) (\S{1,12}\s*)$/,'$1'+NB+'$2');
 if(v[0]===' '){const p=t.previousSibling;if(p&&/\d$/.test(p.textContent))v=NB+v.slice(1)}
 if(v.endsWith(' ')){const n=t.nextSibling;if(n&&/^\$?\d/.test(n.textContent)&&/(^|\s)[A-Za-z+]{1,4} $/.test(v))v=v.slice(0,-1)+NB}
 if(v!==o)t.data=v};
const glue=r=>{if(r.nodeType===3){glueT(r);return}if(r.nodeType!==1||r.closest('script,style'))return;const w=document.createTreeWalker(r,NodeFilter.SHOW_TEXT);let n;while((n=w.nextNode()))glueT(n)};
glue(document.body);new MutationObserver(ms=>{for(const m of ms){if(m.type==='characterData')glueT(m.target);else m.addedNodes.forEach(glue)}}).observe(document.body,{subtree:true,childList:true,characterData:true});
S.forEach(s=>s.outlets.sort((a,b)=>new Date(a.t)-new Date(b.t)));
/* globe labels name the place; the card names the country */
S.forEach(s=>{s.lb=s.lb||s.region.replace(/ region$/,'');s.loc=s.loc||'Shown at city level.'});
const esc=v=>String(v).replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const CAP=new Date(D.captured),RM=matchMedia('(prefers-reduced-motion: reduce)').matches;
const T0=Date.now();
/* dates in the copy follow the capture time of the data */
const DFMT=(d,o,l)=>d.toLocaleDateString(l||'en-GB',Object.assign({timeZone:'UTC'},o)),D_SHORT=DFMT(CAP,{weekday:'short',day:'numeric',month:'short'}),D_LONG=DFMT(CAP,{weekday:'long',day:'numeric',month:'long'}),D_DM=DFMT(CAP,{day:'numeric',month:'short'}),D_DML=DFMT(CAP,{day:'numeric',month:'long'}),D_MON=DFMT(CAP,{month:'long'}),D_US=DFMT(CAP,{month:'short',day:'numeric'},'en-US').replace(' ','. '),D_HM=CAP.toISOString().slice(11,16),D_T7=DFMT(new Date(+CAP+7*864e5),{day:'numeric',month:'long'}),D_M1=DFMT(new Date(Date.UTC(CAP.getUTCFullYear(),CAP.getUTCMonth()+1,CAP.getUTCDate())),{day:'numeric',month:'long'}),D_Y1=DFMT(new Date(Date.UTC(CAP.getUTCFullYear()+1,CAP.getUTCMonth(),CAP.getUTCDate())),{day:'numeric',month:'long',year:'numeric'});
const agoTxt=t=>{const m=Math.max(1,Math.round((CAP-new Date(t))/6e4)+Math.floor((Date.now()-T0)/6e4));return m<60?m+' min':m<2880?Math.round(m/60)+' h':Math.round(m/1440)+' d'};
const utc=t=>new Date(t).toISOString().slice(11,16)+' UTC';
const pl=(n,a,b)=>`<span class="num">${n}</span> ${n===1?a:b}`;
/* today = latest report in the last 24 hours; older stories only appear in the time machine */
const recent=s=>CAP-new Date(s.t)<864e5;
const BRIEF=S.filter(s=>s.ver&&recent(s)).sort((a,b)=>b.n-a.n||new Date(b.t)-new Date(a.t)).slice(0,5),WAIT=S.filter(s=>!s.ver&&recent(s)),EXTRA=S.filter(s=>s.ver&&recent(s)&&!BRIEF.includes(s));
const hid=new Set();let rng=0;const shown=i=>(rng>0||recent(S[i]))&&!hid.has(S[i].topic);
const COL={worse:'#ff6b57',ease:'#5fd39a',flat:'#e9eef5'};
/* a long label and a short one; the short one shows where the column is narrow */
const L2=(l,s)=>`<span class="lbl-l">${l}</span><span class="lbl-s">${s}</span>`;
const spk=a=>{if(!a||a.length<2)return'<svg class="spk"></svg>';const W=74,H=22,lo=Math.min(...a),hi=Math.max(...a),sp=hi-lo||1;return`<svg class="spk" viewBox="0 0 ${W} ${H}" preserveAspectRatio="none" aria-hidden="true"><path d="M${a.map((v,i)=>(i/(a.length-1)*W).toFixed(1)+' '+(H-(v-lo)/sp*H).toFixed(1)).join('L')}"/></svg>`};
const lab=s=>s.ver?`<span class="lbl v">Verified</span>`:`<span class="lbl u">Unconfirmed</span>`;
const dirTxt=d=>d==='worse'?'<span class="worse">Getting worse</span>':d==='ease'?'<span class="ease">Easing</span>':'';
const KY=Math.max(0,S.findIndex(s=>s.key));
$('#bDate').textContent=CAP.toLocaleDateString('en-GB',{day:'numeric',month:'long',timeZone:'UTC'});$('#dateL').textContent=CAP.toLocaleDateString('en-GB',{day:'2-digit',month:'short',timeZone:'UTC'}).replace('Sept','Sep');
$('#hVer').textContent=BRIEF.length;$('#updT').textContent=D_HM;$('#bChecked').textContent=$('#rkN').textContent=D.checked;
$('#heroP').textContent=`We read about 230 news feeds around the clock. Today ${BRIEF.length} verified changes made the brief, out of ${D.checked} stories we checked, and each one names the outlets that reported it.`;
const HK={cabin:false};
/* account state: who is signed in and on which plan */
const AU={mode:'signup',step:0,email:'',sel:[],user:null,plan:null,cycle:'m',timer:0,run:0};
const LIM=()=>AU.plan==='plus'?99:AU.plan==='pro'?5:2,PLN=()=>AU.plan==='plus'?'Pro+':AU.plan==='pro'?'Pro':'Free';let fNew=null;
/* severity: what happened, in four steps, kept apart from red and green */
const SVW=['','Watch','Serious','Severe','Critical'],SVD=['','No one hurt, nothing damaged','Damage, disruption or injuries','Deaths confirmed','10 or more deaths, or a country-wide emergency'];
const SEV=S.map(s=>s.sev||{l:1,r:'no one hurt'});
const sevBars=(l,pv)=>`<span class="sev${pv?' pv':''}" data-l="${l}" aria-hidden="true"><i></i><i></i><i></i><i></i></span>`;
const sevH=i=>sevBars(SEV[i].l,!S[i].ver);
const sevW=i=>`<span class="svw">${sevH(i)}<span>${SVW[SEV[i].l]}${S[i].ver?'':', provisional'}</span></span>`;
const sevL=i=>`${SVW[SEV[i].l]}: ${SEV[i].r}${S[i].ver?'':', provisional until three outlets confirm'}`;
$('#sevKey').innerHTML=[1,2,3,4].map(l=>`<div class="skr">${sevBars(l)}<b>${SVW[l]}</b><span>${SVD[l]}</span></div>`).join('')+`<div class="skr">${sevBars(2,1)}<b>Hollow</b><span>Provisional, can still change</span></div>`;
const MARK='<svg viewBox="0 0 28 28" aria-hidden="true"><path d="M3.92 19.6Q14 11.8 24.08 19.6L18.59 25.09H9.41Z" fill="currentColor" opacity=".2"/><path d="M3.92 19.6Q14 11.8 24.08 19.6" fill="none" stroke="currentColor" stroke-width="1.6"/><path d="M9.41 2.91H18.59L25.09 9.41V18.59L18.59 25.09H9.41L2.91 18.59V9.41Z" fill="none" stroke="currentColor" stroke-width="1.8"/><circle cx="18" cy="9.6" r="2" fill="currentColor"/></svg>';
const IR=Math.max(0,S.findIndex(s=>s.alt));
let fol=['UA','IR'];const NM=Object.assign({},D.names||{},Object.fromEntries(S.map(s=>[s.cc,s.place])));const RK=Object.fromEntries(D.rank.map((r,i)=>[r.cc,i+1]));
/* home demos */
{const s=S[KY];$('#homeRcp').innerHTML=`<div class="hd">${esc(s.lb)}: ${esc(s.h)}</div><div class="hsv">${sevH(KY)}<span>${esc(sevL(KY))}</span></div>`+s.outlets.slice(0,4).map(o=>`<div class="rw"><span>${esc(o.n)}</span><span class="num">${utc(o.t)}</span></div>`).join('')+`<div class="rw"><span>and ${s.n-4} more outlets</span><span>${lab(s)}</span></div>`;
 $('#hNotif').innerHTML=`<div class="h"><span>WeWantPeace</span><span>now</span></div><b>${esc(s.place)}: verified by ${s.n} outlets</b><br>${esc(s.h)}`}
/* devices: one drawing for the home page and the shelf */
const lapH=home=>{const s=S[KY],o=S[IR];return`<div class="lap"><div class="lid"><div class="lscr${home?'':' wp'}"><div class="mb"><span class="dotm"></span><b>Desktop</b><span>File</span><span>View</span><span class="sp2"><span>${D_SHORT}</span> <span class="num">${D_HM}</span></span></div><div class="wnd"><i></i><i></i><i></i><i></i></div><div class="dwg${home?' hole':''}"><span class="gslot">${home?'':'<span class="mglobe"><i></i></span>'}</span><span class="dt"><small>WeWantPeace</small><b>${esc(s.place)}</b><span><span class="num">${s.n}</span> outlets verified</span><small>Updated <span class="num ago" data-t="s${KY}">1 h</span> ago</small></span></div><div class="dnt"><span class="aico">${MARK}</span><span><b>${esc(o.place)}: verified by ${o.n} outlets</b><span class="dnb">${esc(o.h)}</span></span></div><div class="dock"><i></i><i></i><span class="aico">${MARK}</span><i></i><i></i></div></div></div><div class="lbase"></div></div>`};
const iphH=()=>{const s=S[KY],o=S[IR];return`<div class="iph"><div class="iscr"><span class="earth"></span><div class="isb"><span class="sig"><i></i><i></i><i></i><i></i></span><span class="bt"></span></div><span class="di"></span><div class="dix"><span class="mglobe"><i></i></span><span><b>${esc(s.place)}</b><small><span class="num">${s.n}</span> outlets verified</small></span><span class="tm2">now</span></div><div class="lkd">${D_LONG}</div><div class="lkt">${D_HM}</div><div class="lws"><div class="lw3 lockW"></div><div class="lwc"><b>1</b><small>of 5</small></div></div><div class="lnt"><span class="aico">${MARK}</span><span class="t">WeWantPeace<span>now</span></span><p>${esc(o.place)}: verified by ${o.n} outlets. ${esc(o.h)}.</p></div><span class="lkb l"></span><span class="lkb r"></span><span class="hbar2"></span></div></div>`};
$('#wf').innerHTML=lapH(true)+iphH();$('#dvLap').innerHTML=lapH(false);$('#dvPh').innerHTML=iphH();
const drawLock=()=>$$('.lockW').forEach(e=>e.innerHTML=`<div class="h"><span>Following</span><span>outlets</span></div>`+(fol.length?fol.slice(0,2).map(c=>{const s=S.find(x=>x.cc===c&&x.ver&&recent(x));return`<div><span>${esc(NM[c])}</span><span class="num">${s?s.n:0}</span></div>`}).join(''):'<div><span>No country yet</span></div>'));
const devTick=()=>{const q=Math.floor(Date.now()/1000);$$('.dix').forEach(e=>e.classList.toggle('in',RM||q%8<5));$$('.dnt').forEach(e=>e.classList.toggle('in',RM||(q+4)%8<5))};
$('#tour').innerHTML=BRIEF.map((s,k)=>`<li${k?'':' class="on"'}><button data-k="${k}"><span class="k num">${k+1}</span><span>${esc(s.lb)}</span><span class="o"><span class="num">${s.n}</span> outlets</span><span class="hl">${esc(s.h)}</span></button></li>`).join('');
/* board: the reports coming in, then the brief */
{const R=S.flatMap(s=>s.outlets.map(o=>({o,s,t:+new Date(o.t)}))).sort((a,b)=>b.t-a.t).slice(0,16),one=R.map(x=>`<span><span class="num">${utc(x.o.t).slice(0,5)}</span><b>${esc(x.o.n)}</b>${esc(x.s.h)}</span>`).join('');$('#tk').innerHTML=one+one.replace(/<span><span class="num">/g,'<span aria-hidden="true"><span class="num">')}
let flt='all',qv='';
const drawBrief=()=>{const B=BRIEF.filter(s=>!hid.has(s.topic)),L=(flt==='u'?WAIT:B.filter(s=>flt==='all'||s.dir===flt)).filter(s=>!qv||[s.place,s.region,s.h,s.why,s.topic].join(' ').toLowerCase().includes(qv));
 $('#bCount').textContent=flt==='u'?`${WAIT.length} waiting for a third outlet`:`${B.length} changes, about ${Math.max(1,Math.round(B.length*.8))} min`+(hid.size?`, ${hid.size} topic${hid.size>1?'s':''} hidden`:'');
 $('#brief').innerHTML=(L.length?L.map(s=>{const i=S.indexOf(s);return`<button class="it" data-i="${i}"><div class="a"><b>${esc(s.place)}, ${esc(s.region)}</b><span>Updated <span class="num ago" data-t="s${i}">${agoTxt(s.t)}</span> ago</span></div><h4>${esc(s.h)}</h4><div class="c">${lab(s)}${sevW(i)}<span><span class="num">${s.n}</span> ${s.n===1?'outlet':'independent outlets'}</span>${dirTxt(s.dir)}</div></button>`}).join(''):`<div class="empty">${qv?'Nothing in today\'s brief matches '+esc(qv)+'. Try a country or a topic such as sanctions.':flt==='worse'?'Nothing in today\'s brief is getting worse.':flt==='ease'?'Nothing in today\'s brief is easing.':'Nothing is waiting.'}</div>`)
 +(flt==='all'?`<div class="caught"><i aria-hidden="true">✓</i><span><b>You're caught up</b><br>Next brief at 07:00 UTC, in <span class="num cdn">--</span>. The globe also shows ${pl(EXTRA.length,'smaller verified change','smaller verified changes')} and ${pl(WAIT.length,'story','stories')} waiting for a third outlet.</span></div>`:'')};
drawBrief();
$('#q').addEventListener('input',e=>{qv=e.target.value.trim().toLowerCase();drawBrief();tickAll()});
$('.flt').addEventListener('click',e=>{const b=e.target.closest('.chip');if(!b)return;flt=b.dataset.f;$$('.flt .chip').forEach(c=>c.setAttribute('aria-pressed',c===b));drawBrief();tickAll()});
/* following */
const drawFollow=()=>{const lim=LIM();$('#fCount').textContent=lim>50?`${fol.length} followed, ${PLN()}`:`${fol.length} of ${lim} on ${PLN()}`;
 $('#follow').innerHTML=(fol.length?fol.map(c=>{const s=S.find(x=>x.cc===c&&x.ver),r=D.rank.find(x=>x.cc===c);return`<div class="row3${c===fNew?' new':''}" data-cc="${c}"><span class="fn">${esc(NM[c])}${RK[c]?` <span class="num" style="color:var(--faint)">#${RK[c]}</span>`:''}</span><span class="num ft" style="font-size:12px;color:var(--faint)">${s?agoTxt(s.t)+' ago':''}</span>${spk(r&&r.spark)}<button class="uf" data-unf="${c}" aria-label="Unfollow ${esc(NM[c])}" title="Unfollow"></button><small>${s?esc(s.h):'No verified change today'}</small></div>`}).join(''):`<div class="empty">You're not following any country. Follow up to ${lim>50?'as many as you like':lim} on ${PLN()}.</div>`)
 +`<div class="chips" style="margin-top:8px">${['SA','RU','JP','MV'].filter(c=>!fol.includes(c)).slice(0,3).map(c=>`<button class="chip" data-add="${c}">+ ${esc(NM[c])}</button>`).join('')}</div>`;fNew=null;drawLock()};
drawFollow();
$('#follow').addEventListener('click',e=>{const b=e.target.closest('[data-add]');if(b){follow(b.dataset.add,b);return}const u=e.target.closest('[data-unf]');if(u)unfollow(u.dataset.unf)});
/* ranking, fixes, collection */
const rkRow=(r,i)=>`<div class="rk"><span class="i num">${i+1}</span><span>${esc(r.place)}</span><span class="v num">${r.n}</span>${spk(r.spark)}<span class="d num ${r.chg>2?'worse':r.chg<-2?'ease':''}">${Math.round(r.chg)>0?'+':''}${Math.round(r.chg)||0}</span></div>`;
$('#rank').innerHTML=D.rank.map(rkRow).join('');
$('#fixes').innerHTML=D.fixes.map(f=>`<div class="fx"><time class="num">${utc(f.t)}, ${D_DM}</time>${esc(f.what)}</div>`).join('')+D.held.map(h=>`<div class="fx"><time>Held for review</time>${esc(h.h)}. ${esc(h.why)}</div>`).join('');
const HL=D.health||{feeds:230,pass:'19 min',api:true,beat:false};$('#hlT').textContent=D_HM;
$('#coll').innerHTML=`<dt>News feeds read</dt><dd class="num">${HL.feeds}</dd><dt>Last full pass</dt><dd class="num">${esc(HL.pass)}</dd><dt>Reports in the last 24 h</dt><dd class="num">${D.events24.toLocaleString('en-US')}</dd><dt>Stories grouped</dt><dd class="num">${D.checked}</dd><dt>API and database</dt>${HL.api?'<dd><span class="dot" aria-hidden="true"></span>OK</dd>':'<dd class="worse"><span class="dot bad" aria-hidden="true"></span>Down</dd>'}<dt>Collector heartbeat</dt>${HL.beat?'<dd><span class="dot" aria-hidden="true"></span>Running</dd>':'<dd class="worse"><span class="dot bad" aria-hidden="true"></span>Missing</dd>'}<dt>Last story</dt><dd class="num ago" data-t="cap">3 min</dd>`;
/* console: switches, a guarded switch, a locked dial, a slider and a scope */
$('#alerts').innerHTML=`<div class="sw"><span>Verified changes in countries I follow<small>3 independent outlets, and above that country's 30-day range</small></span><span class="tgw"><button class="tg" role="switch" aria-checked="true" aria-label="Verified alerts" data-lamp data-on="Verified alerts on. At most 5 a day, never the same event twice." data-off="Verified alerts off. The brief and the globe still update."></button><i class="tgl" aria-hidden="true"></i></span></div><div class="sw"><span>At most <b class="num" id="aLim">5</b> a day<small>Never the same event twice. Pro 20, Pro+ 100</small></span><span class="kscale"><b class="num">5</b><button class="knob" data-pro="Pro raises the limit to 20 a day, Pro+ to 100." aria-label="Daily limit 5, raise it with Pro"></button><span class="num">100</span></span></div><div class="sw"><span>Fast alerts<small>Before a third outlet confirms, so they can be wrong. Lift the cover to switch on</small></span><span class="tgw gd"><span class="guard"><button class="tg" role="switch" aria-checked="false" aria-label="Fast alerts" data-on="Fast alerts on. They come before a third outlet confirms, so each is marked Unconfirmed." data-off="Fast alerts off. Only verified changes reach you."></button><button class="cover" aria-label="Lift the cover" aria-expanded="false"></button></span><i class="tgl amb" aria-hidden="true"></i></span></div><div class="sw"><span>Your own rules<small>Region, topic and outlet count, Pro</small></span><button class="btn sm" data-pro="Setting your own alert rules is part of Pro.">Set rules <span class="lockic"></span></button></div><div class="sw"><span>Quiet hours<small>23:00 to 07:00, Pro</small></span><span class="tgw"><button class="tg" role="switch" aria-checked="false" aria-label="Quiet hours" data-quiet data-pro="Quiet hours are part of Pro." data-on="Quiet hours on. Nothing buzzes from 23:00 to 07:00; you get one summary at 07:00." data-off="Quiet hours off."></button><i class="tgl" aria-hidden="true"></i></span></div><div class="sw col"><span>Hide topics<small>Applies to alerts and the brief</small></span><span class="chips">${['Sanctions','Disaster','Maritime'].map(t=>`<button class="chip" aria-pressed="false" data-topic="${t.toLowerCase()}">${t}</button>`).join('')}</span></div>`;
const lockT=m=>toast(m,{ic:'lock',link:['See plans','#plans'],ms:6500});
$('#wCons').addEventListener('click',e=>{const p=e.target.closest('[data-pro]');
 if(p&&!AU.plan){lockT(p.dataset.pro);shake(p);return}
 if(p&&p.classList.contains('knob')){toast(`Daily limit is ${AU.plan==='plus'?100:20} on ${PLN()}. Turn the dial on the real console to set it lower.`,{ic:'ok'});return}
 if(p&&!p.classList.contains('tg')){toast('Your own rules: pick regions, topics and how many outlets must agree. The editor opens here in the real service.',{ic:'info'});return}
 const cv=e.target.closest('.cover');if(cv){guardT(cv.parentNode);return}
 const t=e.target.closest('[data-topic]');if(t){topicT(t);return}
 const g=e.target.closest('.tg');if(g){const on=g.getAttribute('aria-checked')!=='true';g.setAttribute('aria-checked',on);if(g.hasAttribute('data-lamp')){$('#lpA').classList.toggle('on',on);$('#lpAt').textContent=on?'Alerts on':'Alerts off'}if(g.hasAttribute('data-quiet')){$('#lpQ').classList.toggle('on',on);$('#lpQt').textContent=on?'Quiet hours on':'Quiet hours off'}const m=on?g.dataset.on:g.dataset.off;if(m)toast(m,{ic:on?'ok':'info'});return}
 const r=e.target.closest('#tm button');if(r){const d=+r.dataset.r;if(d>maxDays()){lockT(d===30?'30 days of history is part of Pro.':'90 days of history is part of Pro+.');shake(r);return}if(r.getAttribute('aria-pressed')==='true')return;$('#tm').style.setProperty('--i',r.dataset.n);$$('#tm button').forEach(b=>b.setAttribute('aria-pressed',b===r));setRange(d);toast(d?`The globe now shows ${d} days: ${OLD.length} older ${OLD.length===1?'story':'stories'} came back.`:'Back to today: the globe shows the last 24 hours.',{ic:'ok',link:HK.cabin?['See the globe','#window']:null})}});
const maxDays=()=>AU.plan==='plus'?90:AU.plan==='pro'?30:7;
/* the guard lifts and closes; like a real guarded switch, closing it pushes the switch back to off */
const guardT=gd=>{const up=!gd.classList.contains('up'),cv=gd.querySelector('.cover'),g=gd.querySelector('.tg');gd.classList.toggle('up',up);lidT(gd,up);cv.setAttribute('aria-expanded',up);cv.setAttribute('aria-label',up?'Close the cover':'Lift the cover');
 if(!up&&g.getAttribute('aria-checked')==='true'){g.setAttribute('aria-checked','false');toast('Cover closed, so fast alerts are off. Only verified changes reach you.',{ic:'info'})}};
/* the lid swings about its top hinge. Opening, its free edge only ever rises (a mild perspective, eye level with the switch) and a spring
   snaps it onto its stop just past upright with a small overshoot; closing, it drops shut and bounces once off the base.
   The outside darkens as it turns away from the ceiling lamp, the hollow inside shows past 90 degrees, and its shadow falls above the hinge */
const lidT=(gd,up)=>{const cv=gd.querySelector('.cover');cancelAnimationFrame(gd._raf);const a0=gd._a||0,a1=up?106:0,t0=performance.now(),D=up?360:250;
 const eo=t=>{const c=1.5;t-=1;return t*t*((c+1)*t+c)+1},ei=t=>t<.8?Math.pow(t/.8,3):1-.035*Math.sin((t-.8)/.2*Math.PI);
 const put=a=>{gd._a=a;const r=a*Math.PI/180,inn=a>90;cv.style.transform=`rotateX(${(-a).toFixed(2)}deg)`;cv.classList.toggle('in',inn);
  cv.style.setProperty('--sh',(inn?.3*(1-(a-90)/90):.55*Math.sin(r)).toFixed(3));gd.style.setProperty('--lift',Math.sin(Math.min(Math.max(r,0),Math.PI/2)).toFixed(3))};
 if(RM){put(a1);return}
 const step=now=>{const t=Math.min(1,(now-t0)/D);put(a0+(a1-a0)*(up?eo(t):ei(t)));if(t<1)gd._raf=requestAnimationFrame(step)};gd._raf=requestAnimationFrame(step)};
const OLD=S.filter(s=>!recent(s));
{const days=[];for(let k=6;k>=0;k--){const d=new Date(CAP-k*864e5),key=d.toISOString().slice(0,10);days.push({d,L:S.filter(s=>s.t.slice(0,10)===key)})}const mx=Math.max(1,...days.map(x=>x.L.length));
 $('#tmDays').innerHTML=`<div class="dbar" role="img" aria-label="Stories by day of their latest report: ${days.map(x=>x.d.toLocaleDateString('en-GB',{weekday:'short',timeZone:'UTC'})+' '+x.L.length).join(', ')}">${days.map((x,i)=>`<div title="${esc(x.L.map(s=>s.place).join(', ')||'No stories')}"><span class="num">${x.L.length}</span><i style="height:max(2px,calc(var(--bh,72px) * ${(x.L.length/mx).toFixed(3)}));opacity:${i===6?1:.5}"></i><small>${x.d.toLocaleDateString('en-GB',{weekday:'short',timeZone:'UTC'})}</small></div>`).join('')}</div>`}
const TMN='The globe shows the last 24 hours. 7 days back is free; 30 days is Pro and 90 days is Pro+.';$('#tmNote').textContent=TMN;
const setRange=d=>{rng=d;const from=new Date(+CAP-(d-1)*864e5).toLocaleDateString('en-GB',{day:'numeric',month:'long',timeZone:'UTC'}),span=d?`${from.replace(new RegExp(' '+D_MON+'$'),'')} to ${D_DML}`:'';$('#tmNote').innerHTML=d?`The globe shows ${span}: ${pl(OLD.length,'older story','older stories')} came back (${OLD.map(s=>esc(s.place)).join(', ')}).`:TMN;$('#tmR').textContent=d?`Globe shows ${d} days`:'Globe shows today';$('#dateL').textContent=d?span:CAP.toLocaleDateString('en-GB',{day:'numeric',month:'long',timeZone:'UTC'});$('#hudW').textContent=d?`Last ${d} days`:'Today';window.dispatchEvent(new Event('wwp-range'))};
{const s=BRIEF[0],o=s.outlets[0];$('#nPrev').innerHTML=`<div class="h"><span>WeWantPeace</span><span>now</span></div><b>${esc(s.place)}: verified by ${s.n} outlets</b><br>${esc(s.h)}<br><a href="${esc(o.u)}" rel="noopener" style="color:var(--dim);display:inline-block;padding:6px 0">Open the first report, ${esc(o.n)}</a>`}
{const RS2=S.map((s,i)=>i).filter(i=>recent(S[i]));$('#radar').insertAdjacentHTML('beforeend',RS2.map(i=>{const s=S[i],d=new Date(s.t),a=(d.getUTCHours()+d.getUTCMinutes()/60)*15,r=.86-.66*Math.min(s.n,20)/20,x=50+Math.sin(a*Math.PI/180)*r*50,y=50-Math.cos(a*Math.PI/180)*r*50,z=s.ver?5+Math.min(s.n,20)/4:7;return`<i class="blip ${s.ver?(s.dir==='worse'?'w':s.dir==='ease'?'e':''):'u'}" data-a="${a.toFixed(1)}" style="left:${x.toFixed(1)}%;top:${y.toFixed(1)}%;width:${z.toFixed(1)}px;height:${z.toFixed(1)}px"></i>`}).join(''));
 const L=S.reduce((a,b)=>new Date(b.t)>new Date(a.t)?b:a),lo=L.outlets[L.outlets.length-1];$('#ltR').innerHTML=`<span class="lp">${esc(L.place)}</span><span class="lo">${esc(lo.n)} · <span class="num">${utc(lo.t)}</span></span>`}
const blips=$$('.blip');
/* shelf */
let wN=1;$('#addW').onclick=e=>{if(!AU.plan){lockT('Free includes one widget, and it is already on your desktop. Pro adds more and lets you pick their countries.');shake(e.currentTarget);return}wN++;const c=fol[wN%Math.max(1,fol.length)]||'IR';toast(`Widget ${wN} added. It follows ${NM[c]}; change it from the widget itself.`,{ic:'ok'});pulse($('#dvLap'))};
/* the share card is the production link preview (frontend/lib/server/og-card.tsx), rendered for each story */
let shI=0;const drawShare=s=>{shI=S.indexOf(s);$('#scard').innerHTML=`<img src="${WWPH.og(s)}" width="1200" height="630" alt="Link preview: ${esc(s.h)}, ${s.n} sources" loading="lazy">`};drawShare(BRIEF[0]);
/* plans: one table; the period switch slides and the prices roll */
let bill='m';
const PER={m:()=>'Billed monthly. Cancel any time.',y:v=>`About $${v} a month, 25% less than monthly`,l:()=>'One payment, no renewals'};
/* the same note, short enough for a phone's 100px plan column */
const PERS={m:()=>'Cancel any time',y:v=>`About $${v} a month`,l:()=>'No renewals'};
const rollTo=(el,txt)=>{const cur=el.querySelector('span:not(.out)');if(cur&&cur.textContent===txt)return;if(RM||!cur){el.innerHTML='';const n=document.createElement('span');n.textContent=txt;el.append(n);return}const n=document.createElement('span');n.textContent=txt;n.className='in0';el.append(n);cur.classList.add('out');void n.offsetWidth;n.className='';setTimeout(()=>cur.remove(),300)};
const knob=()=>{const k=$('.bill'),b=k.querySelector('[aria-pressed=true]');if(!b||!b.offsetWidth)return;k.style.setProperty('--kx',b.offsetLeft+'px');k.style.setProperty('--kw',b.offsetWidth+'px')};
const drawPrice=()=>{$$('[data-pk]').forEach(e=>{const [m,y,l]=e.dataset.pk.split('|');rollTo(e,'$'+(bill==='m'?m:bill==='y'?y:l))});$$('.pu').forEach(e=>e.textContent=bill==='m'?'a month':bill==='y'?'a year':'once');$$('[data-per]').forEach(e=>e.innerHTML=L2(PER[bill](e.dataset.per),PERS[bill](e.dataset.per)));
 const life=bill==='l';$('#proCta').innerHTML=AU.plan==='pro'?'Your plan':AU.plan==='plus'?L2('Switch to Pro','Switch'):life?L2('Buy Pro for life','Buy for life'):L2('Start 7-day free trial','Try 7 days free');$('#plusCta').innerHTML=AU.plan==='plus'?'Your plan':AU.plan==='pro'?L2('Upgrade to Pro+','Upgrade'):life?L2('Buy Pro+ for life','Buy for life'):'Choose Pro+';$('#proTag').hidden=life||!!AU.plan;knob()};drawPrice();
$('.bill').addEventListener('click',e=>{const b=e.target.closest('button');if(!b)return;bill=b.dataset.b;$$('.bill button').forEach(x=>x.setAttribute('aria-pressed',x===b));drawPrice()});
/* account: restore and cancel work the same on the web and in the app */
$('#ovPlans').addEventListener('click',e=>{const b=e.target.closest('[data-acct]');if(b){const k=b.dataset.acct;if(k==='restore')restore(b);else manage();return}
 const c=e.target.closest('#proCta,#plusCta');if(c&&AU.user){e.preventDefault();buy(c.id==='proCta'?'pro':'plus')}});
/* which key is lit */
let view='window',paperOn=false;
const markKeys=()=>{const h=location.hash.slice(1);$$('.rail .key,.tabs .key').forEach(a=>{const v=a.dataset.v;a.toggleAttribute('aria-current',h==='plans'?v==='plans':h==='method'?v==='method':paperOn?v==='list':HK.cabin&&v===view)})};
/* overlays, shared by every mode */
const ovRoute=()=>{const h=location.hash.slice(1);$('#ovPlans').classList.toggle('on',h==='plans');$('#ovMethod').classList.toggle('on',h==='method');if(h==='plans')requestAnimationFrame(knob);markKeys()};addEventListener('hashchange',ovRoute);
/* account state */
const markSigned=()=>{const u=AU.user;$$('[data-out]').forEach(e=>e.hidden=!!u);$('#accBtn').hidden=!u;if(u)$('#accI').textContent=(u.email||'Y')[0].toUpperCase();const fc=$('#freeCta');if(u){fc.removeAttribute('href');fc.setAttribute('aria-disabled','true');fc.textContent='Your plan'}else{fc.href='#signup';fc.removeAttribute('aria-disabled');fc.innerHTML=L2('Create a free account','Sign up free')}$('#proCta').href=$('#plusCta').href=u?'#plans':'#signup';HK.planUI&&HK.planUI()};
/* the paper: today's brief, printed, unfolded in place */
const paperHTML=()=>{const PB=BRIEF.filter(s=>!hid.has(s.topic)),lead=PB[0],rest=PB.slice(1),side=rest.slice(0,1),low=rest.slice(1,4);
 const ord=s=>[...s.outlets].sort((a,b)=>new Date(a.t)-new Date(b.t));
 const where=s=>(s.region===s.place?s.place:s.region).replace(/ region$/,'');
 const meta=i=>{const s=S[i];return`<p class="nmeta"><span><b>${s.ver?'Verified':'Unconfirmed'}</b> by <span class="num">${s.n}</span> ${s.n===1?'outlet':'outlets'}</span><span class="nsv">${sevH(i)}${esc(SVW[SEV[i].l])}${s.ver?'':', provisional'}: ${esc(SEV[i].r)}</span>${s.dir==='worse'?'<span class="ndir">Getting worse</span>':s.dir==='ease'?'<span class="ndir">Easing</span>':''}</p>`};
 const fig=(s,cls)=>`<figure class="nph ${cls}"><div class="nphf"><img src="${esc(WWPH.ph(s))}" alt="Satellite view around ${esc(where(s))}, with a ring on the place of the first report" loading="lazy" decoding="async"></div><figcaption>${esc(where(s))} from orbit. The ring marks where the first report placed it. <span class="ncr">NASA Blue Marble</span></figcaption></figure>`;
 const dl=s=>`<span class="ndl">${esc(where(s))}, <span class="nd">${D_US}</span></span>`;
 const L=(s,i)=>{const o=ord(s),f=o[0],l=o[o.length-1],V=SEV[i];
  return`<article class="pst c-lead" data-i="${i}" tabindex="0"><p class="nkick">${esc(s.place)}</p><h2>${esc(s.h)}</h2><p class="ndeck">${esc(s.why)}</p><p class="nby">Compiled from <span class="num">${s.n}</span> independent outlets</p>${fig(s,'big')}
<div class="ncols"><p>${dl(s)} ${esc(f.n)} was first to report it, at ${utc(f.t)}. Since then <span class="num">${s.n}</span> independent outlets have reported it${l&&l!==f?`; the latest was ${esc(l.n)}, at ${utc(l.t)}`:''}.</p><p>We rate it ${SVW[V.l].toLowerCase()}, level <span class="num">${V.l}</span> of <span class="num">4</span>: ${esc(V.r)}.${s.dir==='worse'?" It is getting worse against the country's 30-day range.":s.dir==='ease'?" It is easing against the country's 30-day range.":" It sits inside the country's usual 30-day range."}</p>${meta(i)}<div class="nwho"><h5>Who reported it, in order</h5><ol>${o.slice(0,6).map(x=>`<li><span>${esc(x.n)}</span><i></i><span class="num">${utc(x.t).replace(' UTC','')}</span></li>`).join('')}</ol><p>Times in UTC, and <span class="num">${s.n-Math.min(6,o.length)}</span> more outlets.</p></div><p class="njump">All ${s.n} sources, each with its link: on the globe, ${esc(where(s))}.</p></div></article>`};
 const st=(s,cls,withFig)=>{const i=S.indexOf(s),f=ord(s)[0];return`<article class="pst ${cls}" data-i="${i}" tabindex="0">${withFig?fig(s,''):''}<p class="nkick">${esc(s.place)}</p><h3>${esc(s.h)}</h3><p class="nbody">${dl(s)} ${esc(s.why)}</p><p class="nfirst">First reported by ${esc(f.n)}, ${utc(f.t)}.</p>${meta(i)}</article>`};
 const US=CAP.toLocaleDateString('en-US',{weekday:'long',month:'long',day:'numeric',year:'numeric',timeZone:'UTC'});
 const tc={};PB.forEach(s=>tc[s.topic]=(tc[s.topic]||0)+1);
 const idx=Object.entries(tc).sort((a,b)=>b[1]-a[1]).map(([t,n])=>`<span>${esc(t[0].toUpperCase()+t.slice(1))} <span class="num">${n}</span></span>`).join('');
 const chg=r=>{const c=Math.round(r.chg)||0;return c>0?`<span class="up">&#9650; ${c}</span>`:c<0?`&#9660; ${-c}`:'0'};
 return`<header class="nhead"><div class="near l"><p>"Only what three outlets confirm."</p></div><h1 class="nname">WeWantPeace</h1><div class="near r"><p><b class="num">${PB.length}</b> verified changes</p><p><span class="num">${D.checked}</span> stories checked</p></div></header>
<div class="nfolio"><span>${US}</span><span>Edition of <span class="num">21:20</span> UTC</span><span>Free, no ads</span></div>
<div class="nidx"><div class="idx"><b>In this edition</b>${idx}</div><input class="pq" type="search" placeholder="Search this edition" aria-label="Search this edition" autocomplete="off"></div>
<div class="ng"><section class="c-news"><h4>The brief</h4>${PB.map(s=>`<div class="pst wn" data-i="${S.indexOf(s)}" tabindex="0"><p><b>${esc(s.place)}.</b> ${esc(s.h)}. <span class="num">${s.n}</span> outlets agree.</p></div>`).join('')}<p class="wnf">${pl(PB.length,'change','changes')}, about ${Math.max(1,Math.round(PB.length*.8))} minutes to read.</p><h4 class="h2nd">Waiting for a third outlet</h4>${WAIT.map(s=>`<div class="nwt"><b>${esc(s.place)}.</b> ${esc(s.h)}. <span class="num">${s.n}</span> of 3 outlets so far.</div>`).join('')||'<div class="nwt">Nothing is waiting.</div>'}<h4 class="h2nd">Also verified today</h4>${EXTRA.map(s=>`<div class="nwt"><b>${esc(s.place)}.</b> ${esc(s.h)}. <span class="num">${s.n}</span> outlets.</div>`).join('')||'<div class="nwt">Nothing else today.</div>'}</section>
${lead?L(lead,S.indexOf(lead)):''}<div class="c-side">${side.map(s=>st(s,'nside',true)).join('')}<section class="nbox"><h4>Your countries</h4>${fol.length?fol.map(c=>{const s=S.find(x=>x.cc===c&&x.ver&&recent(x));return`<div class="nwt"><b>${esc(NM[c])}.</b> ${s?esc(s.h):'No verified change today.'}</div>`}).join(''):'<div class="nwt">You follow no country yet.</div>'}</section></div>
${low.map((s,k)=>st(s,'c-b'+(k+1),false)).join('')}<p class="pnone" hidden></p></div>
<div class="nband"><section class="ncorr"><h4>Corrections</h4><div class="nfxs">${D.fixes.map(f=>`<div class="nfx"><time class="num">${utc(f.t)}, ${D_US}</time>${esc(f.what)}</div>`).join('')}</div></section>
<section><h4>Most verified, last 7 days</h4><table class="ntab"><thead><tr><th scope="col"><span class="sr">Rank</span></th><th scope="col">Country</th><th scope="col">Outlets</th><th scope="col">Week</th></tr></thead><tbody>${D.rank.slice(0,6).map((r,k)=>`<tr><td>${k+1}</td><td>${esc(r.place)}</td><td>${r.n}</td><td>${chg(r)}</td></tr>`).join('')}</tbody></table></section></div>
<footer class="nfoot"><span><b>You're caught up.</b> Next edition at 07:00 UTC, in <span class="num cdn">${cdTxt()}</span>.</span><span class="npg">Page A1</span><a class="btn sm" href="#method">How we count</a></footer>`};
const paperEv=(root,inList)=>{root.addEventListener('input',e=>{if(!e.target.matches('.pq'))return;const raw=e.target.value.trim(),q=raw.toLowerCase();let n=0;root.querySelectorAll('.pst').forEach(a=>{const s=S[+a.dataset.i],ok=!q||[s.place,s.region,s.h,s.why,s.topic].join(' ').toLowerCase().includes(q);a.hidden=!ok;n+=ok});const pn=root.querySelector('.pnone');pn.hidden=n>0;pn.textContent=`Nothing in this edition matches ${raw}. Try a country or a topic such as sanctions.`});
 const go=a=>{const i=+a.dataset.i;if(inList){const n=a.querySelector('.ol');if(n){n.remove();return}a.insertAdjacentHTML('beforeend',`<div class="ol">${S[i].outlets.map(o=>`<a href="${esc(o.u)}" rel="noopener" target="_blank"><span>${esc(o.n)}</span><span class="num">${utc(o.t)}</span></a>`).join('')}</div>`)}else{const k=()=>setTimeout(()=>HK.openCard&&HK.openCard(i),700);if(paperOn&&!RM)HK.afterFold=k;else k();location.hash='window'}};
 root.addEventListener('click',e=>{if(e.target.closest('a,input'))return;const a=e.target.closest('.pst');if(a)go(a)});
 root.addEventListener('keydown',e=>{if(e.key==='Enter'&&e.target.matches('.pst'))go(e.target)})};
paperEv($('#ppr'),false);
const mkFlap=(F,pr,c)=>{const fl=document.createElement('div');fl.className='flap '+c;fl.setAttribute('aria-hidden','true');const fc=document.createElement('div');fc.className='fc';const cl=pr.cloneNode(true);cl.removeAttribute('id');cl.querySelectorAll('[id]').forEach(x=>x.removeAttribute('id'));cl.querySelectorAll('img').forEach(x=>x.loading='eager');fc.append(cl);fl.append(fc);F.append(fl);cl.scrollTop=pr.scrollTop;return fl};
const openPaper=()=>{const P=$('#paper'),F=$('#pfr'),pr=$('#ppr');HK.closeCard&&HK.closeCard();pr.innerHTML=paperHTML();pr.scrollTop=0;paperOn=true;document.body.classList.add('reading');markKeys();P.classList.add('on');
 clearTimeout(F._t1);clearTimeout(F._t2);clearTimeout(F._t3);clearTimeout(F._t4);F.querySelectorAll('.flap').forEach(x=>x.remove());if(RM){F.className='pfr flat';return}
 // the paper slides up from below the screen folded in four: the right half swings out from behind, then the bottom half, then it settles
 const mk=c=>mkFlap(F,pr,c);
 mk('fr');mk('fb');F.className='pfr q0';void F.offsetWidth;
 requestAnimationFrame(()=>{F.classList.add('q1');
  F._t1=setTimeout(()=>F.classList.add('q2'),300);
  F._t2=setTimeout(()=>F.classList.add('q3'),300+330);
  F._t3=setTimeout(()=>{F.querySelectorAll('.flap').forEach(x=>x.remove());F.className='pfr flat settle'},300+330+360);
  F._t4=setTimeout(()=>F.classList.remove('settle'),300+330+360+900)})};
$('#ppr').addEventListener('scroll',()=>{const F=$('#pfr');F.classList.add('rd');clearTimeout(F._rd);F._rd=setTimeout(()=>F.classList.remove('rd'),1800)},{passive:true});
const closePaper=()=>{if(!paperOn)return;paperOn=false;document.body.classList.remove('reading');$('#paper').classList.remove('on');markKeys()};
/* leaving the paper: it folds back up the way it opened (bottom half, then right half) and slides back down past the bottom edge it came from, then the camera moves on */
const foldPaper=cb=>{const P=$('#paper'),F=$('#pfr'),pr=$('#ppr');paperOn=false;markKeys();P.classList.add('closing');
 clearTimeout(F._t1);clearTimeout(F._t2);clearTimeout(F._t3);clearTimeout(F._t4);F.querySelectorAll('.flap').forEach(x=>x.remove());
 const end=()=>{F.querySelectorAll('.flap').forEach(x=>x.remove());P.classList.remove('on','closing');document.body.classList.remove('reading');F.className='pfr q0';markKeys();cb&&cb()};
 if(RM){end();return}
 F.className='pfr q3 rv';mkFlap(F,pr,'fr');mkFlap(F,pr,'fb');void F.offsetWidth;
 requestAnimationFrame(()=>{F.className='pfr q2 rv';
  F._t1=setTimeout(()=>F.className='pfr q1 rv',240);
  F._t2=setTimeout(()=>F.className='pfr q0 rv',240+220);
  F._t3=setTimeout(end,240+220+300)})};
/* where the paper was opened from, so back returns there */
let lastHash=null,papFrom='window',papBack=false;addEventListener('hashchange',e=>{lastHash=new URL(e.oldURL).hash});
const PBACK={window:'Back to the globe',board:'Back to the board',console:'Back to the console',shelf:'Back to the shelf',home:'Back'};
const paperBack=()=>{location.hash=papFrom};
$('#pBack').addEventListener('click',e=>{e.preventDefault();if(paperOn)paperBack()});
/* sign up and log in, on the access terminal */
const STEPS={signup:['Account','Profile','Countries','Alerts'],login:['Account']};
const CTY=['UA','IR','RU','SA','JP','MV','CO','BF'];
/* the real service, when this page runs inside the app (/v2); without it the console plays the demo */
const API=()=>window.WWP_API||null;
const NICK=/^[\uAC00-\uD7A3a-zA-Z0-9_]{2,20}$/,MINAGE=14,YR=new Date().getFullYear();
const AERR={auth:'Log in first.',profile:'Finish your account first.',taken:'That one is taken or not allowed. Try another.',password:'That email and password do not match. Check both, or reset your password.',weak:'Use 8 or more characters.',browser:'Google sign-in does not work in this in-app browser. Open the page in Chrome or Safari, or use email.',network:'No connection. Check it and try again.',server:'Something went wrong on our side. Try again in a minute.',invalid:'Check the details and try again.',age:`You need to be ${MINAGE} or older to create an account.`,consent:'Agree to the Terms and the Privacy Policy to continue.',limit:'That is the limit on your plan.',notfound:'We could not find that.',cancelled:''};
const aErr=r=>r&&AERR[r.code]!=null?AERR[r.code]:AERR.server;
const applySess=d=>{AU.sess=d;AU.need=!!(d.user&&d.needsProfile);AU.user=d.user&&!d.needsProfile?{email:d.user.email||d.user.nickname||'',nick:d.user.nickname}:null;AU.plan=d.plan||null;AU.cycle=d.cycle||'m';AU.cancel=d.ends?1:0;AU.mkt=!!d.marketing;if(AU.user)fol=d.follows.slice();planUI();markSigned();drawFollow()};
const afterSign=d=>{applySess(d);if(d.needsProfile){AU.mode='signup';AU.step=1}else{AU.mode='login';AU.step='done'}drawAuth()};
const stg=()=>$('#tStage');
const authStart=m=>{if(AU.mode!==m||AU.step==='done'){AU.mode=m;AU.step=0}drawAuth()};
const busy=(b,t)=>{b.disabled=true;b.innerHTML=`<span class="spin" aria-hidden="true"></span>${t}`};
const drawAuth=(boot=true)=>{clearInterval(AU.timer);const m=AU.mode,st=AU.step,L=STEPS[m],me=AU.user&&st===0,si=st==='reset'||st==='sent'?0:st;
 $('#tMode').textContent=me?'Signed in':st==='reset'||st==='sent'?'Reset your password':m==='signup'?'Create your account':'Log in';
 $('#tSteps').innerHTML=L.map((n,k)=>`<li class="${me||st==='done'||k<si?'dn':k===si?'on':''}"><i>${k+1}</i>${n}</li>`).join('');
 let h='';
 if(me)h=`<h3>You're signed in</h3><p>as <b>${esc(AU.user.email)}</b>. Your countries and alerts follow you to every device.</p><div class="tact"><button class="tlink" data-logout>Log out</button><a class="tbtn solid" href="#window">Back to the cabin</a></div>`;
 else if(st===0)h=`<h3>${m==='signup'?'Create your free account':'Welcome back'}</h3><p>${m==='signup'?'Today\'s brief, every source, 2 countries and 5 alerts a day, free. No card.':'Log in to get your countries and alerts back.'}</p><div class="sso"><button class="tbtn" data-sso="Apple">Continue with Apple</button><button class="tbtn" data-sso="Google">Continue with Google</button></div><div class="or">or with email</div><form class="fld2" id="tForm" novalidate><div class="fi"><label for="tEmail">Email</label><input id="tEmail" type="email" inputmode="email" placeholder="you@example.com" autocomplete="email" spellcheck="false" value="${esc(AU.email)}"></div><div class="fi"><label for="tPw">Password${m==='signup'?'<small>8 or more characters</small>':''}</label><span class="pw"><input id="tPw" type="password" autocomplete="${m==='signup'?'new-password':'current-password'}" spellcheck="false"><button type="button" class="pwv" data-pwv aria-pressed="false" aria-label="Show password">Show</button></span></div><button class="tbtn solid" type="submit">${m==='signup'?'Create account':'Log in'}</button></form><div class="err" id="tErr" role="alert"></div><div class="tfoot">${m==='signup'?'<span>Already have an account? <a href="#login">Log in</a></span>':'<span>New here? <a href="#signup">Create an account</a></span><button type="button" class="tlink" data-forgot>Forgot your password?</button>'}</div>${m==='signup'?'<p class="legal">Next you pick a nickname and agree to the Terms and the Privacy Policy. We never sell your data.</p>':''}`;
 else if(st===1)h=`<h3>Choose how you appear</h3><p>Your nickname shows only on what you add, like a source or a correction. You need to be ${MINAGE} or older.</p><form class="prof" id="tProf" novalidate><div class="fi"><label for="tNick">Nickname</label><input id="tNick" autocomplete="nickname" maxlength="20" spellcheck="false" autocapitalize="off" value="${esc(AU.nick||'')}" aria-describedby="tNickS"><span class="nks" id="tNickS" aria-live="polite">2 to 20 letters, numbers or _</span></div><div class="fi"><label for="tYear">Birth year</label><input id="tYear" inputmode="numeric" autocomplete="bday-year" maxlength="4" placeholder="1990" value="${AU.year||''}"></div><fieldset class="agr"><legend class="sr">Agreements</legend><label class="ck all"><input type="checkbox" data-all><b>Agree to all</b></label><label class="ck"><input type="checkbox" data-agr="terms"><span>The <a href="/terms" target="_blank" rel="noopener">Terms of Service</a><em class="rq">Required</em></span></label><label class="ck"><input type="checkbox" data-agr="privacy"><span>The <a href="/privacy" target="_blank" rel="noopener">Privacy Policy</a><em class="rq">Required</em></span></label><label class="ck"><input type="checkbox" data-agr="mkt"${AU.mkt?' checked':''}><span>The weekly brief and news by email<em>Optional</em></span></label></fieldset><div class="err" id="tErr" role="alert"></div><div class="tact"><button type="button" class="tlink" data-back>Back</button><button class="tbtn solid" type="submit">Continue</button></div></form>`;
 else if(st===2)h=`<h3>Pick&nbsp;up&nbsp;to&nbsp;2 countries to follow</h3><p>You hear about a verified change there, at most 5 times a day. Change them any time.</p><div class="cty">${CTY.map(c=>{const s=S.find(x=>x.cc===c&&recent(x));return`<button aria-pressed="${AU.sel.includes(c)}" data-cc="${c}">${esc(NM[c])}<small>${s?s.ver?`<span class="num">${s.n}</span> outlets today`:'<span class="lbl-l">Unconfirmed today</span><span class="lbl-s">Unconfirmed</span>':'Quiet today'}</small></button>`}).join('')}</div><div class="err" id="tErr" role="alert"></div><div class="tact"><button class="tlink" data-skip>Skip for now</button><button class="tbtn solid" data-next>Continue</button></div>`;
 else if(st===3)h=`<h3>How should we reach you?</h3><p>Alerts come through the app or the browser. You can change all of this on the console.</p><div class="sw"><span>Verified changes in my countries<small>3 independent outlets, at most 5 a day</small></span><button class="tg" role="switch" aria-checked="true" aria-label="Verified changes" data-k="ver"></button></div><div class="sw"><span>Weekly brief by email<small>Sundays. Stop it from any email</small></span><button class="tg" role="switch" aria-checked="${!!AU.mkt}" aria-label="Weekly email" data-k="wk"></button></div><div class="sw"><span>Fast alerts<small>Before a third outlet confirms, so they can be wrong</small></span><button class="tg" role="switch" aria-checked="false" aria-label="Fast alerts" data-k="fast"></button></div><div class="tact"><button class="tlink" data-back>Back</button><button class="tbtn solid" data-done>Enter the cabin</button></div>`;
 else if(st==='reset')h=`<h3>Reset your password</h3><p>Enter the email you log in with. We send a link to set a new password; it works for one hour.</p><form class="fld" id="tReset" novalidate><input id="tEmail" type="email" inputmode="email" placeholder="you@example.com" autocomplete="email" aria-label="Email address" spellcheck="false" value="${esc(AU.email)}"><button class="tbtn solid" type="submit">Send the link</button></form><div class="err" id="tErr" role="alert"></div><div class="tfoot"><button type="button" class="tlink" data-back>Back to log in</button></div>`;
 else if(st==='sent')h=`<h3>Check your email</h3><p>If an account uses <b>${esc(AU.email)}</b>, a link to set a new password is on its way. It can take a minute; look in spam too.</p><div class="tact"><button type="button" class="tlink" data-forgot>Send it again</button><button type="button" class="tbtn solid" data-back>Back to log in</button></div>`;
 else h=`<div class="grant"><span class="gk" aria-hidden="true"></span><h3>${m==='signup'?'Welcome aboard':'Welcome back'}</h3><p>${m==='signup'?'Your account is ready. Opening the cabin; a short tour starts at the window.':'Opening the cabin.'}</p><div class="gbar"><i></i></div></div>`;
 const g=stg();g.innerHTML=h;if(boot&&!RM){g.classList.remove('boot');void g.offsetWidth;g.classList.add('boot')}
 if(st==='done'){const run=++AU.run;requestAnimationFrame(()=>requestAnimationFrame(()=>{const b=g.querySelector('.gbar');b&&b.classList.add('go')}));setTimeout(()=>{if(run===AU.run)finishAuth()},1150)}
 focusAuth()};
const focusAuth=()=>{if(!(HK.still?HK.still():$('#tab').classList.contains('on')))return;const f=stg().querySelector('#tEmail,#tNick');if(f&&matchMedia('(pointer:fine)').matches)setTimeout(()=>f.focus({preventScroll:true}),120)};
const wA=$('#wAuth');
/* THE TABLET YOU HOLD. Laid out for the screen each time it comes up. Its parts are drawn in screen space, so the lamp stays up and to the
   left on every bumper, key and screw, and the two gloved hands are mirror images in shape only. Hands show when there is room for them. */
const TB={el:$('#tab'),hold:$('#tHold'),sc:$('#tSc'),dev:$('#tDev'),gl:$('#tGlass'),deco:$('#tDeco'),hl:$('#hL'),hr:$('#hR'),key:''};TB.gl.append(wA);
const tRnd=k=>{let q=k;return()=>(q=q*16807%2147483647)/2147483647},f1=v=>Math.round(v*10)/10,pt=p=>f1(p[0])+','+f1(p[1]);
/* smooth curves through points (Catmull-Rom), closed or open */
const crv=P=>{const n=P.length;let d='M'+pt(P[0]);for(let i=0;i<n;i++){const a=P[(i-1+n)%n],b=P[i],c=P[(i+1)%n],e=P[(i+2)%n];d+=`C${pt([b[0]+(c[0]-a[0])/6,b[1]+(c[1]-a[1])/6])} ${pt([c[0]-(e[0]-b[0])/6,c[1]-(e[1]-b[1])/6])} ${pt(c)}`}return d+'Z'};
const opn=P=>{const n=P.length;let d='M'+pt(P[0]);for(let i=0;i<n-1;i++){const a=P[Math.max(i-1,0)],b=P[i],c=P[i+1],e=P[Math.min(i+2,n-1)];d+=`C${pt([b[0]+(c[0]-a[0])/6,b[1]+(c[1]-a[1])/6])} ${pt([c[0]-(e[0]-b[0])/6,c[1]-(e[1]-b[1])/6])} ${pt(c)}`}return d};
/* a rubber corner bumper: wraps the corner, one arm along each edge, stops short of the glass */
const tBump=(W,H,g,sx,sy)=>{const X=v=>f1(sx>0?v:W-v),Y=v=>f1(sy>0?v:H-v),ty=sy>0?g.it:g.ib,R=g.r+g.o,sw=sx*sy>0?1:0,{o,L,ia,r}=g;
 return`M${X(-o)},${Y(L)}L${X(-o)},${Y(r)}A${R},${R} 0 0 ${sw} ${X(r)},${Y(-o)}L${X(L)},${Y(-o)}Q${X(L+4)},${Y(-o)} ${X(L+3)},${Y(4)}L${X(L-1)},${Y(ty-3)}Q${X(L-2)},${Y(ty)} ${X(L-6)},${Y(ty)}L${X(ia+10)},${Y(ty)}Q${X(ia)},${Y(ty)} ${X(ia)},${Y(ty+10)}L${X(ia)},${Y(L-6)}Q${X(ia)},${Y(L-2)} ${X(ia-3)},${Y(L-1)}L${X(4)},${Y(L+3)}Q${X(-o)},${Y(L+4)} ${X(-o)},${Y(L)}Z`};
const tLabel=()=>{const R=tRnd(23);let b='',x=7;while(x<86){const w=R()<.5?1:R()<.7?2:3;b+=`<rect x="${x}" y="4.5" width="${w}" height="13"/>`;x+=w+(R()<.5?1:2)}
 return'data:image/svg+xml,'+encodeURIComponent(`<svg xmlns="http://www.w3.org/2000/svg" width="152" height="24"><defs><radialGradient id="g" r=".8"><stop offset=".55" stop-color="#e8e5db"/><stop offset="1" stop-color="#cbc6b6"/></radialGradient></defs><rect width="152" height="24" rx="1.5" fill="url(#g)"/><g fill="#1c1e21">${b}</g><text x="7" y="22" font-family="monospace" font-size="3.6" fill="#3a3c3f">4 0 5 1 1 7 7 0 2</text><text x="93" y="10" font-family="Arial,sans-serif" font-weight="700" font-size="6.3" fill="#202225">CABIN TAB 02</text><text x="93" y="17.6" font-family="monospace" font-size="5.2" fill="#3a3c3f">S/N 0451-1770</text></svg>`)};
const tDeco=(W,H,g,m,big)=>{const R=tRnd(7),sr=m?3.4:5.6;let s=`<defs><radialGradient id="tdB" cx=".3" cy=".26" r=".95"><stop offset="0" stop-color="#2e3236"/><stop offset=".55" stop-color="#17191c"/><stop offset="1" stop-color="#0e1012"/></radialGradient>
<radialGradient id="tdS" cx=".36" cy=".32" r=".8"><stop offset="0" stop-color="#c3c8ce"/><stop offset=".45" stop-color="#7c838b"/><stop offset="1" stop-color="#30353a"/></radialGradient>
<radialGradient id="tdL" cx=".4" cy=".38" r=".7"><stop offset="0" stop-color="#3d3466"/><stop offset=".6" stop-color="#121022"/><stop offset="1" stop-color="#050508"/></radialGradient>
<linearGradient id="tdK" x2="0" y2="1"><stop offset="0" stop-color="#2c2f34"/><stop offset="1" stop-color="#15171a"/></linearGradient>
<linearGradient id="tdM" x2="1" y2="1"><stop offset="0" stop-color="#e3e6ea"/><stop offset=".5" stop-color="#8b9198"/><stop offset="1" stop-color="#3b4046"/></linearGradient>
<pattern id="tdR" width="5" height="5" patternUnits="userSpaceOnUse" patternTransform="rotate(45)"><rect width="5" height="2" fill="rgba(0,0,0,.34)"/><rect y="2" width="5" height=".7" fill="rgba(255,255,255,.05)"/></pattern>
<filter id="tdF" x="-20%" y="-20%" width="140%" height="140%"><feGaussianBlur stdDeviation="${m?1.4:2.4}"/></filter></defs>`;
 const base={'1,1':180,'-1,1':270,'-1,-1':0,'1,-1':90};
 for(const[sx,sy]of[[1,1],[-1,1],[1,-1],[-1,-1]]){const d=tBump(W,H,g,sx,sy);
  /* contact shadow on the housing, a lit rim on the upper left, a dark rim on the lower right, the molded rubber, its grip ribs */
  s+=`<path d="${d}" fill="#000" opacity=".6" filter="url(#tdF)" transform="translate(1.5,2.5)"/><path d="${d}" fill="rgba(255,255,255,.17)" transform="translate(-.8,-.8)"/><path d="${d}" fill="#050607" transform="translate(.6,1)"/><path d="${d}" fill="url(#tdB)"/><path d="${d}" fill="url(#tdR)" opacity=".7"/>`;
  const cx=f1(sx>0?g.sc:W-g.sc),cy=f1(sy>0?g.sc:H-g.sc),a=Math.round(R()*90);
  s+=`<circle cx="${cx}" cy="${cy}" r="${sr+1.6}" fill="#07080a"/><circle cx="${cx}" cy="${cy}" r="${sr}" fill="url(#tdS)"/><path d="M${-sr*.62},0H${sr*.62}M0,${-sr*.62}V${sr*.62}" transform="translate(${cx},${cy}) rotate(${a})" stroke="#16191c" stroke-width="${m?1:1.5}" stroke-linecap="round"/><path d="M${f1(-sr*.85)},${f1(-sr*.3)}A${sr*.9},${sr*.9} 0 0 1 ${f1(-sr*.25)},${f1(-sr*.85)}" transform="translate(${cx},${cy}) rotate(${a+40})" stroke="rgba(255,255,255,.4)" stroke-width=".7" fill="none"/>`;
  /* scuffs where the rubber has been knocked: lighter, along the outer corner; the bottom corners take more */
  const ox=sx>0?g.r:W-g.r,oy=sy>0?g.r:H-g.r,n=sy<0?7:3;for(let i=0;i<n;i++){const t=(base[sx+','+sy]+8+R()*74)*Math.PI/180,t2=t+(3+R()*8)*Math.PI/180,rr=g.r+g.o-1.6-R()*3.2;
   s+=`<path d="M${f1(ox+rr*Math.cos(t))},${f1(oy+rr*Math.sin(t))}A${f1(rr)},${f1(rr)} 0 0 1 ${f1(ox+rr*Math.cos(t2))},${f1(oy+rr*Math.sin(t2))}" stroke="rgba(196,202,208,${(.1+R()*.12).toFixed(2)})" stroke-width="${(m?.8:1)+R()*1.4}" stroke-linecap="round" fill="none"/>`}}
 /* top bezel: front camera, light sensor, charge light */
 const cy0=f1(g.bt/2),cl=m?4.2:6.4;
 s+=`<circle cx="${W/2}" cy="${cy0}" r="${cl}" fill="#08090b" stroke="rgba(255,255,255,.08)" stroke-width=".8"/><circle cx="${W/2}" cy="${cy0}" r="${f1(cl*.56)}" fill="url(#tdL)"/><circle cx="${f1(W/2-cl*.2)}" cy="${f1(g.bt/2-cl*.22)}" r="${m?.6:.9}" fill="rgba(255,255,255,.8)"/><circle cx="${W/2-(m?14:26)}" cy="${cy0}" r="${m?1.5:2.3}" fill="#191b21"/>`;
 const lx=W-g.bl-(m?26:74);s+=`<circle cx="${lx}" cy="${cy0}" r="${m?5:7}" fill="rgba(110,235,165,.16)"/><circle cx="${lx}" cy="${cy0}" r="${m?1.6:2.1}" fill="#a6f5c6"/>`;
 if(!m){s+=`<path d="M${lx+12},${g.bt/2-3}h11v6h-11z M${lx+23},${g.bt/2-1.4}h1.4v2.8h-1.4" fill="none" stroke="rgba(220,226,232,.45)" stroke-width=".9"/><rect x="${lx+13.2}" y="${g.bt/2-1.8}" width="6.5" height="3.6" fill="rgba(220,226,232,.45)"/>`;
  /* inventory label, a little grubby at the edges, top corner lifting */
  const bx=g.L+34,by=f1((g.bt-24)/2);s+=`<image href="${tLabel()}" x="${bx}" y="${by}" width="152" height="24" opacity=".93"/><rect x="${bx}" y="${by}" width="152" height="24" rx="1.5" fill="none" stroke="rgba(70,62,48,.32)" stroke-width="1.4"/><path d="M${bx+143},${by}L${bx+152},${by}L${bx+152},${by+9}Z" fill="#15181b"/><path d="M${bx+143},${by}L${bx+152},${by+9}L${bx+146.5},${by+7}Z" fill="#f4f2ec"/><path d="M${bx+143},${by}L${bx+152},${by+9}" stroke="rgba(0,0,0,.25)" stroke-width=".6"/>`;
  /* molded front keys, the middle polished by thumbs */
  const ky=H-g.bb/2,IC=[(x,y)=>`M${x+2.6},${y-4}L${x-2},${y}L${x+2.6},${y+4}`,(x,y)=>`M${x+3.6},${y}A3.6,3.6 0 1 1 ${x+3.59},${y-.1}`,(x,y)=>`M${x-2.9},${y-2.6}A4,4 0 1 0 ${x+2.9},${y-2.6}M${x},${y-5}V${y-.6}`];
  [-64,0,64].forEach((dx,i)=>{const x=W/2+dx-23,y=ky-9;s+=`<rect x="${x-.8}" y="${y-.8}" width="46" height="18" rx="9" fill="rgba(255,255,255,.13)"/><rect x="${x+.6}" y="${y+1}" width="46" height="18" rx="9" fill="#060708"/><rect x="${x}" y="${y}" width="46" height="18" rx="9" fill="url(#tdK)"/><ellipse cx="${x+23}" cy="${y+7.5}" rx="13" ry="5" fill="rgba(255,255,255,.06)"/><path d="${IC[i](x+23,y+9)}" fill="none" stroke="rgba(0,0,0,.6)" stroke-width="1.4" stroke-linecap="round" transform="translate(.5,.6)"/><path d="${IC[i](x+23,y+9)}" fill="none" stroke="rgba(214,220,227,.5)" stroke-width="1.3" stroke-linecap="round"/>`})}
 /* moulded rubber grips on the side bezels, where the thumbs rest: ribbed, the ribs rubbed smooth under the thumb */
 if(big&&g.yg){const h=g.hs||1,pw=g.bl-24,py=f1(g.yg-190*h),ph=f1(320*h);s+=`<defs><pattern id="tdG" width="8" height="5" patternUnits="userSpaceOnUse"><rect width="8" height="2.4" fill="rgba(0,0,0,.5)"/><rect y="2.4" width="8" height=".7" fill="rgba(255,255,255,.055)"/></pattern><radialGradient id="tdW"><stop offset="0" stop-color="#1a1e23"/><stop offset=".6" stop-color="#1a1e23" stop-opacity=".6"/><stop offset="1" stop-color="#1a1e23" stop-opacity="0"/></radialGradient></defs>`;
  for(const sx of[1,-1]){const px=sx>0?12:W-12-pw,tx=f1(sx>0?68*h:W-68*h),ty=f1(g.yg-92*h);
   s+=`<rect x="${px-.8}" y="${py-.8}" width="${pw}" height="${ph}" rx="9" fill="rgba(255,255,255,.1)"/><rect x="${px+1}" y="${py+1.6}" width="${pw}" height="${ph}" rx="9" fill="#040506"/><rect x="${px}" y="${py}" width="${pw}" height="${ph}" rx="9" fill="#15181c"/><rect x="${px+5}" y="${py+6}" width="${pw-10}" height="${ph-12}" rx="5" fill="url(#tdG)"/><ellipse cx="${tx}" cy="${ty}" rx="${f1(30*h)}" ry="${f1(52*h)}" fill="url(#tdW)"/><ellipse cx="${f1(+tx-6*sx)}" cy="${f1(ty-14*h)}" rx="${f1(12*h)}" ry="${f1(26*h)}" fill="rgba(255,255,255,.03)"/>`}}
 /* the tether: a coiled lanyard clipped to the top right bumper, floating loose in microgravity */
 if(big){const ex=W+g.o+3,ey=g.L*.42;s+=`<ellipse cx="${ex}" cy="${ey}" rx="4.6" ry="7.5" fill="none" stroke="url(#tdM)" stroke-width="2.2"/>`;
  const P0=[ex+3,ey+4],P1=[W+90,ey+44],P2=[W+150,-110],P3=[W+270,-260],bz=(t,i)=>(1-t)**3*P0[i]+3*(1-t)**2*t*P1[i]+3*(1-t)*t*t*P2[i]+t**3*P3[i],q=[];
  for(let k=0;k<=440;k++){const t=k/440,dx=bz(Math.min(1,t+.002),0)-bz(Math.max(0,t-.002),0),dy=bz(Math.min(1,t+.002),1)-bz(Math.max(0,t-.002),1),l=Math.hypot(dx,dy)||1,tx=dx/l,ty=dy/l,ph=t*16*2*Math.PI,rr=6.5*Math.min(1,t*14);q.push([bz(t,0)-ty*rr*Math.sin(ph)+tx*rr*.75*Math.cos(ph),bz(t,1)+tx*rr*Math.sin(ph)+ty*rr*.75*Math.cos(ph)])}
  const pd='M'+q.map(pt).join('L');s+=`<path d="${pd}" fill="none" stroke="#0c0e11" stroke-width="2.8" stroke-linejoin="round"/><path d="${pd}" fill="none" stroke="rgba(170,182,198,.34)" stroke-width=".9" transform="translate(-.6,-.8)"/>`}
 return s};
/* bare hands gripping the two side edges partway up, as crews hold tablets on the station (NASA iss050e011454, iss073e0865402,
   iss071e318564, art002e026048) and as people hold large tablets standing (Hoober): the thumb pad rests on the rubber grip of the side
   bezel with the nail toward the eye, the ball of the thumb rolls onto the bezel, the fingers wrap behind, so past the edge only the
   knuckles and the side of the hand show. The forearms come toward the eye, so the sleeves sit in front of the device's lower corners.
   Sleeves: navy Nomex twill with a hook-and-loop cuff tab (CWU-27/P), a strip of loop tape on the right forearm for stowing small items.
   A lighting filter in screen space lights both hands from the upper left; shadow edges go warm, as skin does */
const tHand=(W,H,g,side,hs,id)=>{const M=([x,y])=>[side>0?x*hs:W-x*hs,g.yg+y*hs],B=[-6,38],dd=[.5,-.866],nn=[.866,.5],
  U=(u,v)=>M([B[0]+u*dd[0]+v*nn[0],B[1]+u*dd[1]+v*nn[1]]),Uv=P=>P.map(([u,v])=>U(u,v)),R=tRnd(side>0?31:57);
 const TIP=[[20,-28],[52,-26],[84,-24.5],[100,-23.5],[114,-23],[134,-23.5],[152,-22],[166,-16],[174,-8],[176,0],[174,9],[166,17],[152,23],[134,24.5],[114,24],[100,25],[84,26],[52,29]];
 const FR=[...Uv(TIP),...[[40,40],[30,72],[18,100],[4,124],[-10,136],[-40,118],[-44,8]].map(M)];
 const BODY=[[30,-106],[6,-100],[-14,-95],[-34,-88],[-52,-80],[-66,-71],[-77,-58],[-83,-41],[-86,-21],[-88,-1],[-91,20],[-95,46],[-102,76],[-110,112],[-114,138],[-118,150],[-115,164],[-118,196],[-122,250],[-14,254],[-10,200],[-6,160],[-2,140],[8,120]].map(M);
 const c0=[-140,178],c1=[14,196],cl=Math.hypot(c1[0]-c0[0],c1[1]-c0[1]),e=[(c1[0]-c0[0])/cl,(c1[1]-c0[1])/cl],fd=[-.12,.993];
 const at=(t,k=0,j=0)=>[c0[0]+(c1[0]-c0[0])*t+fd[0]*k+e[0]*j,c0[1]+(c1[1]-c0[1])*t+fd[1]*k+e[1]*j];
 const SLV=[c0,at(.34,-1.2),at(.68,1),c1,[26,250],[36,318],[49,392],[66,470],[100,660],[-260,660],[-208,470],[-188,396],[-171,320],[-157,246]].map(M);
 const dF=crv(FR),dB=crv(BODY),dS=crv(SLV),bL=tBump(W,H,g,1,-1),bR=tBump(W,H,g,-1,-1),dev=`<rect width="${W}" height="${H}" rx="${g.r}"/>`;
 const x0=side>0?-370*hs:W-140*hs,fr=`filterUnits="userSpaceOnUse" x="${f1(x0)}" y="${f1(g.yg-170*hs)}" width="${f1(510*hs)}" height="${f1(860*hs)}" color-interpolation-filters="sRGB"`,lt=`<feDistantLight azimuth="225" elevation="48"/>`;
 const ln=(P,st)=>`<path d="${opn(P.map(M))}" fill="none" ${st}/>`,lU=(P,st)=>`<path d="${opn(Uv(P))}" fill="none" ${st}/>`;
 const CR='stroke="rgba(104,50,36,.36)" stroke-width="1.1" stroke-linecap="round"',HL='stroke="rgba(255,236,224,.16)" stroke-width=".9" stroke-linecap="round" transform="translate(-.7,-.7)"';
 /* skin: pillow from the blurred outline under cool cabin light, red-brown warmth creeping into the shadow side, faint pores, a soft sheen */
 const skin=(fid,bl,ss)=>`<filter id="${fid}${id}" ${fr}><feGaussianBlur in="SourceAlpha" stdDeviation="${f1(bl*hs)}" result="b"/><feDiffuseLighting in="b" surfaceScale="${ss}" diffuseConstant="1.1" lighting-color="#f3f5fa" result="d">${lt}</feDiffuseLighting><feBlend in="SourceGraphic" in2="d" mode="multiply" result="m"/><feColorMatrix in="d" type="matrix" values="0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 -1 0 0 0 1" result="inv"/><feFlood flood-color="#8c2f1d" flood-opacity=".5"/><feComposite in2="inv" operator="in" result="w"/><feComposite in="w" in2="SourceAlpha" operator="in" result="w2"/><feTurbulence type="fractalNoise" baseFrequency="1.4" numOctaves="2" seed="${side>0?3:8}" result="n"/><feColorMatrix in="n" type="matrix" values="0 0 0 0 .2 0 0 0 0 .08 0 0 0 0 .05 .3 0 0 0 -.13" result="nd"/><feComposite in="nd" in2="SourceAlpha" operator="in" result="nd2"/><feMerge result="mn"><feMergeNode in="m"/><feMergeNode in="w2"/><feMergeNode in="nd2"/></feMerge><feSpecularLighting in="b" surfaceScale="${ss}" specularConstant=".42" specularExponent="15" lighting-color="#fff2e8" result="sp">${lt}</feSpecularLighting><feComposite in="sp" in2="SourceAlpha" operator="in" result="sp2"/><feComposite in="mn" in2="sp2" operator="arithmetic" k2="1" k3=".36" result="o"/><feComposite in="o" in2="SourceAlpha" operator="in"/></filter>`;
 const big=`maskUnits="userSpaceOnUse" x="-900" y="-900" width="${W+1800}" height="${H+2400}"`,rot=side>0?32:-32;
 const spot=(p,r,c)=>`<circle cx="${f1(p[0])}" cy="${f1(p[1])}" r="${f1(r*hs)}" fill="url(#${c}${id})"/>`;
 let s=`<defs>${skin('gF',9,8)}${skin('gT',6.5,6)}
<filter id="sF${id}" ${fr}><feGaussianBlur in="SourceAlpha" stdDeviation="${f1(16*hs)}" result="b"/><feDiffuseLighting in="b" surfaceScale="10" diffuseConstant="1.18" lighting-color="#fff" result="d">${lt}</feDiffuseLighting><feBlend in="SourceGraphic" in2="d" mode="multiply" result="m"/><feTurbulence type="fractalNoise" baseFrequency="1.6 .5" numOctaves="2" seed="5" result="n"/><feColorMatrix in="n" type="matrix" values="0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 .5 0 0 0 -.2" result="nd"/><feComposite in="nd" in2="SourceAlpha" operator="in" result="nd2"/><feMerge result="o"><feMergeNode in="m"/><feMergeNode in="nd2"/></feMerge><feComposite in="o" in2="SourceAlpha" operator="in"/></filter>
<filter id="bS${id}" ${fr}><feGaussianBlur stdDeviation="${f1(5*hs)}"/></filter><filter id="bD${id}" ${fr}><feGaussianBlur stdDeviation="${f1(10*hs)}"/></filter><filter id="b2${id}" ${fr}><feGaussianBlur stdDeviation="${f1(1.6*hs)}"/></filter><filter id="b4${id}" ${fr}><feGaussianBlur stdDeviation="${f1(4.5*hs)}"/></filter>
<filter id="fz${id}" ${fr}><feTurbulence type="fractalNoise" baseFrequency="2.2" numOctaves="2" seed="11"/><feColorMatrix type="matrix" values="0 0 0 0 .52 0 0 0 0 .57 0 0 0 0 .66 0 0 0 1.4 -.62"/><feComposite in2="SourceGraphic" operator="in"/></filter>
<radialGradient id="rK${id}"><stop offset="0" stop-color="#b24b39" stop-opacity=".3"/><stop offset="1" stop-color="#b24b39" stop-opacity="0"/></radialGradient>
<radialGradient id="rP${id}"><stop offset="0" stop-color="#e2b291" stop-opacity=".5"/><stop offset="1" stop-color="#e2b291" stop-opacity="0"/></radialGradient>
<pattern id="tw${id}" width="3.4" height="3.4" patternUnits="userSpaceOnUse" patternTransform="rotate(${rot}) scale(${f1(hs)})"><rect width="3.4" height="1.3" fill="rgba(0,0,0,.24)"/><rect y="1.7" width="3.4" height=".6" fill="rgba(170,186,214,.05)"/></pattern>
<mask id="mO${id}" ${big}><rect x="-900" y="-900" width="${W+1800}" height="${H+2400}" fill="#fff"/><g fill="#000">${dev}<path d="${bL}"/><path d="${bR}"/></g><path d="${dF}" fill="#fff"/></mask>
<mask id="mD${id}" ${big}><g fill="#fff">${dev}<path d="${bL}"/><path d="${bR}"/></g></mask>
<mask id="mB${id}" ${big}><path d="${dB}" fill="#fff"/><path d="${dF}" fill="#000"/></mask>
<linearGradient id="sG${id}" gradientUnits="userSpaceOnUse" x1="${f1(Math.min(M([-170,0])[0],M([50,0])[0]))}" y1="0" x2="${f1(Math.max(M([-170,0])[0],M([50,0])[0]))}" y2="0"><stop offset="0" stop-color="#a8bcdc" stop-opacity=".08"/><stop offset=".45" stop-color="#a8bcdc" stop-opacity="0"/><stop offset="1" stop-color="#000" stop-opacity=".38"/></linearGradient><clipPath id="cS${id}"><path d="${dS}"/></clipPath><clipPath id="cB${id}"><path d="${dB}"/></clipPath></defs>`;
 /* what falls on the device: the hand beside the edge darkens the bezel next to it, the thumb throws a shadow down and right, tight where it
    presses; the sleeve, nearer the eye, throws a broad soft one over the lower corner */
 s+=`<g mask="url(#mD${id})"><g transform="translate(9,13)" opacity=".5" filter="url(#bS${id})"><path d="${dB}"/><path d="${dF}"/></g><path d="${dF}" transform="translate(2.2,3.2)" fill="#000" opacity=".42"/><path d="${dS}" transform="translate(12,18)" opacity=".55" filter="url(#bD${id})"/></g>`;
 /* the far lip of the cuff and the dark inside of the sleeve, behind the wrist */
 const lip=[c1,...[.8,.5,.2].map(t=>at(t,-15*Math.sin(Math.PI*t))),c0].map(M),dL='M'+pt(M(c0))+'L'+pt(M(c1))+opn(lip).replace(/^M[^C]*/,'')+'Z';
 s+=`<path d="${dL}" fill="#05070a"/><path d="${opn(lip)}" fill="none" stroke="#1b2433" stroke-width="${f1(5*hs)}"/><path d="${opn(lip)}" fill="none" stroke="rgba(150,166,194,.16)" stroke-width="1" transform="translate(0,-2)"/>`;
 /* the hand: one lit surface for the whole hand, warmer over the knuckles and the thumb tip, paler on the ball of the thumb */
 const K=[[-70,-66,13],[-84,-28,9]];
 s+=`<g mask="url(#mO${id})"><g filter="url(#gF${id})"><path d="${dB}" fill="#c18966"/><path d="${dF}" fill="#c18966"/>${K.map(([x,y,r])=>spot(M([x,y]),r,'rK')).join('')}${spot(U(156,4),22,'rK')}${spot(M([24,84]),34,'rP')}</g>`;
 /* the nail: pink over the bed, a pale half moon at the root, a whitish free edge past the tip, a glossy streak, the folds round it */
 s+=`<path d="${crv(Uv([[128,-12.5],[142,-15],[158,-14],[166,-8],[169,0],[166,8],[158,14],[142,15],[128,12.5],[125,0]]))}" fill="#d49b88" stroke="rgba(110,52,38,.42)" stroke-width=".9"/>`;
 s+=`<path d="${crv(Uv([[128,-9],[132.5,-10],[135.5,-5.5],[136.5,0],[135.5,5.5],[132.5,10],[128,9],[126.5,0]]))}" fill="rgba(246,224,212,.42)"/>`;
 s+=`<path d="${crv(Uv([[161,-11],[166,-8],[169,0],[166,8],[161,11],[164.5,5.5],[165.5,0],[164.5,-5.5]]))}" fill="rgba(244,234,222,.62)"/>`;
 s+=lU([[134,-9.5],[148,-11.5],[160,-9]],'stroke="rgba(255,250,246,.5)" stroke-width="1.8" stroke-linecap="round"')+lU([[140,6.5],[152,8]],'stroke="rgba(255,250,246,.16)" stroke-width="1.2" stroke-linecap="round"');
 s+=lU([[128,-12.5],[124.5,0],[128,12.5]],'stroke="rgba(110,52,38,.5)" stroke-width="1.2" stroke-linecap="round"')+lU([[128,-16],[142,-18],[156,-17]],CR)+lU([[128,16],[142,18],[156,17]],CR);
 /* wrinkles across the back of the thumb joint, in a loose cluster */
 [[94,8],[97.5,11],[101,13],[104.5,12],[108,9]].forEach(([u,w],i)=>{const P=[[u-2.5,-w],[u+.8,-w*.4],[u+.8,w*.4],[u-2.5,w]];s+=lU(P,CR)+(i%2?'':lU(P,HL))});
 s+=`<g clip-path="url(#cB${id})">`;
 /* faint veins over the back of the hand and wrist */
 s+=ln([[-96,58],[-94,92],[-100,128],[-104,168],[-108,210]],`stroke="rgba(84,96,142,.13)" stroke-width="${f1(3.4*hs)}" stroke-linecap="round" filter="url(#b2${id})"`)+ln([[-94,92],[-84,118],[-82,150]],`stroke="rgba(84,96,142,.1)" stroke-width="${f1(2.6*hs)}" stroke-linecap="round" filter="url(#b2${id})"`);
 /* the hand pressed against the side of the device: dark in the crease */
 s+=ln([[-3,-126],[-3,0],[-3,136]],`stroke="#000" stroke-width="${f1(14*hs)}" opacity=".16" filter="url(#bD${id})"`)+`</g>`;
 /* the tablet's own shadow falls on the right hand beside it */
 s+=`<g mask="url(#mB${id})"><rect x="14" y="18" width="${W}" height="${H}" rx="${g.r}" fill="#000" opacity=".5" filter="url(#bD${id})"/></g></g>`;
 /* the sleeve, nearer the eye than the device */
 s+=`<g filter="url(#sF${id})"><path d="${dS}" fill="#1e2939"/></g><g clip-path="url(#cS${id})"><rect x="${f1(x0)}" y="${f1(g.yg-170*hs)}" width="${f1(510*hs)}" height="${f1(860*hs)}" fill="url(#tw${id})"/><rect x="${f1(x0)}" y="${f1(g.yg-170*hs)}" width="${f1(510*hs)}" height="${f1(860*hs)}" fill="url(#sG${id})"/>`;
 /* hem: folded band with two rows of stitching, its edge rubbed paler by years of desks and handrails, a few fibres loose */
 const st='stroke="rgba(150,168,198,.34)" stroke-width=".9" stroke-dasharray="2.6 1.9"';
 s+=ln([at(0,46),at(1,46)],'stroke="rgba(0,0,0,.55)" stroke-width="2"')+ln([at(0,48.5),at(1,48.5)],'stroke="rgba(150,168,198,.1)" stroke-width="1"')+ln([at(0,6),at(1,6)],st)+ln([at(0,40),at(1,40)],st)+ln([at(0,1.4),at(1,1.4)],'stroke="rgba(168,184,212,.26)" stroke-width="2.2"');
 for(let i=0;i<7;i++){const t=.08+R()*.84,p=at(t);s+=ln([p,[p[0]+(R()-.3)*5,p[1]-2-R()*4]],'stroke="rgba(170,186,212,.3)" stroke-width=".6"')}
 /* fabric gathered under the hem and bunched where the forearm bends toward the eye: lit ridges, dark valleys */
 for(const P of[[[-152,228],[-114,240],[-76,268],[-46,306]],[[-166,300],[-126,312],[-86,336],[-56,378]],[[-58,212],[-28,226],[-4,256],[12,298]],[[-186,392],[-140,404],[-102,432]]]){s+=ln(P,`stroke="#000" stroke-opacity=".42" stroke-width="${f1(15*hs)}" stroke-linecap="round" filter="url(#b4${id})"`)+ln(P.map(([x,y])=>[x-6,y-7]),`stroke="rgb(150,168,198)" stroke-opacity=".13" stroke-width="${f1(7*hs)}" stroke-linecap="round" filter="url(#b4${id})"`)}
 /* felled seam down the inside of the forearm: a ridge and two rows of stitches */
 const SM=[[4,232],[14,330],[38,470],[72,660]];s+=ln(SM,'stroke="rgba(0,0,0,.42)" stroke-width="2.4"')+ln(SM.map(([x,y])=>[x-3,y]),'stroke="rgba(150,168,198,.12)" stroke-width="1.2"')+ln(SM.map(([x,y])=>[x-7,y]),st)+ln(SM.map(([x,y])=>[x+4,y]),st);
 /* cuff tab: a stitched strap pulled across the hem, its hook side pressed onto a strip of loop tape that shows past the end */
 const TC=at(.2,22),tp=(j,k)=>[TC[0]+e[0]*j+fd[0]*k,TC[1]+e[1]*j+fd[1]*k],TAB=[tp(-38,-14),tp(30,-14),tp(42,-11),tp(49,0),tp(42,11),tp(30,14),tp(-38,14)],TI=[tp(-38,-9.5),tp(28,-9.5),tp(37,-7.5),tp(42.5,0),tp(37,7.5),tp(28,9.5),tp(-38,9.5)];
 const LP=[tp(40,-12),tp(70,-12),tp(70,12),tp(40,12)].map(M);s+=`<path d="M${LP.map(pt).join('L')}Z" fill="#2a3446"/><path d="M${LP.map(pt).join('L')}Z" fill="#fff" filter="url(#fz${id})" opacity=".55"/><path d="M${LP.map(pt).join('L')}Z" fill="none" stroke="rgba(0,0,0,.4)" stroke-width="1"/>`;
 for(const P of[[tp(-40,-12),tp(-50,-4),tp(-60,-9)],[tp(-40,10),tp(-52,4),tp(-64,11)]])s+=ln(P,'stroke="rgba(0,0,0,.38)" stroke-width="1.8" stroke-linecap="round"');
 const dT=crv(TAB.map(M).concat([tp(-44,8),tp(-44,-8)].map(M)));s+=`<path d="${dT}" transform="translate(2.4,3.6)" fill="#000" opacity=".5" filter="url(#b2${id})"/><path d="${dT}" fill="#253145"/><path d="${dT}" fill="url(#tw${id})"/><path d="${dT}" fill="none" stroke="rgba(160,178,206,.2)" stroke-width="1" transform="translate(-.6,-.8)"/><path d="${opn(TI.map(M))}" fill="none" ${st}/>`;
 /* a strip of loop tape on the right forearm, the station habit of keeping a pen or a checklist stuck to the sleeve; stitched round, its pile a little matted */
 if(side<0){const VC=[-70,372],vp=(j,k)=>M([VC[0]+e[0]*j+fd[0]*k,VC[1]+e[1]*j+fd[1]*k]),V=[vp(-30,-19),vp(30,-19),vp(30,19),vp(-30,19)],VI=[vp(-26,-15),vp(26,-15),vp(26,15),vp(-26,15),vp(-26,-15)];
  s+=`<path d="M${V.map(pt).join('L')}Z" transform="translate(1.5,2.2)" fill="#000" opacity=".45" filter="url(#b2${id})"/><path d="M${V.map(pt).join('L')}Z" fill="#283244"/><path d="M${V.map(pt).join('L')}Z" fill="#fff" filter="url(#fz${id})" opacity=".6"/><path d="M${VI.map(pt).join('L')}" fill="none" ${st}/><path d="M${V.map(pt).join('L')}Z" fill="none" stroke="rgba(160,178,206,.16)" stroke-width="1" transform="translate(-.6,-.8)"/>`}
 /* lint caught in the twill */
 for(let i=0;i<9;i++){const p=M([-150+R()*170,250+R()*260]);s+=`<circle cx="${f1(p[0])}" cy="${f1(p[1])}" r="${f1(.5+R()*.7)}" fill="rgba(196,206,224,${(.12+R()*.14).toFixed(2)})"/>`}
 return s+'</g>'};
const tSab=()=>{const p=document.createElement('i');p.style.cssText='position:fixed;bottom:0;padding-bottom:env(safe-area-inset-bottom,0px)';document.body.append(p);const v=parseFloat(getComputedStyle(p).paddingBottom)||0;p.remove();return v};
/* the hands holding the tablet. The hand is the WebXR "generic-hand" mesh and its 25-joint skeleton, from @webxr-input-profiles/assets 1.0.19:
   MIT License, Copyright (c) 2019 Amazon. Permission is hereby granted, free of charge, to any person obtaining a copy of this software and associated
   documentation files (the "Software"), to deal in the Software without restriction, including without limitation the rights to use, copy, modify,
   merge, publish, distribute, sublicense, and/or sell copies of the Software, and to permit persons to whom the Software is furnished to do so, subject
   to the following conditions: The above copyright notice and this permission notice shall be included in all copies or substantial portions of the
   Software. THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF
   MERCHANTABILITY, FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM,
   DAMAGES OR OTHER LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM, OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE
   OR OTHER DEALINGS IN THE SOFTWARE.
   Below it is packed (positions and UVs as 16-bit, weights as 8-bit; normals are rebuilt), smoothed once (Phong tessellation), posed round the tablet's
   side edge, and dressed: skin detail baked into its own UV layout from where each texel sits on the hand (knuckle wrinkles, flexion creases, palm
   lines, nail folds, veins, the redder knuckles and fingertips), pores from noise on the skin itself, a real nail on the thumb, a knit cuff and a
   twill sleeve. Sizes are an adult hand's (wrist to fingertip 17.7 cm) against a 31.5 cm rugged tablet seen from about 42 cm. */
const HANDM={"n":1360,"m":6942,"mn":[-5.65795,-13.36971,-7.95104],"mx":[2.04424,7.83438,6.63954],"j":[["p4",-1.5562,-8.1921,6.0045,-0.47842,0.61937,0.51512,0.34949],["p3",-1.6352,-7.0417,5.7069,-0.48204,0.62157,0.51048,0.34741],["p2",-1.9207,-5.1417,5.0481,-0.51808,0.62743,0.49794,0.29997],["p1",-2.3633,-1.791,4.3168,-0.52398,0.58759,0.51634,0.33702],["p0",-2.7904,2.1913,3.1113,-0.47277,0.63867,0.53365,0.28949],["r4",-2.2382,-10.7586,4.3637,-0.51145,0.57378,0.50382,0.39415],["r3",-2.3156,-9.5902,4.1306,-0.51574,0.58017,0.50235,0.38087],["r2",-2.6439,-7.0328,3.4875,-0.54134,0.57646,0.49676,0.3576],["r1",-3.0795,-2.8708,2.5579,-0.55335,0.55795,0.48623,0.3822],["r0",-3.1618,2.8996,1.638,-0.49027,0.59935,0.51892,0.36212],["m4",-2.8561,-12.1421,1.5416,-0.48377,0.57991,0.46603,0.46096],["m3",-2.7531,-10.9369,1.38,-0.49285,0.58605,0.45496,0.45459],["m2",-3.0303,-8.2129,1.0754,-0.53943,0.51032,0.50582,0.43902],["m1",-3.4781,-3.566,0.6388,-0.54223,0.50007,0.50593,0.44715],["m0",-3.1618,2.688,0.4855,-0.47577,0.51791,0.53628,0.46671],["i4",-2.5165,-11.3431,-1.1311,-0.50765,0.54166,0.46251,0.48475],["i3",-2.4555,-10.1934,-1.2578,-0.51379,0.54005,0.46105,0.48146],["i2",-2.6774,-7.7768,-1.3908,-0.53823,0.4892,0.50524,0.46447],["i1",-3.0008,-3.601,-1.5437,-0.54442,0.47228,0.49547,0.48484],["i0",-3.1836,1.9583,-0.1378,-0.45327,0.4436,0.56703,0.52559],["t3",1.1588,-3.5692,-6.9785,-0.34498,-0.11295,0.2081,0.90826],["t2",0.6388,-2.7137,-5.8799,-0.34194,-0.10818,0.21152,0.90919],["t1",-0.3017,-0.3232,-3.6842,-0.4189,-0.03017,0.25514,0.87093],["t0",-1.8166,2.0028,-1.9915,-0.47032,-0.12823,0.2413,0.83912],["w",-3.7324,5.5986,0.8114,-0.5,0.5,0.5,0.5]]},HANDB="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BwYAAAcGAAACAQMAAgMBAAIBAwACAwEAAgEDAAIDAQACAQMAAgEAAAIBAwACAQAAAgEAAAIBAwACAQAAAgEAAAIBAwABAAAAAQAAAAEAAAABAAAAAQAAAAEAAAABAgAAAQIAAAECAAABAgAAAgEDAAIDAQACAwEAAQIAAAECAAABAAAAAQAAAAEAAAABAAAAAQAAAAEAAAABAAAAAQAAAAEAAAABAAAAAgEDAAIDAQACAwEAAgMBAAECAAABAgAAAQIAAAEAAAABAAAAAQIAAAECAAABAgAAAQAAAAECAAABAAAAAgMBAAIDAQACAwEAAgMBAAIDAQACAwEAAgMAAAIDAQACAwEAAgMAAAIDAAACAwAAAgMBAAIDAQACAwAAAgMAAAIDAAACAwAAAgMAAAIBAwACAQAAAQIAAAECAAACAQMAAgEAAAECAAACAQAAAQIAAAECAAABAgAAAgEAAAECAAABAgAAAgEAABAAAAAQAAAAEAAAABAAAAAQAAAAEAAAABARAAAQEQAAEBEAABARAAAQAAAAEAAAABAAAAAQAAAAEAAAABAAAAAQEQAAEBEAABAAAAAQAAAAEBEAABARAAAQAAAAEAAAABAAAAAQEQAAEBEAABAAAAAQAAAAEBEAABAAAAAREgAAERIQABESAAAREhAAERIQABESEAAREhAAERIQABESAAAREhAAEg0TABINExESEw0AEg0RExINEwASDRMREg0TDhINAAASDRMAEg0TERITEQASExEAEhMRABIAAAASEwAAEhMRABIRGA0SEw0AEhEAABIRAAAREgAAEhEAABESAAAREgAAEhEAABIRAAAREgAAEhEAABIRAAASEQAAERIAABEQEgAREBIAEBEAABARAAAQEQAAEBEAABEQEgAQEQAAERASABARAAAREBIAEBEAABARAAAQEQAAEBEAABARAAAQEQAAEBEAABEQAAAREAAAERASABIRDQASEQAAEhENABIRAAASEQ0AEhEAABIRAAASEQAAEhEAAAwNCwAMDQsADAsNAAwNCwAMDQsADA0LAAsAAAALAAAACwAAAAsAAAALAAAACwAAAAwLDQAMCw0ADA0LAAwNCwALAAAACwAAAAsAAAALAAAACwAAAAsAAAALDAAACwwAAAsMAAALDAAADAsAAAwLAAAMCwAADAsAAAsAAAALAAAACwwAAAsAAAALAAAACwwAAAsAAAALAAAACwAAAAsAAAALDAAACwwAAAsAAAALDAAADA0LAAwNAAANDAAADQwAAA0MCAANDAgADQwIAA0MAAALDAAACwwAAAsMAAAMCwAADAsNAAwLAAAMCw0ACwwAAAsMAAALDAAADg0AAA4NCAAODQgADg0IAA4JDQgOCQ0IDg0AAA4NAAAOGAAADhgAAA4TGAAOExgACQgAAAkOCA0JCAAACQ4IDQkECAMJBAgDCQgNAAkOCA0ECQgDBAkIAwQJAwgECQgDCA0JDggNDgkIDQkACA0JDhINEw4SDRMOEg0OExINEw4DCAQJCAMJBAMICQQIAwkECAMECQgNCQMIDQkDEhMNDhITDQ4SEwAAEhMAABITAAASEw0AEhMAABITDQASEw0OEg0TDhINDhMNEg4TEg0OEw0SDhMODRMSExIODQgNCQAIDQkACAkNAAgAAAAIDQcJCAkODQ4IDQkIAwkACBgHAAgDCQAIBAcAAwkECAMICQQDCAkEAwgECQMJBAgJAwgEFxgAABcYFgAXGAAAFxgAABcYAAAXGAAAFxMYABcYAAAXGA4TFxgOExcYDgAXGAAAFxgAABcYAAAYFw4AFxgAABcYAAAXGAAAFxgAABYVAAAYFwAAGBcAABgXAAAYFwAADQ4IEg0OEhMNDggSDg0TEg4XEwgOExcIDhMXDQ4TFw0OCRcTDhcJEw4JBBcOCRcEFw4TAA4XCRMXDgkTBAMIAAQDCAAEAwgABAMIAAQJAwgEAwkICQQIAwkECA4ECQMIBAkDCAkOCAQJDggEDgkIDQ4JCA0ODRMSDg0ICQ4NEwkJDgQICQ4ECA4JCBcOCQgDCQQOAwkEDgMECQMIBAkDCAQDAAAEAwgABAkDCAQJAwgEAAAABAMAAA4JFxMOCQ0IDg0JCBUAAAAVAAAAFQAAABUAAAAVAAAAFQAAABUWAAAWFxUAFhUAABYXFQAWFQAAFRYAABUWAAAWFQAAFhUAABUWAAAVFgAAFRYAABUWAAAXGA4JFxgOExcYDgkXExYOFxMWABcTFgAXExYAFhUAABYVAAASEw0OEg0TDg0IDgkNDhIIDQgOCQ0OEggIAwkECAkNAwMIBAkDBAgAAwQIAAMEAgADBAAAExIXABMSFwATEg4NExINABcTFhgXExgWExcWEhMXFhITFxIWExcWEhMXFhITFxYAExcWABcTFgATFxYAExcWABMXAAATFxYSExcSABMSFwATFxIAExcWABMXFhgTFxYYExcSABMSFw0TFwAAExcAABUWAAAVAAAAFhUXABUWAAAVFgAAFhUAABUWAAAXDhMAFxMOFhcOGBMXGBMOFQAAABUAAAAVAAAAFw4TABMXGAAYFwAAGBcAABcYAAAYFwAAGBcAABMXGA4YExcOGBcAABMOGBcTGA4XGA4AAAMECQgDBAkIBBgAAAQAAAAEAAAABAAAAAQAAAAEAAAABAgDAAQIAAAEAwAABAMIAAMECAADBAkAAwQIAAMEAgAEAwgABAMIAAQAAAAEAAAABAMAAAQDAAAEAwAABAMAAAQDAAAEGAAABBgAAAQYAAAXDgkYFw4JGAQAAAAEGAAABAAAAAQYAAAEAAAABBgAAAQYAAAYBAAABBgAAAQYCRcJBA4YBAkYFwQYCRcYBBcJGA4JFwQYAAAEGAAABBgAABgJAAAYCQQXGAkAABgJFwAYCQAAGAkAABgECQAYBAkAGAQAABgEAAAEGAAABBgAABgEAAAYBAAAGBcAABgXAAAYFwAAGAQJFxgECRcEGAAABBgAAAQYCQAYBAkABBgAAAQYCRcEGAAACQQIAwkECAMJDggNCQ4IDQ4TDRIOEw0ACQ4IDQkOCA0JBAgDBAkIAwkOGAgJDhgICQ4YAAkOGAAECRgIBAkIAAQJGAAECRgACAkNAwgJAwAJCA0ACQgDBA4NEggOEw0SDhgAAA4YDQAOGAAADhgAAAkOGAAJGAQACRgOAAkYAAAOCRgADgkYDQkOGAAJBBgACRgIAAkEGAAJBBgIBAkYAAQJGAAECRgABBgJAAQJAAAODQgSDQ4IEg4NCAkNCA4JDg0IEg4JDQgTDhINEw4XEhMOFwATDhcAExcOGBMOGBcTDhgAEw4NAAkIAwAJCAQDAwQCAAMECAIDBAIAAwQAAAMEAAADBAAAAwQJGAMECAADCAQJAwgJBAMECAkIDQkACA0HCQgNCQAIDQcJCAMJAAgHAwQIBw0DCA0JAAgNBwkIAwkEAwIIAAMCAAADAgQAAwIEAAMCCAADAggAAwIIAAMCCAADCAIJEhENABIRDQASEQ0AEhENABIRAAASEQAAEhEAABIRAAANDAgSDRIIDg0ICQANCBgADQwIAA0IGAANDAgADQgODA0ODAANDAAADQwOEg0MAAANEhMMDQwSAA0MEgANEg4ACAQHABYXBAAWFxgAFhcYABYXGAAWFxgAFhcYABYXGAAWFxgAFhcYABYXEwAWFwAAFhcYABYXEwAWFwAADQgYAA0ICRINCBgADRIOCA0SDgANEhMMDQ4SCA0SDggNEg4MDRIOAA0IGAANCBgADQgJDA0OCBIMDQAADA0AAAwNAAANDAAADQwAAA0MAAAMCw0ADAsNAAwLAAAMCwAADAsNAAwLAAAMDQAADA0AAAwNAAAMDQAADQwAAA0MAAAMDQAADA0LAA0MAAAMDQAADQwAAAwLAAAMCwAADAsAAAwLDQANDAAADQwAAA0MAAANDAAADQwAAA0MAAANDAAAEhENABEQEgAREBIAERASABEQEgAREBIAERASABESEAAREBIAERIQABESEAAREhAACAcDAAgHDQAIBwMACAcAAAgHAwAIBwAACAcNAAgHDQAIBw0ADAsNAAwLDQAMCw0ABwgAAAMCAAADAgAAAwIAAAMCAAADAgAAAwIAAAMCCAADAggAAwIIAAQJCAAEGAkAGAkEAAQJAwgYAAAAGAAAABgAAAAYAAAAGAAAABgAAAAYAAAAGAAAABgAAAAYAAAAGAAAABgAAAAYAAAAGAAAABgAAAAYAAAAGAAAABgAAAAYAAAAGAAAABgAAAAYAAAAGAAAABgAAAAYAAAAGAAAABgAAAAYAAAAGAAAABgAAAAYAAAAGAAAABgAAAAYAAAAGAAAABgAAAAYAAAAGAAAABgAAAAYAAAAGAAAABgAAAAYAAAAGAAAABgAAAAYAAAAGAAAABgAAAAYAAAAGAAAABgAAAAYAAAAGAAAABgAAAAYAAAAGAAAABgAAAAYAAAAGAAAABgOAAAYAAAAGAAAABgAAAAYAAAAGAAAABgEAAAYCQAAGAQAABgEAAAYAAAAGAkAABgAAAAXFhMAFxYTABcWAAAWFxgAFhcTABYXEwAWFxMAFhcTABcWBAAWFxgAFxYYABYXGAAXFhgAFhcYABcWGAAWFxgAFxYYABYXGAAXFhgAFhcYABcWGAAXFhMYFxYYBBcYFgAXGBYAFxgWABcYFgAXGBYAFxMWGBcWEwAWFxMAFhcTABYXEwAWFxMAFxYTABcTFhgXFhMAFhcTAAQDCAAEAwgABAMIAAQDCAAEAwgABAMJCAQDCAkECQMIBAMICQkIBAMJCAMECQgOAwgJDQMOCQgNCAkODQ4NCAkNDggJDg0ICQ0OCAkEAwgABAkYFwQJAAAECRcACQQOFw4JExcOEwkXDhMNFw4TDQkOEw0SDgkNCBMSFwATEhcAExIXAAcIBgAHBggABgcAAAcGCAAGBwAABgAAAAcIAAAHCAAABgAAAAYHAAAHCAAACAcNAAYHAAACAQMAAQIAAAEAAAACAQMAAgEDAAIBAwACAwEAAQAAAAECAAACAwEAAgMAAAECAAABAgAAEBEAABARAAAQEQAAEAAAABEQEgAREBIAERIQABAAAAASExEAERIQABIRAAAREAAAEBEAABARAAAQEQAADAsNAAwNCwALDAAACwwAAAwLDQALAAAACwwAAAwNCwAMDQsADQwSAA0MAAAMCwAADAsAAAsMAAALDAAACQQIAw4JDQgOEw0ABAkIAwgNCQ4IDQ4JCA0JABcWEwAEAAAABAMAABcWGAAXGBYAAwQIABITDgASEw4XExcSFhMXEgATFxYSExcWABMXFgATFxYSFxYTGBcYFhMYBAAAGAQAABgAAAAYAAAAGAQAAAQYAAAEGAAABAkIAwkOCA0DCAkEAwgECQMCBAADAggAEhEAAA0SDhMNDAAAEhEAABESEAAREBIAGAAAABgAAAAYAAAAGAAAABcYAAAEAwAABAMIABMXFgATFxYAAwQICQMECAAICQ0DCAkDBAMIBAkIDQ4JDQ4SEw0OCBINDggJDQ4SEwgNCQ4NCA4JCA0OCRMSFwATEg0ABAMIAAQDAAAJDggNCQ4IDQkEAwgECQMIDhMNEhMOEg0OCQ0IDg0IEgkIDQMJCAMEBAMJCBMSDg0SEw0OEhMNDhITDQ4SEw4NEhMODRINEw4TFxIWExcWDhMXDhYTFw4WExINDhITDQ4TEg4NExIODRMSDg0TEg4NEhMNDhITDQ4TFw4SExcOEhMSFxYTEhcAExcSDhMOFxITDhIXExIOFxMSFw4TEhcWExcSFhcTFg4WFQAAFhUAABYXEwAWFxMAFxgOABcWGAAYAAAAGAAAABgEAAAEGAkXBBgAABgAAAAYAAAAFxYYABcWEwAIBw0AAwIIABMSDgATEg4NDhMYAAkEGAATEg4NEw4SDRMOEg0TDg0SDRIOEw0SDhMNEg4TDRMOEhMODRITDhIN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gwBuAJAAbgCPAJAAaQBtAIoAbQCRAIoAkgCTAJQAkwCVAJQAlACWAJIAlgCXAJIAmACZAJoAmQCbAJoAmQCcAJsAnACdAJsAngCfAKAAnwChAKAAngCgAJoAoACYAJoAogCjAKQAowClAKQApgCkAKcApAClAKcAqACpAKoAqQCrAKoArACqAK0AqgCrAK0ArgCsAK8ArACtAK8AsACuALEArgCvALEAsgCzAKIAswCjAKIAhwCFAKEAhQCgAKEAnACZAIkAmQCIAIkAoACFAJgAhQCEAJgAmQCYAIgAmACEAIgAdgB4AJIAeACTAJIAkgCXAHYAlwB6AHYAgQB/ALQAfwC1ALQAcQC2AHIAtgB9AHIAtwC4ALkAuAC6ALkAbwCCALsAggC8ALsAagC9AGgAvQC+AGgAbABoAL8AaAC+AL8AcQBvALYAbwC7ALYAtAC1ALcAtQC4ALcAwADBAMIAwQDDAMIAwwDEAMIAxADFAMIAvgC9AMIAvQDAAMIAxQC/AMIAvwC+AMIAtAC2AIEAtgC7AIEAtgC0AH0AtAC3AH0AfQC3AHwAtwC5AHwAvACAALsAgACBALsAxgDHAMUAxwC/AMUAyADAAMkAwAC9AMkAygDLAMwAywDNAMwAzgDPAMoAzwDLAMoA0ADRANIA0QDTANIAygDMANQAzADVANQAygDUAM4A1ADWAM4A0QDQANcA0ADYANcA2QDaANsA2gDcANsA3QDeANkA3gDaANkA3wDgAOEA4ADiAOEA4wDYAOQA2ADlAOQA5gDnAOgA5wDpAOgA6gDrAOwA6wDtAOwA6gDsAO4A7ADvAO4A6ADwAOYA8ADhAOYA4QDwAN8A8ADxAN8A8gDzANIA8wD0ANIA0gD0ANAA9AD1ANAA2ADQAOUA0AD1AOUA9gDiAPcA4gD4APcA+QD6APsA+gD8APsA+wD9APkA/QD+APkA5wD/AOkA/wAAAekAzQDLAAEBywACAQEBAwEEAQEBBAHNAAEB8wAFAfQABQEGAfQA9AAGAfUABgEHAfUA9QAHAeUABwEIAeUA5QAIAeQACAEJAeQAywDPAAIBzwAKAQIB7QDrAAAB6wDpAAAB7wDxAO4A8QDwAO4A6QDrAOgA6wDqAOgA8ADoAO4A6ADqAO4A2QDbAPkA2wD6APkA/gDdAPkA3QDZAPkAAgELAQEBCwEMAQEBAQEMAQMBDAENAQMBBQEOAQYBDgEPAQYBDwEQAQYBEAEHAQYBEAERAQcBEQEIAQcBEQESAQgBEgEJAQgBCgETAQIBEwELAQIB4wAUAdgAFAHXANgA1wAVAdEAFQH3ANEAFgH7ABcB+wD8ABcBGAHyANMA8gDSANMA1ADVABkB1QAaARkBGwHWABkB1gDUABkBFgEZARwBGQEaARwBFwEbARYBGwEZARYBHQEeAR8BHgEVAR8B4AAgAeIAIAH4AOIA9wAVAfYAFQEeAfYA0wDRAPgA0QD3APgAGAHTACAB0wD4ACABFQHXAB8B1wAUAR8BIQEiARcBIgEbARcB4QDiAOYA4gD2AOYA+wAWAf0AFgEcAf0A/wDnAB0B5wAeAR0B5gD2AOcA9gAeAecAIwEkASUBJAEmASUBIwEnASQBJwEoASQBKQEqASsBKgEsASsBLQEuAS8BLgEwAS8BLQEvATEBLwEyATEBKgEpATMBKQE0ATMBNQEzATYBMwE3ATYBOAE5AToBOQE7AToBOgE8ATgBPAE9ATgBPgEqATUBKgEzATUBPgE/ASoBPwEsASoBNwFAATYBQAFBATYBQgFDAUQBQwFFAUQBRgFHAUgBRwFJAUgBRAFFAUoBRQFLAUoBMAEuAUEBLgE2AUEBMgE/ATEBPwE+ATEBNgEuATUBLgEtATUBPgE1ATEBNQEtATEBIwElATgBJQE5ATgBPQEnATgBJwEjATgBTAFNAU4BTQFPAU4BUAFRAUwBUQFNAUwBUgFTAVQBUwFVAVQBVgFXAVgBVwFZAVgBWgFbAVYBWwFXAVYBTwFcAU4BXAFdAU4BQgFEAV4BRAFfAV4BYAFCAWEBQgFeAWEBYgFjAWQBYwFlAWQBYgFkAWYBZAFnAWYBZgFnAUgBZwFoAUgBSAFoAUYBaAFpAUYBSgFqAUQBagFfAUQBawFsAW0BbAFuAW0BNAEpAW0BKQFvAW0BcAFxAXIBcQFzAXIBdAF1AXABdQFxAXABcgF2AXABdgF3AXABcAF3AXQBdwF4AXQBeQF6AXsBegFuAXsBbwEpAXwBKQErAXwBegE0AW4BNAFtAW4BbwF9AW0BfQFrAW0BfAF+AW8BfgF9AW8BbAF/AW4BfwF7AW4BgAFeAYEBXgFfAYEBYQFeAYIBXgGAAYIBgwFkAYQBZAFlAYQBhQFnAYMBZwFkAYMBhgFoAYUBaAFnAYUBhwFpAYYBaQFoAYYBgQFfAYgBXwFqAYgBdgE8AXcBPAE6AXcBOwF4AToBeAF3AToBegF5ATcBeQFAATcBegE3ATQBNwEzATQBiQGKAYsBigGMAYsBjQGOAYkBjgGKAYkBjwGQAZEBkAGSAZEBjwGTAZABkwGUAZABlQGWAZcBlgGYAZcBmQGaAZsBmgGcAZsBmQGbAZ0BmwGeAZ0BnwGgAaEBoAGiAaEBowGkAaUBpAGmAaUBpwGhAagBoQGpAagBqgGrAawBqwGtAawBrQGuAawBrgGvAawBsAGfAacBnwGhAacBsAGxAZ8BsQGyAZ8BqAGpAbMBqQG0AbMBtQG2AbcBtgG4AbcBmgGoAZwBqAGzAZwBngGxAZ0BsQGwAZ0BqAGaAacBmgGZAacBsAGnAZ0BpwGZAZ0BrAGPAaoBjwGRAaoBrAGvAY8BrwGTAY8BuQG6AbsBugG8AbsBvQGgAbIBoAGfAbIBvgGtAb8BrQGrAb8BwAHBAcIBwQHDAcIBrgGtAcQBrQG+AcQBqQHFAbQBxQHGAbQBoQGiAakBogHFAakBxwHIAckByAHKAckByQHKAcsBygHMAcsByQHNAccBzQHOAccBzwHQAdEB0AHSAdEB0wHUAdUB1AHWAdUB1QHXAdMB1wHYAdMB2QHaAdMB2gHUAdMB2wHcAd0B3AHeAd0B3wHgAeEB4AHiAeEBUAFMAeMBTAHkAeMB5QHjAeYB4wHkAeYB5wHoAekB6AHqAekB6gHrAewB6wHtAewB7gHkAU4B5AFMAU4BXQHvAU4B7wHuAU4BXQHwAfEB8AHyAfEB8wH0AVYB9AFaAVYBWAH1AVYB9QHzAVYBUgH2AVgB9gH1AVgBVAH3AVIB9wH2AVIB+AH5AfoB+QH7AfoB+wH8AfoB/AH9AfoB3wHhAf4B4QH/Af4BAAL+AQEC/gECAgECAwIEAt8BBALgAd8BBQIGAgcCBgIIAgcCCQIKAgsCCgIMAgsCDQIOAgkCDgIKAgkCDwIQAmcAEAJmAGcAEQISAmAAEgJhAGAAEwIUAg8CFAIQAg8CZQAVAmcAFQIWAmcAZwAWAg8CFgIRAg8CDwIRAhMCEQJgABMCWAAXAloAFwIYAloAGQIaAhsCGgIcAhsCGwJdABkCXQAdAhkCHgIfAhwCHwIbAhwCFAITAiACEwIhAiACYgAhAmAAIQITAmAAXQAbAlsAGwIfAlsANwA4ACICOABGACICFwA0ADMAMwAYABcAPgA/AFIAPwBRAFIAMwA3ABgANwAiAhgATAAwAC8ALwBNAEwAFQATACICEwAYACICRQBEAEcARABGAEcAIgJGABUARgBEABUAIwIkAiUCJAImAiUCJAJjACYCYwBhACYCJwIoAikCKAIqAikCKwIsAi0CLAIuAi0CLwIwAjECMAIyAjECKwIzAjQCMwI1AjQCNgI3AjgCNwI5AjgCNwI2AjoCNgI7AjoCPAI9Aj4CPQI/Aj4CPQI8AkACPAJBAkACQAJBAkICQQJDAkICKgJEAkUCRAJGAkUCRwJIAkkCSAJKAkkCSwJMAkcCTAJIAkcCTAJLAk0CSwJOAk0CTwJQAlECUAJSAlECUwJUAk8CVAJQAk8CLAIrAlUCKwI0AlUCVgJXAkYCVwJFAkYCWAIEAFkCBAABAFkCWgJZAgAAWQIBAAAAWwJcAl0CXAJeAl0CXwJgAmECYAJiAmECAABbAloCWwJdAloCYwJkAiQAZAIlACQAZQJmAmcCZgJoAmcCXAJpAl4CaQJqAl4CHQJrAmwCawJtAmwCbgJvAnACbwJxAnACcgJzAmACcwJiAmACdAJ1Au4BdQLkAe4BdgJ3AngCdwJ5AngCegLqAXsC6gHsAXsCfALpAXoC6QHqAXoCfQJ+An8CfgKAAn8CgQKCAvIBggLxAfIB9QGDAvMBgwKEAvMBhQKGAmQAhgJlAGQAhwKIAokCiAKKAokCiwKMAocCjAKIAocCjQKOAosCjgKMAosCjwKQApECkAKSApECkwKUApEClAKVApECkQKVAo8ClQKWAo8ClwKYApYCmAKPApYCmQKVApoClQKUApoCmwKWApkClgKVApkCnAKXApsClwKWApsCIwCdAiIAnQKeAiIAQQCfAkMAnwJKAEMAoAKhAiEAoQIjACEAQgBDAKICQwBJAKICagJpAnICaQJzAnICowKhAkgAoQJJAEgAoQKjAiMAowKdAiMAWQCkAqUCpAJZAFoApAJaAKYCWgAYAqYCFwJYAKcCWABWAKcCoQKgAkkAoAKiAkkAqAIiAKkCIgCeAqkCIAAiAKoCIgCoAqoCqwKlAjMCpQKkAjMCMwKkAjUCpAKmAjUCFQJlAKwCZQCGAqwCEgKtAmEArQImAmEArQKuAiYCrgIlAiYCEgIRAq8CEQIWAq8CrQISArACEgKvArACsAKxAq0CsQKuAq0CFQKyAhYCsgKvAhYCsAKvArMCrwKyArMCswK0ArACtAKxArACtQK2ArICtgKzArICtgK3ArMCtwK0ArMCuAINArkCDQIJArkCugK7ArwCuwK9ArwCvgK/AsACvwLBAsACwgK+AsMCvgLAAsMCxALFAsYCxQLHAsYCyALCAskCwgLDAskCvAK9AsoCvQLLAsoCzALNAr4CzQK/Ar4CvgLCAswCwgLOAswCzwLQAjkC0AI4AjkCvALRAroC0QLSAroCygLTArwC0wLRArwCMALUAjIC1ALVAjIC1gLXAtgC1wLZAtgC2ALZAtoC2QLbAtoC0QLcAtIC3ALdAtIC0wLeAtEC3gLcAtEC3wLgAtUC4AIyAtUC4ALfAuEC3wLiAuEC4wJfAOQCXwDjAmsC1wLlAtkC5QLmAtkC5wLbAuYC2wLZAuYC6ALpAuoC6QLrAuoC7ALtAu4C7QLvAu4C8ALvAvEC7wLtAvEC8gLzAvQC8wL1AvQCXgD2AvcC9gL4AvcC+QL6AuQC+gLjAuQC6QL5AusC+QLkAusC8gLcAvsC3ALeAvsC8AL8Au8C/AL9Au8C/gLuAv0C7gLvAv0C/QL/Av4C/wIAA/4C/AIBA/0CAQP/Av0CAgPeAQMD3gHcAQMDBAPWAQUD1gHUAQUDyAHHAQYDxwEHAwYD1gEEAwgDBAMJAwgDCgMLAwIDCwPeAQIDDAMNAw4DDQMPAw4DEAMRAxIDEQMTAxIDFAMVAxYDFQMXAxYDFgMDAhQDAwLfARQDGAPIARkDyAEGAxkD0AHPARoDzwEbAxoDHAPQAR0D0AEaAx0DHgMfAyADHwMhAyADGgMbAyIDGwMjAyIDHQMaAyQDGgMiAyQDDwMlAx4DJQMfAx4DDQMmAw8DJgMlAw8DJwMlAygDJQMmAygDEgMTAykDEwMqAykDEwMrAyoDKwMsAyoDEQMtAxMDLQMrAxMDLgMvAzADLwMxAzAD+wEvA/wBLwMuA/wBMgPKARgDygHIARgDygEyA8wBMgMzA8wBNAM1A5oCNQOZApoCNgObAjUDmwKZAjUDNwOcAjYDnAKbAjYDsgIVAjgDFQKsAjgDsgI4A7UCOAM5A7UCNwM2AzoDNgM7AzoDPAM9A9UBPQPXAdUB1QHWATwD1gEIAzwDfwI+A30CPgM/A30CQANBA38CQQM+A38CxQJCA8cCQgNDA8cCRANCA7kCQgPFArkCRQNEAwkCRAO5AgkCCQILAkUDCwJGA0UDRwNIA30CSAN+An0CSQNKA0sDSgNMA0sDTQPrAegB6wHqAegB6wFOA+0BTgNPA+0B7QFPA0kDTwNKA0kD7AHtAVAD7QFJA1ADAAIFAhQDBQIVAxQD/gH/AQIC/wFRAwIC/gEAAt8BAAIUA98BBQIAAgYCAAIBAgYCBwJSAwUCUgMVAwUCUwM/A1QDPwM+A1QDVQNDA1YDQwNCA1YDQgNEA1YDRANXA1YDRANFA1cDRQNYA1cDRQNGA1gDRgNZA1gDWgNbA1MDWwM/A1MDTwFNAVwDTQFdA1wDXgNVAV8DVQFTAV8DXwNTAWADUwFZAWADYANZAWEDWQFXAWEDYQNXAWIDVwFbAWIDXANjA08BYwNcAU8BZANlA7kBZQNmA7kBuQFmA7oBZgNnA7oBaANpA2oDaQNrA2oDawNsA2oDbANtA2oDbANuA20DbgNvA20DbgNwA28DcANxA28DcgNzA2QDcwNlA2QD6wFNA04DTQN0A04DMQB1A3YDdgMuADEANQB3A3gDeAMyADUAMgB4A3kDeQM2ADIANgB5A3oDegM5ADYAegN7AzkAewM7ADkAfAN9AzwAfQM9ADwAQQBAAH4DQAB/A34DfQOAAz0AgANhAj0AfgOBA0EAgQOfAkEAgAOCA2ECggNfAmECgwOEA4UDhAN2AoUDhgNzA4cDcwOIA4cDiQOEA2UDhANmA2UDdwJ2AokDdgKEA4kDdwKJA4oDiQOGA4oDiQNlA4YDZQNzA4YDiwOMA24DjANwA24D+wH5AYsD+QGMA4sDjQOOA48DjgMxA48DaQONA2sDjQOPA2sDbANrA5ADawOPA5ADkAOPAy8DjwMxAy8DkAOLA2wDiwNuA2wDLwP7AZAD+wGLA5ADkQOMAZIDjAGKAZIDkgOKAZMDigGOAZMDkgOUA5EDlAOVA5EDkwOWA5IDlgOUA5IDlwOYA5kDmAOaA5kDlwOZA5sDmQOcA5sDnQOeA58DngOgA58DnQO2AZ4DtgGYAZ4DnwOhA50DoQOiA50DtgGdA7gBnQOiA7gBtgG1AZgBtQGXAZgBnwOgA6MDoAOkA6MDpQOmA5UDpgORA5UDowOnA58DpwOhA58DwAGlAcEBpQGmAcEBowGoA6QBqAOpA6QBqgOrA5wDqwObA5wDrANkA7sBZAO5AbsBaANqA60DagOuA60DrgNqA68DagNtA68DbQNvA68DbwOwA68DbwNxA7ADcQOxA7ADsgNyA6wDcgNkA6wDXQOzA4ABswOCAYABtANrAbUDawF9AbUDtQN9AbYDfQF+AbYDcQG3A3MBtwO4A3MBdQG5A3EBuQO3A3EBugNsAbQDbAFrAbQDfwFsAbsDbAG6A7sDtQO8A7QDvAO9A7QDvAO1A74DtQO2A74DQwG4A0UBuAO3A0UBRQG3A0sBtwO5A0sBvQNJAbQDSQG6A7QDugNJAbsDSQFHAbsDvQNmAUkBZgFIAUkBvgNjAbwDYwFiAbwDvANiAb0DYgFmAb0DvwOlAMADpQCjAMADpwClAMEDpQC/A8EDwgOrAMMDqwCpAMMDrQCrAMQDqwDCA8QDrwCtAMUDrQDEA8UDxQPGA68AxgOxAK8AwAOjAMcDowCzAMcDpAHIA6YByAPJA6YByAOkAcoDpAGpA8oDiQGLAZcDiwGYA5cDiQGXA40BlwObA40ByQOWAaYBlgHBAaYByQOeA5YBngOYAZYBoAPIA6QDyAPKA6QDyAOgA8kDoAOeA8kDwQGWAcMBlgGVAcMBigCiAIsAogCkAIsAiwCkAMsDpACmAMsDjACoAI0AqACqAI0AjQCqAI4AqgCsAI4ArACuAI4ArgCPAI4ArgCwAI8AsACQAI8AkQCyAIoAsgCiAIoAmgCbALUAmwC4ALUAwQCWAMMAlgCUAMMAlACVAMMAlQDEAMMAmwCdALgAnQC6ALgAnwCeAH4AngB/AH4AngCaAH8AmgC1AH8AzAMMAc0DDAELAc0DzgMNAcwDDQEMAcwDzwMPAdADDwEOAdAD0QMQAc8DEAEPAc8D0gMRAdEDEQEQAdED0wMSAdIDEgERAdIDzQMLAdQDCwETAdQD2wHdAcAC3QHDAsACwALBAtsBwQLVA9sBKwMtA7oCLQO7AroCLAMrA9ICKwO6AtIC3QLWA9IC1gMsA9ICKgMsA9cDLAPWA9cD3QHeAdgD3gELA9gD2QPaA9sD2gPcA9sD2wPcA90D3APeA90D3QPeA98D3gPgA98D3wPgA+ED4APiA+ED4wPkA+UD5APmA+UD5wPjA+gD4wPlA+gD6QPqA+gD6gPnA+gD6wPsA+0D7APuA+0D7wPwA/ED8APyA/ED8wP0A/UD9AP2A/UD9wPcA/gD3APaA/gD+QPeA/cD3gPcA/cD+gPgA/kD4APeA/kD+wPiA/oD4gPgA/oD5APjA/wD4wP9A/wD/QPjA/4D4wPnA/4D/gPnA/8D5wPqA/8D4gP7A+oD+wP/A+oD7AMABO4DAAQBBO4D8APvAwIE7wMDBAIE9APzAwQE8wMFBAQE8wMGBAUEBgQHBAUECAQJBAoECQQLBAoEDAQjAg0EIwIlAg0E+AMMBPcDDAQNBPcDDQQlAg4EJQKuAg4E9wMNBPkDDQQOBPkD+QMOBPoDDgQPBPoDDgSuAg8ErgKxAg8E+gMPBPsDDwQQBPsDDwSxAhAEsQK0AhAEIAMhAxEEIQMSBBEEEQQSBP0DEgT8A/0DEwQUBBEEFAQgAxEE/gMTBP0DEwQRBP0DFQS3AhMEtwIUBBME/wMVBP4DFQQTBP4DtwIVBLQCFQQQBLQC+wMQBP8DEAQVBP8D+AIWBPcCFgQXBPcCAAQXBAEEFwQWBAEE6ALqAhgE6gIZBBgEGAQZBAMEGQQCBAME7QLsAhoE7AIbBBoEGgQbBAUEGwQEBAUE8QLtAhwE7QIaBBwEBQQHBBoEBwQcBBoE9AL1Ah0E9QIeBB0ECQQIBB8ECAQgBB8EHwQgBNYDIATXA9YDIQQiBCMEIgQkBCMEJQR2A3UDdQMmBCUEfgN/AyQEfwMjBCQEJAQnBH4DJwSBA34DKAQpBCoEKQQrBCoEKgQrBCwEKwQtBCwELAQtBC4ELQQvBC4ELgQvBDAELwQxBDAEMgQzBDQEMwQ1BDQELAR5A3gDeAMqBCwELgR6A3kDeQMsBC4EMAR7A3oDegMuBDAENAR9A3wDfAMyBDQEKgR4A3cDdwMoBCoEKQQ2BCsENgQ3BCsEKwQ3BC0ENwQ4BC0ELQQ4BC8EOAQ5BC8ELwQ5BDEEOQQ6BDEEMwQ7BDUEOwQ8BDUEPQRUACEEVAAiBCEEIgQ+BCQEPgQnBCQEPwRABEEEQARCBEEEQwREBCkERAQ2BCkEJQQmBEUEJgRGBEUEwgLIAs4CyAJHBM4CSARJBEoESQRLBEoESgRLBEwESwRNBEwETgRPBFAETwRRBFAEUARRBFIEUQRTBFIEUgRTBFQEUwRVBFQEVgRXBFgEVwRZBFgEOAJIBDYCSARKBDYCTAQ7AkoEOwI2AkoEPgJOBDwCTgRQBDwCUgRBAlAEQQI8AlAEVARDAlIEQwJBAlIEWARZBCkCWQQnAikCVwJWBEUCVgRYBEUCSAQ4AloEOALQAloE1wLWAlsE1gJcBFsEKgJFAikCRQJYBCkC4QJdBOACXQReBOACSQIvAkcCLwIxAkcCUQJcBE8CXATWAk8CTwLWAlMC1gLYAlMCVQJfBCwCXwRgBCwCLAJgBC4CYARhBC4CMQIyAl4EMgLgAl4EXQROAl4ETgJLAl4EYARiBGEEYgRjBGEEZARWAmIEVgJGAmIEXwRkBGAEZARiBGAESAJAAkoCQAJCAkoCTAI9AkgCPQJAAkgCTQI/AkwCPwI9AkwCUAI3AlICNwI6AlICNwJQAjkCUAJUAjkCRAJjBEYCYwRiBEYCgQJlBIICZQRmBIICzQLLAr8CywK9Ar8C9AHzAWcE8wGEAmcEPgQiBFMAIgRUAFMAaARpBGsAaQRqAGsAyABqBMAAagTBAMAAvwDHAGwAxwBrBGwAlgBsBJcAbARtBJcAbABrBG0AawRuBG0AywNoBIsAaARrAIsAbQBuBJEAbgRvBJEAcARxBJMAcQSVAJMAlwBtBHoAbQR7AHoAcgRzBLIAcwSzALIAeQBwBHgAcASTAHgAaQTJAGoAyQC9AGoAxAB0BMUAdATGAMUABAF1BM0AdQTMAM0A/QB2BP4AdgR3BP4AzAB1BNUAdQR4BNUAeQR6BNYAegTOANYAegR7BM4AewTPAM4AfAR9BPoAfQT8APoA/gB3BN0AdwTeAN0AzwB7BAoBewR+BAoB3AB8BNsAfAT6ANsAfgR/BAoBfwQTAQoB1QB4BBoBeASABBoB/AB9BBcBfQQhARcBgASBBBoBgQQcARoBIgF5BBsBeQTWABsBHAGBBP0AgQR2BP0AggSDBDsBgwR4ATsBPAGEBD0BhASFBD0BdQGGBLkDhgSHBLkDQwFCAYgEQgFgAYgEiQSCBDkBggQ7ATkBPQGFBCcBhQQoAScBJgGJBCUBiQQ5ASUBXAGKBF0BigTwAV0BiwSMBEoBjARqAUoBjQSOBHMBjgRyAXMBgwSPBHgBjwR0AXgBjgSQBHIBkAR2AXIBjwSGBHQBhgR1AXQBdgGQBDwBkASEBDwBiwGMAZEEjAGSBJEErgGTBK8BkwSUBK8BqwOVBJsDlQSNAZsDlgSXBKoBlwSrAaoBrwGUBJMBlASUAZMBmASZBI4BmQSTA44BkgGWBJEBlgSqAZEBcgOyA5oEsgObBJoEnASdBJgDnQSaA5gDvwGrAZ4EqwGXBJ4ExAGfBK4BnwSTBK4BKAMmA6AEJgPZAaAEGwPNASMDzQGhBCMDzwHOARsDzgHNARsDywGhBMkBoQTNAckB0QGiBM8BogTOAc8BxwHOAQcDzgGiBAcDJgMNA9kBDQPaAdkB0wHYAdkB2AGgBNkBowTVAxED1QMtAxED1QOjBNsBowTcAdsBhQN2AqQEdgKlBKQESwOmBEkDpgRQA0kDRgRABI4CQASnBI4CUwLYAqgE2ALaAqgEqASpBFMCqQRUAlMCNQQ8BKoEPASrBKoErARAA4ACQAN/AoAC8QGCAq0EggKuBK0ErwSwBLEEkwKRApICRQRGBI0CRgSOAo0CkAKyBJICswS0BLEEmAKXAoUClwKGAoUCrAKGApwChgKXApwCtQSqBLYEqgSrBLYE8wK3BPUCtwS4BPUCuQS6BLsEugQeBLsE8wK8BLcEvQT8AvACvgSjBBADowQRAxADAwPcAb4E3AGjBL4EvwTaAQwD2gENAwwDBQPUAb8E1AHaAb8EnAI3A6wCNwM4A6wCOAM3AzkDNwM6AzkDRwNbA8AEWwPBBMAEVAM+A8IEPgNBA8IEwQRbA8MEWwNaA8MEXQNNAbMDTQFRAbMDigRcAcQEXAFjA8QEmgSIA3IDiANzA3IDhAODA2YDgwNnA2YDigOGA8UEhgOHA8UEpgOSBJEDkgSMAZEDmQTGBJMDxgSWA5MDYwOIAcQEiAHHBMQEhwTIBLkDyARLAbkDyQSNBLgDjQRzAbgDiATJBEMByQS4A0MByASLBEsBiwRKAUsBkQScBIsBnASYA4sBlQSYBI0BmASOAY0BbwRyBJEAcgSyAJEAxACVAHQElQBxBHQEwQBqBJYAagRsBJYAwQK7AtUDuwItA9UDygTLBMwEywTNBMwEywTKBLkEygS6BLkE9QK4BB4EuAS7BB4ENgRkADcEZABmADcENwRmADgEZgAQAjgEOAQQAjkEEAIUAjkEOQQUAjoEFAIgAjoEOwQeAjwEHgIcAjwEtgSrBM4EqwQaAs4EpwJWAD0EVgBUAD0EcQKMAqcEjAKOAqcERASFAjYEhQJkADYEzwRJBFoEzwTQBEkEqQTPAlQCzwI5AlQCvwK9AsECvQK7AsEC0QTSBJAC0gSyBJACRARDBNEEQwTSBNEE0QSYAkQEmAKFAkQEkAKPAtEEjwKYAtEE0wRNBNQETQRLBNQESQTQBEsE0ATUBEsE1QRTBNYEUwRRBNYETwTXBFEE1wTWBFEE2ARVBNUEVQRTBNUE2QQoAtoEKAInAtoE2gQnAtsEJwJZBNsE2gR5AtkEeQLcBNkE1QR7AtgEewLdBNgE1gR6AtUEegJ7AtUE1wR8AtYEfAJ6AtYEVwTeBFkE3gTbBFkE2wR4AtoEeAJ5AtoE0ASAAtQEgAJ+AtQE1AR+AtMEfgJIA9ME3gTfBNsE3wR4AtsEZwSEAuAEhALhBOAE4gTEAuMExALGAuMEzwSsBNAErASAAtAEyQLiBMgC4gTjBMgCBAIDAuQEAwLlBOQE5ATlBAkD5QQIAwkDDgINAuYEDQLnBOYE5gTnBAoD5wQLAwoD/AHoBP0B6ATpBP0BMwMyA+oEMgPrBOoE6wQuA+oELgMwA+oE6AT8AesE/AEuA+sEGAPoBDID6ATrBDID7ATtBDwD7QQ9AzwDPAMIA+wECAPlBOwEAwIWA+UEFgPsBOUE7gTnBLgC5wQNArgC4QSEAu8EhAKDAu8E6AQYA+kEGAMZA+kEFgMXA+wEFwPtBOwEmgLhBDQD4QTvBDQD2AMLA+4ECwPnBO4E4AThBJQC4QSaApQCRwTIAuMESQRIBFoElAKTAuAEsARmBGUE7wHwBO4B8AR0Au4B8ATxBHQC8QTyBHQC8QTwBPME8AT0BPME8gT1BHQC9QR1AnQC9gT3BPgE9wT5BPgE+gT7BPwE+wT9BPwE/AT9BP4E/QT/BP4E8gQABfUEAAUBBfUEAgX2BAMF9gT4BAMFrwQEBWYEZgSwBK8EZgQFBYICBQWuBIICLQKrAisCqwIzAisCBgUCBQcFAgUDBQcFAQUABfoEAAX7BPoECAX+BAkF/gT/BAkFiQKKAvYEigL3BPYECgULBQYFBgUJBQoF+wTxBP0E8QTzBP0E8QT7BPIE+wQABfIEBgULBYkCCwUMBYkC+QT3BA0F9wSKAg0FDgUPBWUCDwVmAmUCJgAnAFgCJwAEAFgCZwJoAmMCaAJkAmMCQQRCBBAFQgQRBRAFzgQaAhIFGgIZAhIFEgUZAmwCGQIdAmwCDwUxAGYCMQAwAGYCJQArACcAKwApACcAHAAeAFsCHgBcAlsCJwApAAQAKQAFAAQAYgI/AGECPwA9AGECAgAcAAAAHABbAgAAPAQcAqsEHAIaAqsEZgIwAGgCMABMAGgCUQBzAk8AcwJpAk8AgAN9AxMFfQM0BBMFTwBpAh4AaQJcAh4AJQBkAisAZAJLACsAXQBfAB0CXwBrAh0CJgRCBEYEQgRABEYEbwKIAnECiAKMAnECPwBiAlEAYgJzAlEATABLAGgCSwBkAmgC1AJtAtUCbQJrAtUC1QJrAt8CawLjAt8C9ALdAvIC3QLcAvICFAUVBR0EFQUWBR0E+gLiAuMC4gLfAuMC+wK8BPICvATzAvIC/wLlAgAD5QIXBQAD5QL/AuYC/wIBA+YC5gIBA+cCAQMYBecCDwUOBREFDgUQBREFDwURBXUDdQMxAA8FFQUUBRkFFAUaBRkFygQaBboEGgUUBboE3QL0AhYF9AIdBBYFugQUBR4EFAUdBB4EJgR1AxEFEQVCBCYENAQ1BBMFNQSqBBMFggOAAxsFgAMTBRsFGwUTBbUEEwWqBLUEHAWnBD8EpwRABD8E/AK9BAEDvQQYBQEDcAJxAhwFcQKnBBwFDQWKAm8CigKIAm8CWwQXBdcCFwXlAtcCXANdA4EBXQOAAYEBhAFeA4MBXgNfA4MBgwFfA4UBXwNgA4UBhQFgA4YBYANhA4YBhgFhA4cBYQNiA4cBYwNcA4gBXAOBAYgBuwGVA6wDlQOUA6wDpQOVA7wBlQO7AbwBrgOhA60DoQOnA60DrwOiA64DogOhA64DuAGiA7ADogOvA7ADsQO3AbADtwG4AbADsgOWA5sElgPGBJsElAOWA6wDlgOyA6wDwANPA78DTwNOA78DTgN0A78DdAPBA78DCAIGAsMDBgLCA8MDBgIBAsIDAQLEA8IDAQICAsQDAgLFA8QDAgJRA8UDUQPGA8UDHQVMA8cDTANKA8cDxwNKA8ADSgNPA8ADzQNTA8wDUwNUA8wDzANUA84DVAPCBM4D0ANVA88DVQNWA88DVgNXA88DVwPRA88DVwNYA9EDWAPSA9EDWANZA9IDWQPTA9IDwwRaAx4FWgPUAx4F1ANaA80DWgNTA80DiAFqAccEagGMBMcExwOzAB0FswBzBB0F1AMTAR4FEwF/BB4FHQMUBBwDFAS3AhwD7wFdAa0EXQHxAa0E9AQfBfMEHwUgBfME/QTzBP8E8wQgBf8ECgUJBSAFCQX/BCAFCAUJBQcFCQUGBQcFRwIxAksCMQJeBEsCXgBdAFwAXAD2Al4AxAGaA58EmgOdBJ8ExAG+AZoDvgGZA5oDvwGcA74BnAOZA74BngSqA78BqgOcA78BxQHAAcYBwAHCAcYBpQHAAaIBwAHFAaIBoAGjAaIBowGlAaIBowGgAagDoAG9AagDtwK2AhwDtgIhBRwDIAMUBCQDFAQdAyQD1wMiBSoDIgUpAyoD3QHYA8MC2APJAsMC4gTJAu4EyQLYA+4EuALEAu4ExALiBO4ExAK4AsUCuAK5AsUCXwBeAOQCXgDrAuQCXgD3AusC9wLqAusC9wIXBOoCFwQZBOoCAgQZBAAEGQQXBAAEAgQABPADAATsA/AD8APsA/ID7APrA/IDWAFZAVIBWQFTAVIBgwL1ASMF9QH2ASMF7wSDAiQFgwIjBSQFJAUlBe8EJQU0A+8ENQM0AyYFNAMlBSYFJgU7AzUDOwM2AzUD0gHQASEF0AEcAyEFdQInBeQBJwXmAeQBfQI/A0cDPwNbA0cD3wSlBHgCpQR2AngCigPcBHcC3AR5AncCdQL1BCcF9QQoBScF9QQBBSgFAQUpBSgFKgUpBfoEKQUBBfoEUAPdBOwB3QR7AuwBKwUqBfwEKgX6BPwELAUrBf4EKwX8BP4ELQUsBQgFLAX+BAgFLgUtBQcFLQUIBQcFBwUDBS4FAwUvBS4FAwX4BC8F+AQwBS8F+AT5BDAF+QQxBTAFMQX5BDIF+QQNBTIFbwJuAg0FbgIyBQ0FKQQoBEMEKAQzBUMENAXSBDMF0gRDBDMF0gQ0BbIEjQKLArMEhwK0BIsCtASzBIsCrwQMBQQFDAULBQQFCgUgBR8FHwU1BQoFrQT0BO8B9ATwBO8BrQSuBPQErgQfBfQENQUfBQUFHwWuBAUFNQUEBQsFCwUKBTUFZgQEBQUFBAU1BQUFtASHAgwFhwKJAgwFDAWvBLQErwSxBLQEiQL2BAYF9gQCBQYFJQMnAx8DJwMiBR8D1wMhAyIFIQMfAyIFIQPXAxIE1wMgBBIEEgQgBPwDIAQIBPwDCgTkAwgE5AP8AwgE5AMKBOYDCgQ2BeYDDgMPAzcFDwMeAzcFIAMkAx4DJAM3BR4DFgUfBN0CHwTWA90CFQUJBBYFCQQfBBYFCQQVBQsEFQUZBQsE4QPiA+kD4gPqA+kD9QM4BfMDOAUGBPMDOQU2BQsENgUKBAsEOgU7BRoFOwUZBRoFzAQ6BcoEOgUaBcoEOwU5BRkFOQULBBkFPAU9BT4FPQU/BT4FPgU/BUAFPwVBBUAFQAVBBUIFQgVBBUMFQwVBBUQFQQVFBUQFRAVFBUYFRQVHBUYFRgVHBUgFSAVHBUkFRwVKBUkFSQVKBUsFSwVKBUwFTAVKBU0FSgVOBU0FTQVOBU8F9gH3AfoB9wH4AfoB+gH9AfYB/QEjBfYB/QHpBCMF6QQkBSMF4gHgAY4D4AExA44DBAIwA+ABMAMxA+ABMAMEAuoEBALkBOoEDAIKAlIDCgIVA1IDDgIXAwoCFwMVAwoCFwMOAu0EDgLmBO0EigPFBOYBxQTlAeYB5gEnBYoDJwXcBIoDJwUoBdwEKAXZBNwEKAUpBdkEKQUoAtkEpASlBKYEpQRQA6YE3QRQA98EUAOlBN8E2ATdBN4E3QTfBN4EVQTYBFcE2ATeBFcERwPABOkBwATnAekBSANHA3wCRwPpAXwC0wRIA9cESAN8AtcETQTTBE8E0wTXBE8ECQMzA+QEMwPqBOQEBAPMAQkDzAEzAwkDCgM9A+YEPQPtBOYEAgPXAQoD1wE9AwoD6QQZAyQFGQMlBSQFGQMGAyUFBgMmBSUFBgMHAyYFBwM7AyYFBwOiBDsDogQ6AzsDOQM6A9EBOgOiBNEB0QHSATkD0gG1AjkDtgK1AiEFtQLSASEFBQPLAQQDywHMAQQDoQTLAb8EywEFA78EIwOhBAwDoQS/BAwDIgMjAw4DIwMMAw4DJAMiAzcFIgMOAzcFAwPYAQID2AHXAQIDvgSgBAMDoATYAQMDoAS+BCgDvgQQAygDEgMnAxADJwMoAxADIgUnAykDJwMSAykDTARNBE4ETQRPBE4EOwJMBD4CTAROBD4CPgI/AjsCPwI6AjsCUgI6Ak0COgI/Ak0CTQJOAlICTgJRAlICXARRAl0EUQJOAl0EWwRcBOECXARdBOEC4QLiAlsE4gIXBVsEAAMXBfoCFwXiAvoC/gIAA/kCAAP6AvkC7gL+AukC/gL5AukC7gLpAuwC6QLoAuwCGAQbBOgCGwTsAugCGwQYBAQEGAQDBAQE7wP0AwME9AMEBAME9APvA/YD7wPxA/YDRAIqAisFKgIqBSsFYwREAiwFRAIrBSwFYQRjBC0FYwQsBS0FLgJhBC4FYQQtBS4FLgUvBS4CLwUtAi4CLwUwBS0CMAWrAi0CMAUxBasCMQWlAqsCMgVZADEFWQClAjEFbgJXADIFVwBZADIFcAJVAG4CVQBXAG4CHAVTAHACUwBVAHACPwQ+BBwFPgRTABwFQQQnBD8EJwQ+BD8EJwRBBIEDQQQQBYEDDgWfAhAFnwKBAxAFZQJKAA4FSgCfAg4FSgBlAkgAZQJnAkgASABnAqMCZwJjAqMCJACdAmMCnQKjAmMCJgCeAiQAngKdAiQAngImAKkCJgBYAqkCqAKpAlkCqQJYAlkCqgKoAloCqAJZAloCWgJdAqoCXQIgAKoCXQJeAiAAXgIhACAAXgJqAiEAagKgAiEAcgKiAmoCogKgAmoCYAJCAHICQgCiAnICQgBgAkAAYAJfAkAAggN/A18CfwNAAF8CzgSnArYEpwI9BLYEbAJtAhgCbQKmAhgCMAIvAjQCLwJVAjQCVARVBFYEVQRXBFYEQwJUBFcCVARWBFcCQgJDAlYCQwJXAlYCSgJCAmQEQgJWAmQESQJKAl8ESgJkBF8ELwJJAlUCSQJfBFUCNAI1AjACNQLUAjACbQLUAqYC1AI1AqYCFwISBRgCEgVsAhgCpwLOBBcCzgQSBRcCIQS1BD0EtQS2BD0EIwQbBSEEGwW1BCEEfwOCAyMEggMbBSMEKQUqBSgCKgUqAigC";
const H3=(()=>{
 let ok=false;try{const c=document.createElement('canvas');ok=!!(window.THREE&&window.WebGLRenderingContext&&(c.getContext('webgl')||c.getContext('experimental-webgl')))}catch(e){}
 if(!ok)return{ok:false,lay(){return false},run(){}};
 let IM=null;const boot=()=>{const T=window.THREE;
 const V=(x=0,y=0,z=0)=>new T.Vector3(x,y,z),PI=Math.PI,ss=x=>x<=0?0:x>=1?1:x*x*(3-2*x),lerp=(a,b,u)=>a+(b-a)*u,cl=(x,a,b)=>x<a?a:x>b?b:x;
 const mk=(w,h,f)=>{const c=document.createElement('canvas');c.width=w;c.height=h;f(c.getContext('2d'),w,h);return c};
 const tex=(c,srgb,rx=1,ry=1)=>{const t=new T.CanvasTexture(c);t.wrapS=t.wrapT=T.RepeatWrapping;t.repeat.set(rx,ry);t.anisotropy=8;t.flipY=false;if(srgb)t.encoding=T.sRGBEncoding;return t};
 let sd=19;const rn=()=>(sd=sd*16807%2147483647)/2147483647;
 /* value noise in 3D, for the baked mottling */
 const hsh=(x,y,z)=>{let h=(x*374761393+y*668265263+z*1274126177)|0;h=Math.imul(h^(h>>>13),1274126177);return((h^(h>>>16))>>>0)/4294967296};
 const vn=(x,y,z)=>{const X=Math.floor(x),Y=Math.floor(y),Z=Math.floor(z),u=x-X,v=y-Y,w=z-Z,a=u*u*(3-2*u),b=v*v*(3-2*v),c=w*w*(3-2*w);
  const l=(i,j,k)=>hsh(X+i,Y+j,Z+k);return lerp(lerp(lerp(l(0,0,0),l(1,0,0),a),lerp(l(0,1,0),l(1,1,0),a),b),lerp(lerp(l(0,0,1),l(1,0,1),a),lerp(l(0,1,1),l(1,1,1),a),b),c)};

 /* ---------- unpack the hand ---------- */
 const raw=Uint8Array.from(atob(HANDB),c=>c.charCodeAt(0)),dv=new DataView(raw.buffer),n0=HANDM.n,m0=HANDM.m;let o=0;
 const P0=new Float32Array(n0*3),U0=new Float32Array(n0*2),JI0=new Uint8Array(n0*4),JW0=new Float32Array(n0*4),IX0=new Uint32Array(m0);
 for(let i=0;i<n0*3;i++){const k=i%3;P0[i]=HANDM.mn[k]+dv.getUint16(o,true)/65535*(HANDM.mx[k]-HANDM.mn[k]);o+=2}
 for(let i=0;i<n0*2;i++){U0[i]=dv.getUint16(o,true)/65535;o+=2}
 for(let i=0;i<n0*4;i++)JI0[i]=raw[o++];
 for(let i=0;i<n0;i++){let s=0;for(let k=0;k<4;k++)s+=raw[o+k];for(let k=0;k<4;k++)JW0[i*4+k]=raw[o+k]/(s||1);o+=4}
 for(let i=0;i<m0;i++){IX0[i]=dv.getUint16(o,true);o+=2}
 const JN=HANDM.j.map(r=>r[0]),JX={};JN.forEach((k,i)=>JX[k]=i);const NJ=JN.length;
 const BP=HANDM.j.map(r=>V(r[1],r[2],r[3])),BQ=HANDM.j.map(r=>new T.Quaternion(r[4],r[5],r[6],r[7]).normalize());
 const AX=BQ.map(q=>[V(1,0,0).applyQuaternion(q),V(0,1,0).applyQuaternion(q),V(0,0,1).applyQuaternion(q)]);
 const par=k=>k==='w'?null:k[1]==='0'?'w':k[0]+(+k[1]-1),kid=k=>k==='w'||k[1]==='4'||k==='t3'?null:k[0]+(+k[1]+1);
 const BM=BP.map((p,j)=>new T.Matrix4().compose(p,BQ[j],V(1,1,1))),BMI=BM.map(m=>m.clone().invert());
 const REL=JN.map((k,j)=>k==='w'?null:BMI[JX[par(k)]].clone().multiply(BM[j]));
 const jw=k=>BP[JX[k]];
 /* normals with the UV seams welded, so the skin shades as one surface */
 const weld=(P,IX,nv)=>{const key=new Map(),g=new Int32Array(nv);for(let i=0;i<nv;i++){const k=Math.round(P[i*3]*400)+','+Math.round(P[i*3+1]*400)+','+Math.round(P[i*3+2]*400);let q=key.get(k);if(q==null){q=key.size;key.set(k,q)}g[i]=q}
  const A=new Float32Array(key.size*3);for(let t=0;t<IX.length;t+=3){const a=IX[t]*3,b=IX[t+1]*3,c=IX[t+2]*3,ux=P[b]-P[a],uy=P[b+1]-P[a+1],uz=P[b+2]-P[a+2],wx=P[c]-P[a],wy=P[c+1]-P[a+1],wz=P[c+2]-P[a+2],nx=uy*wz-uz*wy,ny=uz*wx-ux*wz,nz=ux*wy-uy*wx;
   for(const v of[IX[t],IX[t+1],IX[t+2]]){const q=g[v]*3;A[q]+=nx;A[q+1]+=ny;A[q+2]+=nz}}
  const N=new Float32Array(nv*3);for(let i=0;i<nv;i++){const q=g[i]*3,l=Math.hypot(A[q],A[q+1],A[q+2])||1;N[i*3]=A[q]/l;N[i*3+1]=A[q+1]/l;N[i*3+2]=A[q+2]/l}return N};
 const N0=weld(P0,IX0,n0);
 /* one level of Phong tessellation: each edge's midpoint is pulled onto the average of the two tangent planes, so silhouettes round off */
 const subdiv=(P,N,U,JI,JW,IX)=>{const nP=Array.from(P),nN=Array.from(N),nU=Array.from(U),nJ=Array.from(JI),nW=Array.from(JW),out=[],mid=new Map();
  const get=(a,b)=>{const key=a<b?a*65536+b:b*65536+a;let r=mid.get(key);if(r!=null)return r;
   const A=a*3,B=b*3,qx=(P[A]+P[B])/2,qy=(P[A+1]+P[B+1])/2,qz=(P[A+2]+P[B+2])/2;let px=0,py=0,pz=0;
   for(const S of[A,B]){const d=(qx-P[S])*N[S]+(qy-P[S+1])*N[S+1]+(qz-P[S+2])*N[S+2];px+=(qx-d*N[S])/2;py+=(qy-d*N[S+1])/2;pz+=(qz-d*N[S+2])/2}
   r=nP.length/3;nP.push(lerp(qx,px,.75),lerp(qy,py,.75),lerp(qz,pz,.75));const nx=N[A]+N[B],ny=N[A+1]+N[B+1],nz=N[A+2]+N[B+2],l=Math.hypot(nx,ny,nz)||1;nN.push(nx/l,ny/l,nz/l);
   nU.push((U[a*2]+U[b*2])/2,(U[a*2+1]+U[b*2+1])/2);const W={};for(const v of[a,b])for(let k=0;k<4;k++){const j=JI[v*4+k];W[j]=(W[j]||0)+JW[v*4+k]/2}
   const E=Object.entries(W).sort((x,y)=>y[1]-x[1]).slice(0,4),s=E.reduce((x,e)=>x+e[1],0)||1;for(let k=0;k<4;k++){nJ.push(E[k]?+E[k][0]:0);nW.push(E[k]?E[k][1]/s:0)}mid.set(key,r);return r};
  for(let t=0;t<IX.length;t+=3){const a=IX[t],b=IX[t+1],c=IX[t+2],ab=get(a,b),bc=get(b,c),ca=get(c,a);out.push(a,ab,ca,ab,b,bc,ca,bc,c,ab,bc,ca)}
  return{P:new Float32Array(nP),N:new Float32Array(nN),U:new Float32Array(nU),JI:new Uint16Array(nJ),JW:new Float32Array(nW),IX:new Uint32Array(out)}};
 const S1=subdiv(P0,N0,U0,JI0,JW0,IX0),N1=weld(S1.P,S1.IX,S1.P.length/3);
 const geo=new T.BufferGeometry();geo.setIndex(new T.BufferAttribute(S1.IX,1));geo.setAttribute('position',new T.BufferAttribute(S1.P,3));geo.setAttribute('normal',new T.BufferAttribute(N1,3));
 geo.setAttribute('uv',new T.BufferAttribute(S1.U,2));geo.setAttribute('skinIndex',new T.BufferAttribute(S1.JI,4));geo.setAttribute('skinWeight',new T.BufferAttribute(S1.JW,4));geo.computeBoundingSphere();
 /* how thick each bone's flesh is: the distance from its axis to the skin, for nails and contact */
 const RAD=new Float32Array(NJ);{const L=Array.from({length:NJ},()=>[]);for(let i=0;i<n0;i++){let jd=JI0[i*4],wm=JW0[i*4];for(let k=1;k<4;k++)if(JW0[i*4+k]>wm){wm=JW0[i*4+k];jd=JI0[i*4+k]}
   const a=BP[jd],c=kid(JN[jd]);if(!c)continue;const b=jw(c),ab=b.clone().sub(a),p=V(P0[i*3],P0[i*3+1],P0[i*3+2]),u=cl(p.clone().sub(a).dot(ab)/ab.lengthSq(),0,1);L[jd].push(p.distanceTo(a.clone().addScaledVector(ab,u)))}
  L.forEach((l,j)=>{l.sort((x,y)=>x-y);RAD[j]=l.length?l[Math.floor(l.length*.6)]:1})}
 const YV=new Float32Array(n0*3);for(let i=0;i<n0;i++){let x=0,y=0,z=0;for(let k=0;k<4;k++){const w=JW0[i*4+k],Y=AX[JI0[i*4+k]][1];x+=w*Y.x;y+=w*Y.y;z+=w*Y.z}const l=Math.hypot(x,y,z)||1;YV[i*3]=x/l;YV[i*3+1]=y/l;YV[i*3+2]=z/l}
 const bindMesh=new T.Mesh(geo,new T.MeshBasicMaterial({side:T.DoubleSide})),rc=new T.Raycaster();
 const hit=(p,d)=>{rc.set(p,d);rc.far=10;const h=rc.intersectObject(bindMesh)[0];return h?{p:h.point,n:h.face.normal.clone()}:null};
 /* nails sit from the true end of each finger: the flesh runs on past the tip joint, so it is measured, and the plate stops a few mm short of it */
 const NAIL={};for(const c of'imrpt'){const d=JX[c==='t'?'t2':c+'3'],tp=JX[c==='t'?'t3':c+'4'],L=BP[d].distanceTo(BP[tp]),Za=AX[d][2],H=hit(BP[tp].clone().addScaledVector(Za,-3),Za),X=H?H.p.distanceTo(BP[tp]):.4,E=L+X,nl=c==='t'?1.38:E*.5;
  NAIL[d]={L,X,s1:E-(c==='t'?.2:.15),s0:E-(c==='t'?.2:.15)-nl,hw:RAD[d]*(c==='t'?.66:.66)}}

 /* ---------- skin, baked into the hand's UV layout ---------- */
 const TS=1024,wr=JX.w,[WX,WY,WZ]=AX[wr],PW=BP[wr];
 /* palm lines in wrist coordinates: u across the palm toward the thumb, v from the wrist toward the fingers (cm) */
 const PL=[[[[-3.7,7.0],[-2.2,7.2],[-.9,7.6],[.3,8.1],[.9,8.5]],.55,.032],[[[2.9,7.5],[1.7,7.0],[.3,6.5],[-1.2,6.0],[-2.7,5.5]],.5,.03],[[[2.8,7.3],[2.0,6.2],[1.4,4.8],[1.0,3.2],[.95,1.8],[1.1,.6]],.6,.032],
  [[[-2.4,-.1],[0,-.25],[2.3,-.1]],.4,.026],[[[-2.2,.55],[0,.45],[2.2,.6]],.28,.022],[[[-1.6,2.5],[-1.4,4.0],[-1.0,5.6]],.18,.02]];
 /* veins and tendons on the back of the hand, same coordinates */
 const VE=[[[1.9,-.4],[2.3,1.5],[2.1,3.2],[1.5,5.0],[1.2,6.6]],[[-1.8,-.4],[-1.6,1.8],[-1.2,3.6],[-.4,5.6],[-.3,7.4]],[[-1.4,3.4],[-.3,3.7],[1.0,4.1],[2.1,3.6]],[[-2.6,.2],[-2.8,2.6],[-2.6,5.0],[-2.4,6.8]]];
 const TE=[[2.35,9.1],[.2,9.2],[-1.8,8.5],[-3.4,7.4]].map(e=>[[0,-.3],[e[0]*.5,4.5],e]);
 const dSeg=(u,v,L)=>{let d=1e9;for(let i=0;i<L.length-1;i++){const[ax,ay]=L[i],[bx,by]=L[i+1],ex=bx-ax,ey=by-ay,t=cl(((u-ax)*ex+(v-ay)*ey)/(ex*ex+ey*ey),0,1),dx=u-ax-ex*t,dy=v-ay-ey*t;d=Math.min(d,dx*dx+dy*dy)}return Math.sqrt(d)};
 const CH={i:'i',m:'m',r:'r',p:'p',t:'t'},KN=[];/* creases: joint, dorsal wrinkles, palmar lines */
 for(const c of'imrp'){KN.push([c+'1',3,[1.35],.034,.6],[c+'2',5,[-.04,.12],.03,1],[c+'3',4,[.03],.024,.8])}
 KN.push(['t1',4,[.25],.03,.8],['t2',7,[-.02,.16],.03,1.15]);
 const shade=(px,py,pz,nx,ny,nz,jd,dn,out)=>{const k=JN[jd],c=k[0];
  const qx=px-PW.x,qy=py-PW.y,qz=pz-PW.z,u=qx*WX.x+qy*WX.y+qz*WX.z,v=-(qx*WZ.x+qy*WZ.y+qz*WZ.z),dw=nx*WY.x+ny*WY.y+nz*WY.z;
  const pal=ss((.2-dn)/.65);let r=lerp(182,206,pal),g=lerp(134,156,pal),b=lerp(108,134,pal),h=.5,ro=lerp(.5,.6,pal);
  const m1=vn(px*1.3,py*1.3,pz*1.3)-.5,m2=vn(px*4.1+7,py*4.1,pz*4.1)-.5;r*=1+.07*m1+.03*m2;g*=1+.05*m1+.03*m2;b*=1+.04*m1+.025*m2;
  /* freckles and small marks on the back of the hand, sparse */
  if(dn>.3){const f=vn(px*9,py*9+3,pz*9);if(f>.86){const a=(f-.86)*3;r-=24*a;g-=30*a;b-=28*a}}
  let red=0;
  for(const[jk,nk,pl,pw,dep]of KN){if(jk[0]!==c&&!(c==='w'&&jk[1]==='1')&&!(jk[1]==='1'&&k===jk[0]+'0'))continue;const J=JX[jk],[Xa,,Za]=AX[J],P=BP[J],ex=px-P.x,ey=py-P.y,ez=pz-P.z,s=-(ex*Za.x+ey*Za.y+ez*Za.z),lat=ex*Xa.x+ey*Xa.y+ez*Xa.z,rw=RAD[J]||.8;
   if(Math.abs(s)>2||Math.abs(lat)>rw*1.6)continue;const dnJ=nx*AX[J][1].x+ny*AX[J][1].y+nz*AX[J][1].z;
   if(dnJ>.05){const sp=jk[1]==='1'?.11:.075,c0=jk[1]==='1'?-.1:.06,fl=ss((rw*1.05-Math.abs(lat))/(rw*.6))*ss((dnJ-.05)/.35);
    for(let i=0;i<nk;i++){const si=c0+(i-(nk-1)/2)*sp*(1+.25*Math.sin(i*3.7))+.45*lat*lat/rw+.025*Math.sin(lat*7+i*2.1),w=.014+.006*(i%2),br=ss(vn(lat*6+i*5,s*3,i)*1.6-.35),e=Math.exp(-(((s-si)/w)**2))*fl*dep*br*(1-Math.abs(i-(nk-1)/2)/nk);h-=.22*e;r-=24*e;g-=30*e;b-=27*e}
    red+=.45*Math.exp(-(s*s+lat*lat*.6)/(jk[1]==='1'?.6:.28))*ss((dnJ-.1)/.4)*(jk[1]==='1'?.6:1)}
   if(dnJ<-.2){const fl=ss((-dnJ-.2)/.4)*ss((rw*1.1-Math.abs(lat))/(rw*.4));for(const pc of pl){const e=Math.exp(-(((s-pc-.03*lat*lat)/pw)**2))*fl;h-=.3*e;r-=30*e;g-=38*e;b-=34*e;h+=.08*Math.exp(-(((s-pc-pw*1.6)/pw)**2))*fl}}}
  /* fingertips and the pad of the thumb flush red */
  if(k[1]==='3'||k==='t2'||k[1]==='4'||k==='t3'){const N=NAIL[JX[c==='t'?'t2':c+'3']],P=BP[JX[c==='t'?'t2':c+'3']],Za=AX[JX[c==='t'?'t2':c+'3']][2],s=-((px-P.x)*Za.x+(py-P.y)*Za.y+(pz-P.z)*Za.z);red+=.4*ss((s-N.s0)/(N.s1-N.s0+.3))*(1-ss((dn-.3)/.5)*.5)}
  /* palm lines */
  if(dw<-.25&&(c==='w'||k[1]==='0'||k==='t0'||k==='t1')){const fl=ss((-dw-.25)/.35);for(const[L,a,w]of PL){const d=dSeg(u,v,L),e=Math.exp(-((d/w)**2))*fl*a;h-=.34*e;r-=34*e;g-=42*e;b-=38*e;h+=.06*Math.exp(-(((d-w*1.8)/w)**2))*fl*a}
   for(let i=0;i<5;i++){const L=[[-3+i*1.3,1.2+i*.7],[-2.4+i*1.2,2.4+i*.6]];const e=Math.exp(-((dSeg(u,v,L)/.018)**2))*fl*.25;h-=.15*e}}
  /* the back of the hand: veins a touch blue and raised, tendons as soft ridges */
  if(dw>.2&&(c==='w'||k[1]==='0'||k==='t0')){const fl=ss((dw-.2)/.4);for(const L of VE){const d=dSeg(u,v,L),e=Math.exp(-((d/.2)**2))*fl;h+=.12*e;r-=10*e;g-=8*e;b+=3*e}
   for(const L of TE){const d=dSeg(u,v,L),e=Math.exp(-((d/.28)**2))*fl*ss((v-2)/3);h+=.08*e;r+=4*e;g+=3*e;b+=2*e}}
  /* fine hair, sparse and short, lying toward the fingers: the back of the wrist and hand, and the back of the thumb's first phalanx */
  {let fu=null;if(dw>.3&&(c==='w'||k[1]==='0'))fu=[u,v,ss((dw-.3)/.3)*ss((7.5-v)/2)];
   else if(k==='t1'){const J=JX.t1,[Xa,Ya,Za]=AX[J],P=BP[J],ex=px-P.x,ey=py-P.y,ez=pz-P.z,dnJ=nx*Ya.x+ny*Ya.y+nz*Ya.z;if(dnJ>.3)fu=[ex*Xa.x+ey*Xa.y+ez*Xa.z,-(ex*Za.x+ey*Za.y+ez*Za.z)+20,ss((dnJ-.3)/.3)*.8]}
   if(fu){const[hu,hv,hk]=fu,cs=.21,cu=Math.floor(hu/cs),cv=Math.floor(hv/cs);let e=0;for(let a=-1;a<=1;a++)for(let bb=-2;bb<=0;bb++){const I=cu+a,Jc=cv+bb,hh=x=>{const s=Math.sin(I*127.1+Jc*311.7+x*74.7)*43758.5453;return s-Math.floor(s)};if(hh(5)>.5)continue;
     const ru=(I+hh(1))*cs,rv=(Jc+hh(2))*cs,an=PI/2+(hh(3)-.5)*.7,L=.16+.14*hh(4),dx=Math.cos(an),dy=Math.sin(an),tt=cl((hu-ru)*dx+(hv-rv)*dy,0,L),qx=hu-ru-dx*tt,qy=hv-rv-dy*tt,dd=Math.hypot(qx,qy);e=Math.max(e,Math.exp(-((dd/.006)**2))*(1-.7*tt/L))}
    e*=hk*.45;r-=40*e;g-=44*e;b-=40*e;h+=.03*e}}
  /* nails: the plate on the fingers is painted (only their edges show); on the thumb the bed under the real plate, and the folds round it */
  const nj=JX[c==='t'?'t2':c+'3'];if((k[1]==='3'||k[1]==='4'||k==='t2'||k==='t3')&&NAIL[nj]){const N=NAIL[nj],P=BP[nj],[Xa,Ya,Za]=AX[nj],ex=px-P.x,ey=py-P.y,ez=pz-P.z,s=-(ex*Za.x+ey*Za.y+ez*Za.z),lat=ex*Xa.x+ey*Xa.y+ez*Xa.z,dnN=nx*Ya.x+ny*Ya.y+nz*Ya.z;
   if(dnN>.15){const ln=Math.abs(lat)/N.hw,sb=N.s0+.25*N.L*ln*ln,inside=ln<1&&s>sb&&s<N.s1,ed=Math.min(1-ln,s-sb);
    if(inside){if(c==='t'){r=lerp(r,214,.5);g=lerp(g,150,.5);b=lerp(b,140,.5)}else{const lu=s<sb+.18*N.L?.5:0,fe=s>N.s1-.09*N.L;r=fe?236:lerp(226,240,lu);g=fe?222:lerp(170,212,lu);b=fe?206:lerp(160,200,lu);h+=.25;ro=.28}}
    const fold=Math.exp(-((ed/.05)**2))*(ln<1.25&&s>sb-.16&&s<N.s1+.02?1:0),rid=Math.exp(-(((ed+.07)/.05)**2))*(ln<1.4&&s>sb-.2&&s<N.s1?1:0);r-=14*fold;g-=20*fold;b-=18*fold;h-=.12*fold;h+=.1*rid;r+=6*rid;g+=4*rid;b+=4*rid;
    if(!inside&&s<sb&&s>sb-.12&&ln<1){const cu=ss((s-sb+.12)/.12);r+=14*cu;g+=12*cu;b+=12*cu}}}
  r+=20*red;g-=7*red;b-=4*red;out[0]=cl(r,0,255);out[1]=cl(g,0,255);out[2]=cl(b,0,255);out[3]=cl(h*255,0,255);out[4]=cl(ro*255,0,255)};
 const bake=()=>{const C=new Uint8Array(TS*TS*4),H=new Uint8Array(TS*TS*4),F=new Uint8Array(TS*TS),o=[0,0,0,0,0];
  for(let t=0;t<m0;t+=3){const a=IX0[t],b=IX0[t+1],c=IX0[t+2],ax=U0[a*2]*TS,ay=U0[a*2+1]*TS,bx=U0[b*2]*TS,by=U0[b*2+1]*TS,cx=U0[c*2]*TS,cy=U0[c*2+1]*TS,ar=(bx-ax)*(cy-ay)-(by-ay)*(cx-ax);if(Math.abs(ar)<1e-9)continue;
   const W={};for(const v of[a,b,c])for(let k=0;k<4;k++){const j=JI0[v*4+k];W[j]=(W[j]||0)+JW0[v*4+k]}let jd=0,wm=-1;for(const j in W)if(W[j]>wm){wm=W[j];jd=+j}
   const x0=Math.max(0,Math.floor(Math.min(ax,bx,cx))),x1=Math.min(TS-1,Math.ceil(Math.max(ax,bx,cx))),y0=Math.max(0,Math.floor(Math.min(ay,by,cy))),y1=Math.min(TS-1,Math.ceil(Math.max(ay,by,cy)));
   for(let y=y0;y<=y1;y++)for(let x=x0;x<=x1;x++){const X=x+.5,Y=y+.5;let l1=((bx-X)*(cy-Y)-(by-Y)*(cx-X))/ar,l2=((cx-X)*(ay-Y)-(cy-Y)*(ax-X))/ar,l3=1-l1-l2;if(l1<-.02||l2<-.02||l3<-.02)continue;
    const q=y*TS+x;if(F[q])continue;F[q]=1;const A=a*3,B=b*3,Cc=c*3;
    let nx=N0[A]*l1+N0[B]*l2+N0[Cc]*l3,ny=N0[A+1]*l1+N0[B+1]*l2+N0[Cc+1]*l3,nz=N0[A+2]*l1+N0[B+2]*l2+N0[Cc+2]*l3;const nl=Math.hypot(nx,ny,nz)||1;
    const yx=YV[A]*l1+YV[B]*l2+YV[Cc]*l3,yy=YV[A+1]*l1+YV[B+1]*l2+YV[Cc+1]*l3,yz=YV[A+2]*l1+YV[B+2]*l2+YV[Cc+2]*l3,yl=Math.hypot(yx,yy,yz)||1;
    shade(P0[A]*l1+P0[B]*l2+P0[Cc]*l3,P0[A+1]*l1+P0[B+1]*l2+P0[Cc+1]*l3,P0[A+2]*l1+P0[B+2]*l2+P0[Cc+2]*l3,nx/nl,ny/nl,nz/nl,jd,(nx*yx+ny*yy+nz*yz)/nl/yl,o);
    C[q*4]=o[0];C[q*4+1]=o[1];C[q*4+2]=o[2];C[q*4+3]=255;H[q*4]=o[3];H[q*4+1]=o[4];H[q*4+2]=0;H[q*4+3]=255}}
  /* bleed the islands outward so mipmaps and seams never pull in black */
  for(let it=0;it<6;it++){const G=F.slice();for(let y=0;y<TS;y++)for(let x=0;x<TS;x++){const q=y*TS+x;if(G[q])continue;for(const d of[1,-1,TS,-TS]){const s=q+d;if(s>=0&&s<TS*TS&&G[s]&&Math.abs((s%TS)-x)<2){for(let k=0;k<4;k++){C[q*4+k]=C[s*4+k];H[q*4+k]=H[s*4+k]}F[q]=1;break}}}}
  const mt=(d,srgb)=>{const t=new T.DataTexture(d,TS,TS,T.RGBAFormat);t.generateMipmaps=true;t.minFilter=T.LinearMipmapLinearFilter;t.magFilter=T.LinearFilter;t.anisotropy=8;if(srgb)t.encoding=T.sRGBEncoding;t.needsUpdate=true;return t};
  return{map:mt(C,1),bh:mt(H)}};
 const SK=bake();
 const U={cm:{value:37}};
 const skinM=new T.MeshStandardMaterial({map:SK.map,bumpMap:SK.bh,bumpScale:1,roughnessMap:SK.bh,roughness:1,metalness:0,skinning:true});
 skinM.onBeforeCompile=sh=>{sh.uniforms.uCM=U.cm;
  sh.vertexShader=sh.vertexShader.replace('void main() {','varying vec3 vBP;\nvoid main() {').replace('#include <begin_vertex>','#include <begin_vertex>\n\tvBP = position;');
  /* light wraps past the terminator and turns red there, as it scatters under skin; pores and fine lines come from noise on the skin itself */
  sh.fragmentShader=sh.fragmentShader.replace('void main() {',`varying vec3 vBP;uniform float uCM;
float h3(vec3 p){p=fract(p*.1031);p+=dot(p,p.zyx+31.32);return fract((p.x+p.y)*p.z);}
float n3(vec3 x){vec3 i=floor(x),f=fract(x);f=f*f*(3.-2.*f);return mix(mix(mix(h3(i),h3(i+vec3(1,0,0)),f.x),mix(h3(i+vec3(0,1,0)),h3(i+vec3(1,1,0)),f.x),f.y),mix(mix(h3(i+vec3(0,0,1)),h3(i+vec3(1,0,1)),f.x),mix(h3(i+vec3(0,1,1)),h3(i+vec3(1,1,1)),f.x),f.y),f.z);}
float sNet(vec3 p){vec3 w=p+.32*vec3(n3(p*2.3),n3(p*2.3+5.2),n3(p*2.3+9.7));float a=abs(fract(dot(w,vec3(.707,.707,0.))*12.5)-.5),b=abs(fract(dot(w,vec3(-.6,.45,.66))*10.5)-.5),c=abs(fract(dot(w,vec3(.3,-.75,.59))*11.5)-.5);
 return (smoothstep(.13,.0,a)+.8*smoothstep(.13,.0,b)+.65*smoothstep(.13,.0,c))*(.55+.45*n3(p*1.7+2.));}
float sPor(vec3 p){return pow(1.-n3(p*22.),5.)+.5*pow(1.-n3(p*47.+3.1),4.);}
float poreH(vec3 p){return uCM*(-.011*sPor(p)-.0026*sNet(p)+.002*n3(vec3(p.x*9.,p.y*60.,p.z*9.)+7.));}
void main() {`)
   .replace('#include <lights_physical_pars_fragment>',T.ShaderChunk.lights_physical_pars_fragment
    .replace('float dotNL = saturate( dot( geometry.normal, directLight.direction ) );\n\tvec3 irradiance = dotNL * directLight.color;',
     'float nlR = dot( geometry.normal, directLight.direction );\n\tfloat dotNL = saturate( nlR );\n\tvec3 irradiance = dotNL * directLight.color;\n\tvec3 irrW = directLight.color * saturate( ( nlR + 0.45 ) / 1.45 ) * mix( vec3( 1.0, 0.34, 0.24 ), vec3( 1.0 ), smoothstep( -0.2, 0.55, nlR ) );\n\t#ifndef PHYSICALLY_CORRECT_LIGHTS\n\t\tirrW *= PI;\n\t#endif')
    .replace('reflectedLight.directDiffuse += irradiance *','reflectedLight.directDiffuse += irrW *'))
   .replace('#include <map_fragment>','#include <map_fragment>\n\tdiffuseColor.rgb *= ( 1.0 - 0.04 * sNet( vBP ) - 0.08 * sPor( vBP ) ) * ( 0.97 + 0.06 * n3( vBP * 4.3 + 11.0 ) );')
   .replace('normal = perturbNormalArb( -vViewPosition, normal, dHdxy_fwd(), faceDirection );','float hpo = poreH( vBP );\n\tnormal = perturbNormalArb( -vViewPosition, normal, dHdxy_fwd() + vec2( dFdx( hpo ), dFdy( hpo ) ), faceDirection );')};
 skinM.extensions={derivatives:true};

 /* ---------- the thumbnail: a real plate shrink-wrapped onto the last phalanx, its free edge running a hair past the flesh ---------- */
 /* the plate is clear keratin: what shows is the bed under it. On a thumb the lunula's pale half moon shows at the root; the bed is pink,
    mottled, deeper toward its end; a thin deeper-pink line (the onychodermal band, 1 to 1.5 mm) where the plate leaves the bed; then a
    narrow free edge, cream and a little translucent. Fine ridges run the length of the plate; the sides fall away into the folds */
 const nailT=(()=>{const w=128,h=256,c=mk(w,h,()=>{}),b=mk(w,h,()=>{}),g=c.getContext('2d'),q=b.getContext('2d'),fe=.935,ob=.9;
  const gr=g.createLinearGradient(0,0,0,h);[[0,'#d8a89c'],[.2,'#d9a396'],[.55,'#d4988b'],[ob-.03,'#cf8d80'],[ob,'#bf7468'],[ob+.025,'#c98a7c'],[fe,'#d8bfae'],[fe+.02,'#e2d2c0'],[1,'#d6c6b4']].forEach(([o,k])=>gr.addColorStop(o,k));g.fillStyle=gr;g.fillRect(0,0,w,h);
  for(let i=0;i<40;i++){g.fillStyle=`rgba(${rn()<.5?'190,110,96':'236,196,186'},${(.05+rn()*.06).toFixed(3)})`;g.beginPath();g.ellipse(rn()*w,(.15+rn()*.65)*h,6+rn()*14,10+rn()*22,0,0,7);g.fill()}
  const lu=g.createRadialGradient(64,-34,6,64,-34,66);lu.addColorStop(0,'rgba(244,226,218,.6)');lu.addColorStop(.66,'rgba(242,222,214,.42)');lu.addColorStop(.76,'rgba(236,206,196,.08)');lu.addColorStop(1,'rgba(236,206,196,0)');g.fillStyle=lu;g.fillRect(0,0,w,64);
  for(let x=0;x<w;x+=2.5+rn()*4){const a=(.012+rn()*.02).toFixed(3);g.fillStyle=rn()<.5?`rgba(255,240,232,${a})`:`rgba(120,60,50,${a})`;g.fillRect(x,0,1,h*fe);q.fillStyle=rn()<.5?'rgba(255,255,255,.035)':'rgba(0,0,0,.035)';q.fillRect(x,0,2.4,h)}
  const sd=g.createLinearGradient(0,0,w,0);sd.addColorStop(0,'rgba(120,58,48,.42)');sd.addColorStop(.16,'rgba(120,58,48,.06)');sd.addColorStop(.5,'rgba(120,58,48,0)');sd.addColorStop(.84,'rgba(120,58,48,.06)');sd.addColorStop(1,'rgba(120,58,48,.42)');g.fillStyle=sd;g.fillRect(0,0,w,h);
  const cu=g.createLinearGradient(0,0,0,16);cu.addColorStop(0,'rgba(250,236,228,.55)');cu.addColorStop(1,'rgba(250,236,228,0)');g.fillStyle=cu;g.fillRect(0,0,w,16);
  g.fillStyle='rgba(90,70,60,.35)';g.fillRect(0,h-2,w,2);
  return{map:tex(c,1),bump:tex(b)}})();
 const nailM=new T.MeshPhysicalMaterial({map:nailT.map,roughness:.5,clearcoat:.35,clearcoatRoughness:.32,metalness:0});
 const nailGeo=(()=>{const d=JX.t2,N=NAIL[d],P=BP[d],[Xa,Ya,Za]=AX[d],NA=13,NB=11,pos=[],uv=[],I=[];let last=null;
  for(let i=0;i<NA;i++){const a=i/(NA-1);for(let j=0;j<NB;j++){const b=j/(NB-1)*2-1,wp=Math.pow(Math.max(0,1-Math.pow(Math.abs(b),4)),.25),lat=b*N.hw*(a<.15?lerp(.86,1,a/.15):a>.86?lerp(1,.82,(a-.86)/.14):1),
    sb=N.s0+.25*N.L*b*b,se=N.s1-.12*N.L*b*b,s=lerp(sb,se,a)+(a>.97?.08:0),q=P.clone().addScaledVector(Za,-s).addScaledVector(Xa,lat).addScaledVector(Ya,RAD[d]*2+1);
    const H=hit(q,Ya.clone().negate());let p;if(H){p=H.p.clone().addScaledVector(H.n.dot(Ya)>0?H.n:Ya,-.02+.075*(1-Math.pow(Math.abs(b),2.4))*lerp(.25,1,ss(a/.16))*wp+(a>.9?.012:0))}else{p=(last||P.clone()).clone().addScaledVector(Za,-.04).addScaledVector(Ya,-.01)}
    if(j===(NB-1)/2)last=p.clone();pos.push(p.x,p.y,p.z);uv.push((b+1)/2,a);if(i<NA-1&&j<NB-1){const k=i*NB+j;I.push(k,k+1,k+NB,k+1,k+NB+1,k+NB)}}}
  const g=new T.BufferGeometry();g.setIndex(I);g.setAttribute('position',new T.Float32BufferAttribute(pos,3));g.setAttribute('uv',new T.Float32BufferAttribute(uv,2));g.applyMatrix4(BMI[d]);g.computeVertexNormals();
  /* face the plate outward whichever way the grid wound */
  const nn=g.attributes.normal,yy=new T.Vector3();let sgn=0;for(let i=0;i<nn.count;i++)sgn+=nn.getY(i);if(sgn<0){I.reverse();g.setIndex(I);g.computeVertexNormals()}return g})();
 /* pad thickness under the thumb's last phalanx, and how far the flesh runs past the tip joint */
 const PADH=(()=>{const d=JX.t2,P=BP[d].clone().lerp(BP[JX.t3],.55),[,Ya]=AX[d],H=hit(P.clone().addScaledVector(Ya,-3),Ya);return H?H.p.distanceTo(P):.7})();

 /* ---------- cloth ---------- */
 const twT=(()=>{const w=512,h=512,c=mk(w,h,()=>{}),b=mk(w,h,()=>{}),g=c.getContext('2d'),q=b.getContext('2d');g.fillStyle='#283449';g.fillRect(0,0,w,h);q.fillStyle='#808080';q.fillRect(0,0,w,h);
  for(let i=-h;i<w+h;i+=4){g.strokeStyle='rgba(0,0,0,.22)';g.lineWidth=1.6;g.beginPath();g.moveTo(i,0);g.lineTo(i+h*.5,h);g.stroke();g.strokeStyle='rgba(150,170,205,.06)';g.lineWidth=.8;g.beginPath();g.moveTo(i+2,0);g.lineTo(i+2+h*.5,h);g.stroke();
   q.strokeStyle='rgba(30,30,30,.5)';q.lineWidth=1.6;q.beginPath();q.moveTo(i,0);q.lineTo(i+h*.5,h);q.stroke()}
  for(let i=0;i<700;i++){const y=rn()*h;g.fillStyle=`rgba(${rn()<.5?'10,14,22':'120,140,176'},${(.04+rn()*.06).toFixed(3)})`;g.fillRect(0,y,w,1)}
  for(let i=0;i<260;i++){g.fillStyle=`rgba(200,210,228,${(.12+rn()*.2).toFixed(2)})`;const x=rn()*w,y=rn()*h,a=rn()*PI;g.save();g.translate(x,y);g.rotate(a);g.fillRect(0,0,2+rn()*5,.8);g.restore()}
  return{map:tex(c,1,3,5),bump:tex(b,0,3,5)}})();
 /* the hem, round the wrist (u) by 1.76 cm along the arm (v from the edge): twill, the fold rubbed pale along its edge, two rows of
    lockstitch, the top of the turned-in fold as a soft step */
 const hemT=(()=>{const w=1024,h=128,c=mk(w,h,()=>{}),b=mk(w,h,()=>{}),g=c.getContext('2d'),q=b.getContext('2d'),Y=t=>(t+.66)/1.76*h;
  g.fillStyle='#283449';g.fillRect(0,0,w,h);q.fillStyle='#808080';q.fillRect(0,0,w,h);
  for(let i=-h;i<w+h;i+=4){g.strokeStyle='rgba(0,0,0,.2)';g.lineWidth=1.5;g.beginPath();g.moveTo(i,0);g.lineTo(i+h*.6,h);g.stroke();g.strokeStyle='rgba(150,170,205,.07)';g.lineWidth=.8;g.beginPath();g.moveTo(i+2,0);g.lineTo(i+2+h*.6,h);g.stroke();q.strokeStyle='rgba(40,40,40,.5)';q.lineWidth=1.5;q.beginPath();q.moveTo(i,0);q.lineTo(i+h*.6,h);q.stroke()}
  for(let i=0;i<220;i++){g.fillStyle=`rgba(${rn()<.5?'12,16,24':'120,140,176'},${(.03+rn()*.05).toFixed(3)})`;g.fillRect(rn()*w,rn()*h,6+rn()*40,1)}
  const e=g.createLinearGradient(0,0,0,12);e.addColorStop(0,'rgba(150,166,194,.34)');e.addColorStop(1,'rgba(150,166,194,0)');g.fillStyle=e;g.fillRect(0,0,w,12);g.fillStyle='rgba(0,0,0,.45)';g.fillRect(0,0,w,1.5);
  for(let x=0;x<w;x+=2+rn()*9){g.fillStyle=`rgba(176,190,214,${(.1+rn()*.2).toFixed(2)})`;g.fillRect(x,0,1+rn()*3,1+rn()*3)}
  const qe=q.createLinearGradient(0,0,0,10);qe.addColorStop(0,'#5a5a5a');qe.addColorStop(.5,'#a0a0a0');qe.addColorStop(1,'#808080');q.fillStyle=qe;q.fillRect(0,0,w,10);
  for(const t of[-.36,.84]){const y=Y(t);for(let x=rn()*4;x<w;x+=8.5){const v=(.42+rn()*.12).toFixed(2);g.fillStyle=`rgba(150,168,198,${v})`;g.fillRect(x,y-.8,6,1.7);g.fillStyle='rgba(0,0,0,.5)';g.fillRect(x+6.2,y-.9,1.6,1.9);q.fillStyle='#c4c4c4';q.fillRect(x,y-.9,6,1.9);q.fillStyle='#303030';q.fillRect(x+6.2,y-1,1.6,2.1)}q.fillStyle='rgba(60,60,60,.4)';q.fillRect(0,y-2.6,w,1);q.fillRect(0,y+1.8,w,1)}
  const yt=Y(1.0),st=q.createLinearGradient(0,yt-6,0,yt+3);st.addColorStop(0,'#909090');st.addColorStop(.7,'#9a9a9a');st.addColorStop(.85,'#404040');st.addColorStop(1,'#808080');q.fillStyle=st;q.fillRect(0,yt-6,w,9);g.fillStyle='rgba(0,0,0,.28)';g.fillRect(0,yt+1,w,2);
  for(let i=0;i<14;i++){const x=rn()*w,y=rn()*h;g.strokeStyle=`rgba(200,210,228,${(.2+rn()*.25).toFixed(2)})`;g.lineWidth=.7;g.beginPath();g.moveTo(x,y);g.quadraticCurveTo(x+rn()*8-4,y+rn()*6-3,x+rn()*10-5,y+rn()*8-4);g.stroke()}
  return{map:tex(c,1),bump:tex(b)}})();
 /* the tab: the same twill a shade darker and less rubbed, a rounded free end, stitched round inside its edge, a bar tack where it is sewn on */
 const tabT=(()=>{const w=320,h=96,c=mk(w,h,()=>{}),g=c.getContext('2d'),R=h/2-3;
  const shp=l=>{l.beginPath();l.moveTo(w,3);l.lineTo(3+R,3);l.arc(3+R,h/2,R,-PI/2,PI/2,true);l.lineTo(w,h-3);l.closePath()};
  shp(g);g.fillStyle='#222c3f';g.fill();g.save();shp(g);g.clip();
  for(let i=-h;i<w+h;i+=4){g.strokeStyle='rgba(0,0,0,.24)';g.lineWidth=1.5;g.beginPath();g.moveTo(i,0);g.lineTo(i+h*.6,h);g.stroke()}
  const hl=g.createLinearGradient(0,0,0,h);hl.addColorStop(0,'rgba(170,186,214,.16)');hl.addColorStop(.35,'rgba(0,0,0,0)');hl.addColorStop(1,'rgba(0,0,0,.3)');g.fillStyle=hl;g.fillRect(0,0,w,h);
  g.setLineDash([6,3.4]);g.strokeStyle='rgba(150,168,198,.55)';g.lineWidth=1.6;g.beginPath();g.moveTo(w,11);g.lineTo(11+R-8,11);g.arc(11+R-8,h/2,R-8,-PI/2,PI/2,true);g.lineTo(w,h-11);g.stroke();g.setLineDash([]);
  g.fillStyle='rgba(150,168,198,.5)';for(let y=14;y<h-14;y+=2.2)g.fillRect(w-26,y,9,1.2);g.restore();
  g.strokeStyle='rgba(176,190,214,.35)';g.lineWidth=1;shp(g);g.stroke();return tex(c,1)})();
 /* loop tape: a dense matted pile, greyed with lint, a stitch line just inside its edge */
 const loopT=(()=>{const w=256,h=256,c=mk(w,h,()=>{}),g=c.getContext('2d');g.fillStyle='#252f42';g.fillRect(0,0,w,h);
  for(let i=0;i<9000;i++){const x=rn()*w,y=rn()*h,a=rn()*PI*2,l=1+rn()*2.5;g.strokeStyle=`rgba(${rn()<.55?'10,14,22':'140,156,188'},${(.12+rn()*.2).toFixed(2)})`;g.lineWidth=.8;g.beginPath();g.moveTo(x,y);g.lineTo(x+Math.cos(a)*l,y+Math.sin(a)*l);g.stroke()}
  for(let i=0;i<60;i++){g.fillStyle=`rgba(190,198,214,${(.1+rn()*.18).toFixed(2)})`;g.fillRect(rn()*w,rn()*h,1+rn()*2,1)}
  g.setLineDash([5,3]);g.strokeStyle='rgba(150,166,196,.42)';g.lineWidth=1.6;g.strokeRect(8,8,w-16,h-16);g.setLineDash([]);g.strokeStyle='rgba(0,0,0,.35)';g.strokeRect(1,1,w-2,h-2);return tex(c,1)})();
 /* the WWP patch, drawn the way one is made: a navy ring of tatami fill lettered WE WANT PEACE in satin, the brand's octagonal window in
    silver satin over a dark fill with the Earth's limb rising inside it, the moon, WWP across the middle, a merrowed silver edge rolled over
    the rim; the threads a little faded, some fuzz and lint, a touch of grime along the lower edge */
 const patchT=(()=>{const S=512,C=S/2,R=S/2,mkc=()=>mk(S,S,()=>{}),c=mkc(),b=mkc(),r=mkc(),g=c.getContext('2d'),q=b.getContext('2d'),u=r.getContext('2d');
  const col=([x,y,z],v)=>`rgb(${cl(x*v,0,255)|0},${cl(y*v,0,255)|0},${cl(z*v,0,255)|0})`;
  const lay=(ctx,shape,paint,blur)=>{const L=mkc(),l=L.getContext('2d'),Pc=mkc();l.fillStyle=l.strokeStyle='#fff';l.lineCap=l.lineJoin='round';shape(l);paint(Pc.getContext('2d'));l.globalCompositeOperation='source-in';l.drawImage(Pc,0,0);if(blur)ctx.filter=`blur(${blur}px)`;ctx.drawImage(L,0,0);ctx.filter='none'};
  const rows=(ang,sp,fn)=>l=>{l.save();l.translate(C,C);l.rotate(ang);let k=0;for(let y=-S;y<S;y+=sp,k++)fn(l,y,k);l.restore()};
  const flat=v=>l=>{l.fillStyle=`rgb(${v},${v},${v})`;l.fillRect(0,0,S,S)};
  /* tatami: rows of short stitches, each row's joins a third along from the last, the needle holes dark */
  const TAT=(k3,ang,sp=4.4,len=22)=>rows(ang,sp,(l,y,k)=>{const o=(k%3)*len/3;for(let x=-S-len+o;x<S;x+=len){l.fillStyle=col(k3,1+(rn()-.5)*.14);l.fillRect(x,y,len-1.3,sp-.8);l.fillStyle='rgba(0,0,0,.42)';l.fillRect(x+len-1.3,y,1.3,sp-.8)}l.fillStyle='rgba(0,0,0,.3)';l.fillRect(-S,y+sp-.8,2*S,.8)});
  const TATb=(ang,sp=4.4,len=22)=>rows(ang,sp,(l,y,k)=>{const o=(k%3)*len/3;l.fillStyle='#949494';l.fillRect(-S,y,2*S,sp);l.fillStyle='#5c5c5c';l.fillRect(-S,y+sp-1,2*S,1);l.fillStyle='#505050';for(let x=-S-len+o;x<S;x+=len)l.fillRect(x+len-1.3,y,1.3,sp)});
  /* satin: long floats side by side, brighter or duller by which way they lie to the light */
  const SAT=(k3,ang,sp=2.3)=>{const sh=1+.24*Math.abs(Math.sin(ang-.75));return rows(ang,sp,(l,y)=>{l.fillStyle=col(k3,sh*(1+(rn()-.5)*.1));l.fillRect(-S,y,2*S,sp-.5);l.fillStyle='rgba(0,0,0,.24)';l.fillRect(-S,y+sp-.5,2*S,.5)})};
  const SATb=(ang,hi,sp=2.3)=>rows(ang,sp,(l,y)=>{l.fillStyle=`rgb(${hi},${hi},${hi})`;l.fillRect(-S,y,2*S,sp);l.fillStyle=`rgb(${hi-45},${hi-45},${hi-45})`;l.fillRect(-S,y+sp-.6,2*S,.6)});
  const disc=f=>l=>{l.beginPath();l.arc(C,C,f*R,0,PI*2);l.fill()};
  const el=(shape,k3,ang,kind,hi)=>{if(kind==='t'){lay(g,shape,TAT(k3,ang));lay(q,shape,TATb(ang));lay(u,shape,flat(205))}else{lay(g,shape,SAT(k3,ang));lay(q,shape,SATb(ang,hi||220),1.1);lay(u,shape,flat(118))}};
  g.fillStyle='#b4bcc8';g.fillRect(0,0,S,S);q.fillStyle='#808080';q.fillRect(0,0,S,S);u.fillStyle='#c8c8c8';u.fillRect(0,0,S,S);
  el(disc(.935),[28,42,76],.52,'t');el(disc(.632),[12,19,36],2.1,'t');
  /* the window, from the logo's own coordinates (a 28 box), the Earth below the limb inside it */
  const K=.04875*R,mp=(x,y)=>[C+(x-14)*K,C+(y-14)*K],OC=[[9.41,2.91],[18.59,2.91],[25.09,9.41],[25.09,18.59],[18.59,25.09],[9.41,25.09],[2.91,18.59],[2.91,9.41]].map(([x,y])=>mp(x,y));
  const eP=l=>{l.beginPath();l.moveTo(...mp(3.92,19.6));l.quadraticCurveTo(...mp(14,11.8),...mp(24.08,19.6));l.lineTo(...mp(18.59,25.09));l.lineTo(...mp(9.41,25.09));l.closePath()};
  const inE=f=>l=>{l.save();eP(l);l.clip();f(l);l.restore()},poly=P=>l=>{l.beginPath();P.forEach(([x,y],i)=>{const[a,b]=mp(x,y);i?l.lineTo(a,b):l.moveTo(a,b)});l.closePath();l.fill()};
  el(l=>{eP(l);l.fill()},[40,94,170],-.35,'t');
  el(inE(poly([[6.2,21.2],[8.4,19.1],[11.2,18.3],[13.4,18.9],[14.6,20.4],[13.2,21.6],[11.6,23.4],[9.6,24.6],[7.6,24]])),[70,124,82],.9,'t');
  el(inE(poly([[17.4,19.6],[19.6,18.2],[21.8,19.1],[20.6,20.8],[18.6,21.4]])),[86,134,88],.9,'t');
  el(inE(l=>{for(const[x,y,a,w]of[[12,17.4,.12,4.4],[18.6,22.2,-.2,3.4],[8.4,22.8,.3,2.6]]){const[px,py]=mp(x,y);l.save();l.translate(px,py);l.rotate(a);l.beginPath();l.ellipse(0,0,w*K,.42*K,0,0,PI*2);l.fill();l.restore()}}),[214,222,232],.1,'s',232);
  el(l=>{l.lineWidth=.66*K;l.beginPath();l.moveTo(...mp(3.92,19.6));l.quadraticCurveTo(...mp(14,11.8),...mp(24.08,19.6));l.stroke()},[150,198,236],PI/2,'s',228);
  for(let i=0;i<8;i++){const A=OC[i],B=OC[(i+1)%8];el(l=>{l.lineWidth=11;l.beginPath();l.moveTo(...A);l.lineTo(...B);l.stroke()},[196,204,214],Math.atan2(B[1]-A[1],B[0]-A[0])+PI/2,'s',232)}
  el(l=>{l.beginPath();l.arc(...mp(18.6,8.3),1.75*K,0,PI*2);l.fill()},[238,240,236],.4,'s',236);
  /* WWP across the window, block letters as satin columns, each stroke stitched across its own width */
  {const h=.17*R,lw=.048*R,x0=C-.37*R,y0=C-.115*R,W=[[0,0],[.22,1],[.5,.38],[.78,1],[1,0]],wW=.27*R,gp=.035*R;
   for(const ox of[0,wW+gp])for(let i=0;i<4;i++){const A=[x0+ox+W[i][0]*wW,y0+W[i][1]*h],B=[x0+ox+W[i+1][0]*wW,y0+W[i+1][1]*h];el(l=>{l.lineWidth=lw;l.beginPath();l.moveTo(...A);l.lineTo(...B);l.stroke()},[240,242,244],Math.atan2(B[1]-A[1],B[0]-A[0])+PI/2,'s',240)}
   const px=x0+2*(wW+gp)+lw*.3,pw=.115*R;el(l=>{l.lineWidth=lw;l.beginPath();l.moveTo(px,y0+h);l.lineTo(px,y0);l.stroke()},[240,242,244],0,'s',240);
   el(l=>{l.lineWidth=lw;l.beginPath();l.moveTo(px,y0);l.lineTo(px+pw*.55,y0);l.arc(px+pw*.55,y0+h*.28,h*.28,-PI/2,PI/2);l.lineTo(px,y0+h*.56);l.stroke()},[240,242,244],PI/2,'s',240)}
  /* the ring's lettering, a plain stroke font laid round the top arc, three stars at the bottom */
  {const GL={W:[1,[[[0,0],[.22,1],[.5,.38],[.78,1],[1,0]]]],E:[.6,[[[1,0],[0,0],[0,1],[1,1]],[[0,.5],[.78,.5]]]],A:[.78,[[[0,1],[.5,0],[1,1]],[[.22,.64],[.78,.64]]]],N:[.7,[[[0,1],[0,0],[1,1],[1,0]]]],
     T:[.66,[[[0,0],[1,0]],[[.5,0],[.5,1]]]],P:[.6,[[[0,1],[0,0],[.62,0],[.88,.1],[.96,.27],[.88,.44],[.62,.54],[0,.54]]]],C:[.68,[Array.from({length:13},(_,k)=>{const a=(40+k*280/12)*PI/180;return[.5+.5*Math.cos(a),.5-.5*Math.sin(a)]})]],' ':[.42,[]]};
   const txt='WE WANT PEACE',hB=.118*R,rr=.784*R,sp=.24,wd=[...txt].map(ch=>GL[ch][0]),tot=wd.reduce((a,w)=>a+w,0)+sp*(txt.length-1);let a0=-PI/2-tot*hB/rr/2;
   el(l=>{l.lineWidth=.03*R;let a=a0;[...txt].forEach((ch,i)=>{const w=GL[ch][0],ac=a+w*hB/rr/2;l.save();l.translate(C+Math.cos(ac)*rr,C+Math.sin(ac)*rr);l.rotate(ac+PI/2);for(const P of GL[ch][1]){l.beginPath();P.forEach(([x,y],k)=>{const X=(x-.5)*w*hB,Y=(y-.5)*hB;k?l.lineTo(X,Y):l.moveTo(X,Y)});l.stroke()}l.restore();a+=(w+sp)*hB/rr});
    for(const d of[-.36,0,.36]){const ac=PI/2+d;l.save();l.translate(C+Math.cos(ac)*rr,C+Math.sin(ac)*rr);l.rotate(ac-PI/2);l.beginPath();for(let k=0;k<10;k++){const ra=k%2?.022*R:.052*R,an=-PI/2+k*PI/5;l.lineTo(Math.cos(an)*ra,Math.sin(an)*ra)}l.closePath();l.fill();l.restore()}},[232,234,236],.15,'s',232)}
  el(l=>{l.beginPath();l.arc(C,C,.646*R,0,PI*2);l.arc(C,C,.622*R,0,PI*2,true);l.fill()},[188,196,208],.9,'s',226);
  /* the merrowed edge: thread wrapped over and over the rim, lit on the side toward the lamp */
  {const sh=l=>{l.beginPath();l.arc(C,C,1.03*R,0,PI*2);l.arc(C,C,.918*R,0,PI*2,true);l.fill()};
   lay(g,sh,l=>{l.fillStyle='#9aa2ae';l.fillRect(0,0,S,S);for(let k=0;k<320;k++){const a=k/320*PI*2,v=(1+.2*Math.cos(a+PI*.75))*(1+(rn()-.5)*.16);l.strokeStyle=col([182,190,202],v);l.lineWidth=3.5;l.beginPath();l.moveTo(C+Math.cos(a)*.912*R,C+Math.sin(a)*.912*R);l.lineTo(C+Math.cos(a+.02)*1.02*R,C+Math.sin(a+.02)*1.02*R);l.stroke();l.strokeStyle='rgba(0,0,0,.4)';l.lineWidth=.8;l.beginPath();l.moveTo(C+Math.cos(a+.0098)*.912*R,C+Math.sin(a+.0098)*.912*R);l.lineTo(C+Math.cos(a+.0298)*1.02*R,C+Math.sin(a+.0298)*1.02*R);l.stroke()}});
   lay(q,sh,l=>{l.fillStyle='#e0e0e0';l.fillRect(0,0,S,S);l.strokeStyle='#909090';l.lineWidth=.9;for(let k=0;k<320;k++){const a=k/320*PI*2+.0098;l.beginPath();l.moveTo(C+Math.cos(a)*.912*R,C+Math.sin(a)*.912*R);l.lineTo(C+Math.cos(a+.02)*1.02*R,C+Math.sin(a+.02)*1.02*R);l.stroke()}});lay(u,sh,flat(140));
   q.strokeStyle='#404040';q.lineWidth=2;q.beginPath();q.arc(C,C,.918*R,0,PI*2);q.stroke()}
  /* wear: fuzz lifted off the threads, a few pills, grime along the lower edge where the arm rests on desks */
  g.save();g.beginPath();g.arc(C,C,1.02*R,0,PI*2);g.clip();
  const gr=g.createLinearGradient(0,C+.45*R,0,S);gr.addColorStop(0,'rgba(34,28,20,0)');gr.addColorStop(1,'rgba(34,28,20,.2)');g.fillStyle=gr;g.fillRect(0,0,S,S);g.fillStyle='rgba(176,184,198,.04)';g.fillRect(0,0,S,S);
  for(let i=0;i<90;i++){const a=rn()*PI*2,f=rn()<.6?.86+rn()*.16:rn()*.86,x=C+Math.cos(a)*f*R,y=C+Math.sin(a)*f*R;g.strokeStyle=`rgba(206,212,224,${(.18+rn()*.3).toFixed(2)})`;g.lineWidth=.6;g.beginPath();g.moveTo(x,y);g.quadraticCurveTo(x+rn()*10-5,y+rn()*10-5,x+rn()*14-7,y+rn()*14-7);g.stroke()}
  for(let i=0;i<26;i++){const a=rn()*PI*2,f=rn()*.95;g.fillStyle=`rgba(200,206,218,${(.2+rn()*.25).toFixed(2)})`;g.beginPath();g.arc(C+Math.cos(a)*f*R,C+Math.sin(a)*f*R,.6+rn(),0,PI*2);g.fill()}g.restore();
  const T3=(cv,s)=>{const t=new T.CanvasTexture(cv);t.anisotropy=8;t.flipY=false;if(s)t.encoding=T.sRGBEncoding;return t};
  return{map:T3(c,1),bump:T3(b),rough:T3(r)}})();
 const aoRT=tex(mk(256,8,(g,w,h)=>{const r=g.createLinearGradient(0,0,w,0);r.addColorStop(0,'rgba(0,0,0,.6)');r.addColorStop(.29,'rgba(0,0,0,.55)');r.addColorStop(.5,'rgba(0,0,0,.16)');r.addColorStop(1,'rgba(0,0,0,0)');g.fillStyle=r;g.fillRect(0,0,w,h)}));
 const hemM=new T.MeshStandardMaterial({map:hemT.map,bumpMap:hemT.bump,bumpScale:.8,roughness:.92,metalness:0}),tabM=new T.MeshStandardMaterial({map:tabT,alphaTest:.5,side:T.DoubleSide,roughness:.9,metalness:0});
 const loopM=new T.MeshStandardMaterial({map:loopT,side:T.DoubleSide,roughness:1,metalness:0}),sqM=loopM,patchM=new T.MeshStandardMaterial({map:patchT.map,bumpMap:patchT.bump,bumpScale:1.2,roughnessMap:patchT.rough,roughness:1,metalness:0});
 const aoRM=new T.MeshBasicMaterial({map:aoRT,color:0x000000,transparent:true,depthWrite:false,side:T.DoubleSide});
 const blobT=tex(mk(64,64,(g,w,h)=>{const r=g.createRadialGradient(32,32,2,32,32,31);r.addColorStop(0,'rgba(0,0,0,1)');r.addColorStop(.5,'rgba(0,0,0,.45)');r.addColorStop(1,'rgba(0,0,0,0)');g.fillStyle=r;g.fillRect(0,0,w,h)}));
 const sleeveM=new T.MeshStandardMaterial({map:twT.map,bumpMap:twT.bump,bumpScale:.7,roughness:.9,metalness:0,vertexColors:true});
 const innerM=new T.MeshBasicMaterial({color:0x05080d,side:T.BackSide});
 const occM=new T.MeshBasicMaterial({colorWrite:false}),blobM=new T.MeshBasicMaterial({map:blobT,color:0x000000,transparent:true,depthWrite:false,opacity:.5});
 /* the wrist's own cross-section, measured off the mesh, so the cuff hugs it */
 const WR=(()=>{let x0=9,x1=-9,y0=9,y1=-9;for(let i=0;i<n0;i++){const q=V(P0[i*3],P0[i*3+1],P0[i*3+2]).sub(PW),z=q.dot(WZ);if(Math.abs(z+.2)<.45){const x=q.dot(WX),y=q.dot(WY);x0=Math.min(x0,x);x1=Math.max(x1,x);y0=Math.min(y0,y);y1=Math.max(y1,y)}}
  return{cx:(x0+x1)/2,cy:(y0+y1)/2,ax:(x1-x0)/2,ay:(y1-y0)/2}})();

 /* ---------- one hand (a left hand; the right is its mirror) ---------- */
 /* grip space, in cm: origin on the tablet's left edge at the grip height, x across the tablet, y up, z toward the eye; front face z = 0, back -2.4 */
 const lofty=(N,M)=>{const g=new T.BufferGeometry(),n=N*(M+1),I=[];for(let i=0;i<N-1;i++)for(let j=0;j<M;j++){const a=i*(M+1)+j,b=a+M+1;I.push(a,b,a+1,b,b+1,a+1)}
  g.setIndex(I);g.setAttribute('position',new T.BufferAttribute(new Float32Array(n*3),3));g.setAttribute('uv',new T.BufferAttribute(new Float32Array(n*2),2));g.setAttribute('color',new T.BufferAttribute(new Float32Array(n*3).fill(1),3));g.userData={N,M};return g};
 const HROT=.25,mkHand=side=>{const G=new T.Group(),mesh=new T.SkinnedMesh(geo,skinM);
  const root=new T.Bone(),bones=JN.map(()=>new T.Bone());bones.forEach(b=>root.add(b));mesh.add(root);bones.forEach((b,j)=>{b.position.copy(BP[j]);b.quaternion.copy(BQ[j])});
  mesh.bind(new T.Skeleton(bones,BMI.map(m=>m.clone())),new T.Matrix4());mesh.frustumCulled=false;
  const nail=new T.Mesh(nailGeo,nailM);bones[JX.t2].add(nail);
  /* the wrist frame: fingers up and back round the edge, the palm toward the edge, the thumb side toward the eye */
  /* the arm comes up from below rather than in from the side, so the wrist and the sleeve sit inside the lower corner: the whole hand turns
     about the thumb's pad, the elbow tucked in */
  const RZ=new T.Quaternion().setFromAxisAngle(V(0,0,1),HROT),RZh=new T.Quaternion().setFromAxisAngle(V(0,0,1),HROT*.5),PV=V(1.25,2.75,0);
  const Fw=V(.1,.82,-.56).normalize().applyQuaternion(RZ),d0=V(-1,0,0).applyQuaternion(RZ),Dw=d0.clone().addScaledVector(Fw,-d0.dot(Fw)).normalize(),Xw=Fw.clone().cross(Dw),Qw=new T.Quaternion().setFromRotationMatrix(new T.Matrix4().makeBasis(Xw,Dw,Fw.clone().negate()));
  const cmcL=BP[JX.t0].clone().applyMatrix4(BMI[wr]),CMC0=V(-2.4,-3.45,1.2).sub(PV).applyQuaternion(RZ).add(PV),W0=CMC0.clone().sub(cmcL.clone().applyQuaternion(Qw));
  const Lm=BP[JX.t0].distanceTo(BP[JX.t1]),Lp=BP[JX.t1].distanceTo(BP[JX.t2]),Ld=BP[JX.t2].distanceTo(BP[JX.t3]);
  /* the pad rests on the grip strip, the last phalanx sloping down to it, the nail to the eye */
  const D20=V(Math.cos(74*PI/180),Math.sin(74*PI/180),-.16).normalize().applyQuaternion(RZh),PAD0=V(1.25,2.75,0),D2s=V(D20.x,D20.y,0).normalize(),B2s=V(0,0,1).cross(D2s),nailUp0=V(-.28,-.05,1).normalize().applyQuaternion(RZh),pole0=V(-.7,-.1,.7).normalize().applyQuaternion(RZ);
  const FA={i:[.1,.7,1.2,.5],m:[.08,.78,1.25,.5],r:[.1,.82,1.25,.5],p:[.16,.86,1.15,.45]},SPR={i:.07,m:0,r:-.06,p:-.14};
  /* sleeve: a knit cuff snug round the wrist, the twill sleeve bloused over it; built in wrist space, bending toward the elbow */
  const SG=new T.Group(),Fd=V(-.2,-.65,.73).normalize().applyQuaternion(RZ),FdL=Fd.clone().applyQuaternion(Qw.clone().invert());
  const cen=t=>{const a=V(WR.cx,WR.cy,t);if(t>2){const u=t-2;a.add(FdL.clone().sub(V(0,0,1)).multiplyScalar(u*ss(u/6)))}return a};
  const tube=(t0,t1,N,M,rad,mat,col,vm)=>{const g=lofty(N,M),Pa=g.attributes.position.array,Ua=g.attributes.uv.array,Ca=g.attributes.color.array;
   for(let i=0;i<N;i++){const t=lerp(t0,t1,i/(N-1)),c=cen(t),tg=cen(t+.05).sub(cen(t-.05)).normalize(),dx=V(1,0,0).addScaledVector(tg,-tg.x).normalize(),dy=tg.clone().cross(dx);
    for(let j=0;j<=M;j++){const th=j/M*PI*2,[rx,ry]=rad(t,th),q=(i*(M+1)+j);const p=c.clone().addScaledVector(dx,Math.cos(th)*rx).addScaledVector(dy,Math.sin(th)*ry);Pa[q*3]=p.x;Pa[q*3+1]=p.y;Pa[q*3+2]=p.z;Ua[q*2]=j/M;Ua[q*2+1]=vm?vm(t):t/4;if(col){const k=col(t,th);Ca[q*3]=Ca[q*3+1]=Ca[q*3+2]=k}}}
   g.computeVertexNormals();return new T.Mesh(g,mat)};
  const fw=t=>1+.18*ss(t/9);
  /* a flight-suit sleeve (the CWU-27/P kind): twill, a folded hem over the wrist bone held snug by a hook-and-loop tab, the cloth bloused
     above it. On the right forearm, where the old drawing kept its strip of loop tape, a WWP patch sits on a square of loop tape */
  /* the cuff tab faces the eye: a wide hook-and-loop strap over the hem, a WWP patch sewn on it the way outdoor and flight jackets carry a
     maker's mark on the cuff; its rounded free end pressed onto loop tape that shows past it. The hem gathers into small pleats where the
     tab pulls it in */
  const PR=1.05,PT={t:.7,th:-.5},Rm=WR.ax+.9,TA=[.58,-1.55],TT=[-.5,1.95];
  const pm=(t,th)=>ss((t-TT[0]+.3)/.3)*ss((TT[1]+.4-t)/.4)*ss((th-TA[1]+.3)/.3)*ss((TA[0]+.5-th)/.4);
  const slR=(t,th)=>{const k=1-pm(t,th)*.92,b=.46+.5*ss((t-2.4)/2.2)*ss((16-t)/5)+k*ss((t-1.6)/1.6)*(.26*Math.max(0,Math.sin(th*2.5+t*1.1))**3+.16*Math.max(0,Math.sin(th*4-t*.7+1))**4)
    +.06*ss((t+.62)/.12)*ss((1.02-t)/.14)+.05*Math.max(0,Math.sin((th+1.7)*10))**2*ss((-1.62-th)/.25)*ss((th+2.9)/.4)*ss((1.4-t)/.6);return[WR.ax*fw(t)+b,WR.ay*fw(t)+b]};
  const surf=(t,th,o)=>{const c=cen(t),tg=cen(t+.05).sub(cen(t-.05)).normalize(),dx=V(1,0,0).addScaledVector(tg,-tg.x).normalize(),dy=tg.clone().cross(dx),[rx,ry]=slR(t,th);return c.addScaledVector(dx,Math.cos(th)*(rx+o)).addScaledVector(dy,Math.sin(th)*(ry+o))};
  const hem=tube(-.66,1.1,16,160,slR,hemM,null,t=>(t+.66)/1.76),hemIn=tube(-.67,1.4,5,48,(t,th)=>{const[a,b]=slR(t,th);return[a-.13,b-.13]},innerM);
  const sleeve=tube(1.1,30,70,96,slR,sleeveM,(t,th)=>1+.12*Math.exp(-(((t-7)/2)**2))*Math.max(0,Math.cos(th)));
  SG.add(hem,hemIn,sleeve);
  const sheet=(NA,NB,f,mat,uvf)=>{const pos=[],uv=[],I=[];for(let i=0;i<=NA;i++)for(let j=0;j<=NB;j++){const a=i/NA,b=j/NB,[t,th,o]=f(a,b),p=surf(t,th,o);pos.push(p.x,p.y,p.z);const w=uvf?uvf(a,b):[a,b];uv.push(w[0],w[1]);if(i<NA&&j<NB){const k=i*(NB+1)+j;I.push(k,k+NB+1,k+1,k+1,k+NB+1,k+NB+2)}}
   const g=new T.BufferGeometry();g.setIndex(I);g.setAttribute('position',new T.Float32BufferAttribute(pos,3));g.setAttribute('uv',new T.Float32BufferAttribute(uv,2));g.computeVertexNormals();return new T.Mesh(g,mat)};
  const tO=(a,b)=>.1+.045*Math.sin(PI*a)*ss(b/.25)*ss((1-b)/.12);
  SG.add(sheet(6,12,(a,b)=>[lerp(TT[0]+.08,TT[1]-.08,a),lerp(TA[0]-.12,TA[0]+.42,b),.035],loopM),sheet(10,36,(a,b)=>[lerp(TT[0],TT[1],a),lerp(TA[0],TA[1],b),tO(a,b)],tabM,(a,b)=>[b,a]));
  /* the patch (right wrist only, where the old drawing kept its loop tape): a disc a little over 1 mm thick on the tab, its merrowed edge a
     rolled bead standing proud, bent round the wrist */
  if(side<0){const RF=[.015,.12,.24,.36,.48,.58,.66,.74,.82,.88,.91,.925,.94,.955,.97,.985,.995,1,1.008],NS=112,pos=[],uv=[],I=[],ta=(PT.t-TT[0])/(TT[1]-TT[0]);
   const hF=f=>f>1.003?.0:f>=.925?.085+.065*Math.sqrt(Math.max(0,1-((f-.962)/.04)**2)):.085+.01*(1-f*f);
   RF.forEach((f,i)=>{for(let j=0;j<=NS;j++){const a=j/NS*PI*2,x=f*Math.cos(a),y=f*Math.sin(a),tt=PT.t+y*PR,th=PT.th+x*PR/Rm,p=surf(tt,th,tO((tt-TT[0])/(TT[1]-TT[0]),(th-TA[0])/(TA[1]-TA[0]))+.01+hF(f));pos.push(p.x,p.y,p.z);uv.push(.5+x*.5,.5+y*.5);if(i<RF.length-1&&j<NS){const k=i*(NS+1)+j;I.push(k,k+1,k+NS+1,k+1,k+NS+2,k+NS+1)}}});
   const g=new T.BufferGeometry();g.setIndex(I);g.setAttribute('position',new T.Float32BufferAttribute(pos,3));g.setAttribute('uv',new T.Float32BufferAttribute(uv,2));g.computeVertexNormals();
   const nn=g.attributes.normal,pp=surf(PT.t,PT.th,1).sub(surf(PT.t,PT.th,0)),i3=3*(NS+1);if(nn.getX(i3)*pp.x+nn.getY(i3)*pp.y+nn.getZ(i3)*pp.z<0){I.reverse();g.setIndex(I);g.computeVertexNormals()}
   const pa=new T.Mesh(g,patchM),ao=sheet(8,40,(a,b)=>{const r=PR*(.9+.35*a),q=b*PI*2,tt=PT.t+Math.sin(q)*r,th=PT.th+Math.cos(q)*r/Rm;return[tt,th,tO((tt-TT[0])/(TT[1]-TT[0]),(th-TA[0])/(TA[1]-TA[0]))+.006]},aoRM);ao.userData.noSh=1;SG.add(pa,ao)}
  const ao1=new T.Mesh(new T.PlaneGeometry(1,1),blobM.clone()),ao2=new T.Mesh(new T.PlaneGeometry(1,1),blobM.clone());
  G.add(mesh,SG,ao1,ao2);
  G.traverse(q=>{if(q.isMesh&&q.material!==innerM&&q!==ao1&&q!==ao2&&!q.userData.noSh){q.castShadow=true;q.receiveShadow=true}});
  /* idle: a seeded timetable of small habits, each hand on its own clock */
  let qs=side>0?4021:9277;const r=()=>(qs=qs*16807%2147483647)/2147483647,EV=[];
  {let t=1.2+r()*2;while(t<1500){const x=r(),ty=x<.2?'tap':x<.3?'tap2':x<.48?'rub':x<.6?'lift':x<.7?'press':x<.8?'scroll':x<.88?'stretch':x<.94?'drum':'grip',
    d={tap:.55,tap2:.95,rub:2.2+r()*1.2,lift:1.8+r()*1.4,press:1.3+r(),scroll:1.9+r()*.8,stretch:1.6+r()*.6,drum:1.4,grip:1.7}[ty];EV.push({t,ty,d,a:.75+r()*.45});t+=d+1.2+r()*4.2}}
  const LEN=EV[EV.length-1].t+EV[EV.length-1].d+2,tp=u=>u<.3?Math.sin(u/.3*PI/2):u<.5?Math.cos((u-.3)/.2*PI/2):u<.72?.1*Math.sin((u-.5)/.22*PI):0,env=(u,a,b)=>ss(u/a)*ss((1-u)/b),hump=(u,a,b)=>u>a&&u<b?Math.sin(PI*(u-a)/(b-a)):0;
  let ei=0;const fx=t=>{const o={lz:0,tilt:0,sl:0,sd:0,roll:0,ipf:0,hy:0,ix:0,mx:0};if(RM)return o;const tt=t%LEN;if(EV[ei].t>tt)ei=0;while(ei<EV.length-1&&EV[ei].t+EV[ei].d<tt)ei++;const e=EV[ei];if(tt<e.t||tt>e.t+e.d)return o;const u=(tt-e.t)/e.d,a=e.a;
   if(e.ty==='tap'){o.lz=.75*a*tp(u);o.tilt=.2*tp(u)}
   else if(e.ty==='tap2'){const v=u<.5?tp(u*2):.75*tp(u*2-1);o.lz=.7*a*v;o.tilt=.18*v}
   else if(e.ty==='rub'){const k=env(u,.15,.2);o.sd=.38*a*Math.sin(u*PI*5)*k;o.sl=.1*Math.sin(u*PI*10)*k;o.roll=.16*Math.sin(u*PI*5)*k;o.lz=.03*k}
   else if(e.ty==='lift'){const k=env(u,.22,.3);o.lz=1.15*a*k;o.sl=.4*k;o.tilt=.3*k;o.ipf=-.12*k;o.sd=.05*Math.sin(u*22)*k}
   else if(e.ty==='press'){const k=env(u,.25,.3);o.tilt=-.14*k;o.ipf=.25*k}
   else if(e.ty==='scroll'){const k=env(u,.12,.18),w=Math.sin(u*PI*4);o.sl=.7*a*w*k;o.lz=.06*k*Math.max(0,-Math.cos(u*PI*8));o.ipf=.18*w*k}
   else if(e.ty==='stretch'){const k=env(u,.3,.35);o.lz=.9*k;o.sd=.45*k;o.tilt=.45*k;o.ipf=-.35*k}
   else if(e.ty==='drum'){o.ix=.35*(hump(u,0,.25)+hump(u,.3,.55)*.8+hump(u,.6,.85)*.6);o.mx=.3*(hump(u,.12,.37)+hump(u,.45,.7)*.7)}
   else if(e.ty==='grip'){const k=env(u,.3,.3);o.hy=.7*a*k;o.lz=.4*(hump(u,0,.36)+hump(u,.6,.96))}
   return o};
  const F=JN.map(()=>new T.Matrix4()),tq=new T.Quaternion(),tv=V(),ts=V(1,1,1),frm=(p,dir,up)=>{const z=dir.clone().negate().normalize(),y=up.clone().addScaledVector(z,-up.dot(z)).normalize(),x=y.clone().cross(z);return new T.Matrix4().makeBasis(x,y,z).setPosition(p)};
  const rotX=a=>new T.Matrix4().makeRotationX(a),rotY=a=>new T.Matrix4().makeRotationY(a);
  const apply=o=>{const Wp=W0.clone().add(V(0,o.hy,0));F[wr].compose(Wp,Qw,ts);
   for(const c of'imrp'){const A=FA[c];for(let k=0;k<5;k++){const j=JX[c+k],pj=k?JX[c+(k-1)]:wr,m=F[pj].clone().multiply(REL[j]);
     if(k===0)m.multiply(rotX(-A[0]*.5)).multiply(rotY(SPR[c]));else if(k<4)m.multiply(rotX(-(A[k]+(c==='i'?o.ix:c==='m'?o.mx:0)*(k===1?1:.6))));F[j].copy(m)}}
   /* the thumb: the base stays put in the hand, the pad goes where the habit puts it, the chain is solved between */
   const D2=D20.clone().applyAxisAngle(B2s,-o.tilt),pad=PAD0.clone().addScaledVector(D2s,o.sl).addScaledVector(B2s,o.sd).add(V(0,0,o.lz+PADH)),IP=pad.clone().addScaledVector(D2,-.55*Ld),TIP=IP.clone().addScaledVector(D2,Ld);
   const c0=F[wr].clone().multiply(REL[JX.t0]),C=V().setFromMatrixPosition(c0),Yc=V().setFromMatrixColumn(c0,1),Dv=IP.clone().sub(C),dd=cl(Dv.length(),Math.abs(Lm-Lp)*1.01,(Lm+Lp)*.995),nD=Dv.normalize();
   const pole=pole0.clone().applyAxisAngle(nD,o.ipf*.6),aa=(Lm*Lm-Lp*Lp+dd*dd)/(2*dd),hh=Math.sqrt(Math.max(0,Lm*Lm-aa*aa)),pp=pole.addScaledVector(nD,-pole.dot(nD)).normalize(),MCP=C.clone().addScaledVector(nD,aa).addScaledVector(pp,hh);
   const nUp=nailUp0.clone().applyAxisAngle(D2,o.roll),y1=Yc.clone().lerp(nUp,.55).normalize();
   F[JX.t0].copy(frm(C,MCP.clone().sub(C),Yc));F[JX.t1].copy(frm(MCP,IP.clone().sub(MCP),y1));F[JX.t2].copy(frm(IP,D2,nUp));F[JX.t3].copy(frm(TIP,D2,nUp));
   bones.forEach((b,j)=>{F[j].decompose(b.position,b.quaternion,tv)});SG.position.copy(Wp);SG.quaternion.copy(Qw);
   /* contact shade under the pad and the joint */
   const ang=Math.atan2(D2.y,D2.x),h1=o.lz;ao1.position.set(pad.x+D2.x*.2,pad.y+D2.y*.2,.06);ao1.rotation.set(0,0,ang);ao1.scale.set(2.6,1.7,1);ao1.material.opacity=.6*Math.max(0,1-h1/1.1);
   ao2.position.set(IP.x-D2.x*.5,IP.y-D2.y*.5,.05);ao2.rotation.set(0,0,ang);ao2.scale.set(2.4,2.1,1);ao2.material.opacity=.28*Math.max(0,1-h1/1.4)};
  return{G,fx,apply,side,EV,pad:PAD0}};

 /* ---------- scene ---------- */
 let R=null,sc,cam,cv,occ,shP,sun,hands=[],on=false,raf=0,t0=performance.now(),sig='',key='';
 const build=()=>{cv=document.createElement('canvas');cv.className='h3c';cv.setAttribute('aria-hidden','true');
  try{R=new T.WebGLRenderer({canvas:cv,alpha:true,antialias:true})}catch(e){R=null;return false}
  R.setClearColor(0x000000,0);R.outputEncoding=T.sRGBEncoding;R.shadowMap.enabled=true;R.shadowMap.type=T.PCFShadowMap;
  sc=new T.Scene();cam=new T.PerspectiveCamera(30,1,10,10000);
  sc.add(new T.HemisphereLight(0x9fb0cc,0x1c1f25,.36));
  sun=new T.DirectionalLight(0xeaf0f7,1.15);sun.castShadow=true;sun.shadow.mapSize.set(2048,2048);sun.shadow.radius=3;sun.shadow.bias=-.0006;sc.add(sun,sun.target);
  const pl=new T.PointLight(0x9cb2d6,.2,0);pl.name='scr';sc.add(pl);
  hands=[mkHand(1),mkHand(-1)];hands.forEach(h=>sc.add(h.G));return true};
 const lay=o=>{const{DW,DH,g,s,x,y,W,H,hands:show}=o;if(!show){if(cv)cv.style.display='none';return false}
  if(!R&&!build())return false;if(!cv.parentNode)TB.sc.append(cv);cv.style.display='';
  const CMp=Math.max(DW,DH)/31.5,yg=g.yg,Dz=42*CMp;
  /* the canvas covers the lower part of the viewport, in device pixels */
  const rx0=Math.floor(-x/s)-2,rx1=Math.ceil((W-x)/s)+2,ry0=Math.max(Math.floor(-y/s),Math.floor(yg-9*CMp)),ry1=Math.ceil((H-y)/s)+2,rw=rx1-rx0,rh=ry1-ry0;
  const k=[DW,DH,yg,rx0,rx1,ry0,ry1,s].join();if(k===key)return true;key=k;
  Object.assign(cv.style,{left:rx0+'px',top:ry0+'px',width:rw+'px',height:rh+'px'});
  R.setPixelRatio(Math.min(2,(devicePixelRatio||1)*s));R.setSize(rw,rh,false);
  const ex=DW/2,ey=DH/2,fw=2*Math.max(ex-rx0,rx1-ex),fh=2*Math.max(ey-ry0,ry1-ey);
  cam.fov=2*Math.atan(fh/2/Dz)*180/PI;cam.aspect=fw/fh;cam.near=2*CMp;cam.far=90*CMp;cam.setViewOffset(fw,fh,rx0-(ex-fw/2),ry0-(ey-fh/2),rw,rh);cam.position.set(ex,-ey,Dz);cam.lookAt(ex,-ey,0);cam.updateProjectionMatrix();
  /* an invisible tablet that hides whatever goes behind it, and a sheet on its face that only catches the hands' shadows */
  if(occ){sc.remove(occ);occ.geometry.dispose()}{const r=g.r,sh=new T.Shape();sh.moveTo(r,0);sh.lineTo(DW-r,0);sh.quadraticCurveTo(DW,0,DW,-r);sh.lineTo(DW,-DH+r);sh.quadraticCurveTo(DW,-DH,DW-r,-DH);sh.lineTo(r,-DH);sh.quadraticCurveTo(0,-DH,0,-DH+r);sh.lineTo(0,-r);sh.quadraticCurveTo(0,0,r,0);
   const eg=new T.ExtrudeGeometry(sh,{depth:2.4*CMp,bevelEnabled:false});eg.translate(0,0,-2.4*CMp);occ=new T.Mesh(eg,occM);occ.renderOrder=-1;sc.add(occ)}
  if(!shP){shP=new T.Mesh(new T.PlaneGeometry(1,1),new T.ShadowMaterial({opacity:.5}));shP.receiveShadow=true;sc.add(shP)}shP.scale.set(DW,DH,1);shP.position.set(DW/2,-DH/2,.4);
  /* a narrow bezel (the mid-size layout) gets a slightly smaller grip and the thumb set further out, so it stays on the rubber */
  const bc=g.bl/CMp,hk=cl(bc/2.25,.86,1);hands.forEach(h=>{h.pad.x=bc<2?1.1:1.25;h.G.position.set(h.side>0?0:DW,-yg,0);h.G.scale.set(CMp*hk*h.side,CMp*hk,CMp*hk)});U.cm.value=CMp*hk;
  const L=V(-.45,.7,.55).normalize();sun.target.position.set(DW/2,-yg,0);sun.position.copy(sun.target.position).addScaledVector(L,60*CMp);
  const c=sun.shadow.camera;c.left=-DW*.72;c.right=DW*.72;c.top=DH*.7;c.bottom=-DH*.95;c.near=10*CMp;c.far=120*CMp;c.updateProjectionMatrix();
  sc.getObjectByName('scr').position.set(DW/2,-DH/2,3*CMp);sig='';return true};
 /* redraw only when something moved by a quarter of a device pixel */
 const tick=now=>{raf=requestAnimationFrame(tick);if(!on||!R||!key)return;const t=window.__h3t!=null?window.__h3t:(now-t0)/1000,O=hands.map(h=>h.fx(t)),cm=hands[0].G.scale.y,q=v=>Math.round(v*cm*4);
  const sg=O.map(o=>[o.lz,o.tilt*2,o.sl,o.sd,o.roll*2,o.ipf*2,o.hy,o.ix*3,o.mx*3].map(q).join()).join('|');if(sg===sig)return;sig=sg;
  hands.forEach((h,i)=>h.apply(O[i]));R.render(sc,cam)};
 const run=v=>{on=v;if(v&&!raf)raf=requestAnimationFrame(tick);if(!v&&raf){cancelAnimationFrame(raf);raf=0}};
 window.__h3d=()=>({sc,cam,R,sun,shP,hands,PADH,RAD,NAIL,WR});return{lay,run}};
 return{ok:true,lay:o=>{if(!o.hands&&!IM)return false;IM=IM||boot();return IM.lay(o)},run:v=>{if(IM)IM.run(v)}}})();
const tabLay=()=>{const W=innerWidth,H=innerHeight,m=W<900,hands=W>=700,top=Math.round($('.top').getBoundingClientRect().bottom)||64,sab=tSab();
 let s=1,bl,bt,bb,cw,ch,x,y,hs=1,g;
 if(!m){bl=88;bt=46;bb=54;hs=.86;const mx=hands?Math.min(280,W*.15):0,my=hands?70:0,aw=W-48,ah=H-top-34;cw=1000;s=Math.min(1.35,(aw-mx)/(cw+2*bl));
  if(s<.92){s=.92;cw=Math.max(800,Math.floor((aw-mx)/s-2*bl));s=Math.min(s,(aw-mx)/(cw+2*bl))}
  ch=Math.max(500,Math.min(620,Math.round(ah/s-bt-bb-my)));s=Math.min(s,ah/(ch+bt+bb+my));
  const dw=(cw+2*bl)*s,dh=(ch+bt+bb)*s;x=(W-dw)/2;y=top+10+Math.max(0,ah-dh-my*s)*.6;g={r:34,o:7,L:106,ia:44,it:bt-14,ib:bb-16,sc:21,bl,bt,bb}}
 else if(!hands){bl=10;bt=24;bb=20;const dw=Math.min(W-8,640);cw=dw-2*bl;ch=Math.max(300,H-top-2-8-sab-bt-bb);x=(W-dw)/2;y=top+2;g={r:24,o:4,L:58,ia:bl-4,it:bt-9,ib:bb-7,sc:9,bl,bt,bb}}
 else{bl=64;bt=40;bb=50;hs=.7;const dw=Math.min(W-100,780);cw=dw-2*bl;ch=Math.max(300,H-top-8-46-sab-bt-bb);x=(W-dw)/2;y=top+8;g={r:30,o:6,L:88,ia:22,it:bt-12,ib:bb-14,sc:15,bl,bt,bb}}
 const DW=cw+2*bl,DH=ch+bt+bb;g.yg=Math.round(DH*(DH>DW?.7:.6));g.hs=hs;
 wA.classList.toggle('m',m);wA.classList.toggle('n',!m&&cw<900);wA.style.width=cw+'px';wA.style.height=ch+'px';TB.gl.style.width=cw+'px';TB.gl.style.height=ch+'px';
 TB.dev.style.cssText=`--bl:${bl}px;--bt:${bt}px;--bb:${bb}px;--r:${g.r}px;width:${DW}px;height:${DH}px`;
 TB.sc.style.transform=s===1?'':`scale(${s.toFixed(4)})`;
 Object.assign(TB.hold.style,{left:x.toFixed(1)+'px',top:y.toFixed(1)+'px',width:(DW*s).toFixed(1)+'px',height:(DH*s).toFixed(1)+'px'});
 TB.el.style.setProperty('--drop',Math.round(H-y+40)+'px');
 TB.hl.style.transformOrigin=`${f1(-100*hs)}px ${f1(g.yg+230*hs)}px`;TB.hr.style.transformOrigin=`${f1(DW+100*hs)}px ${f1(g.yg+230*hs)}px`;
 TB.el.classList.toggle('h3',!!H3.lay({DW,DH,g,s,x,y,W,H,hands}));
 const key=[DW,DH,bl,bt,bb,hands,hs].join();if(TB.key===key)return;TB.key=key;
 for(const e of[TB.deco,TB.hl,TB.hr]){e.setAttribute('width',DW);e.setAttribute('height',DH);e.setAttribute('viewBox',`0 0 ${DW} ${DH}`)}
 TB.deco.innerHTML=tDeco(DW,DH,g,m&&!hands,hands);[TB.hl,TB.hr].forEach((e,i)=>{e.style.display=hands?'':'none';e.innerHTML=hands?tHand(DW,DH,g,i?-1:1,hs,i?'r':'l'):''})};
const tabShow=on=>{if(on)tabLay();TB.el.classList.toggle('on',on);H3.run(on)};
addEventListener('resize',()=>{if(TB.el.classList.contains('on'))tabLay()});
wA.addEventListener('submit',e=>{e.preventDefault();const f=e.target,er=$('#tErr'),sb=f.querySelector('[type=submit]'),t0=sb.textContent;
 const say=(t,el)=>{er.style.color='';er.textContent=t;wA.querySelectorAll('[aria-invalid]').forEach(x=>x.removeAttribute('aria-invalid'));if(el){if(el.matches('input:not([type=checkbox])'))el.setAttribute('aria-invalid','true');el.focus();shake(el)}};
 const undo=r=>{sb.disabled=false;sb.textContent=t0;return r};
 if(f.id==='tForm'||f.id==='tReset'){const inp=$('#tEmail'),v=inp.value.trim();if(!/^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/.test(v)){say('Enter an email address like name@example.com.',inp);return}AU.email=v;
  if(f.id==='tReset'){busy(sb,'Sending');const a=API();(a?a.resetPassword(v):new Promise(r=>setTimeout(()=>r({ok:true}),700))).then(r=>{if(!r.ok){undo();say(aErr(r));return}AU.step='sent';drawAuth()});return}
  const pw=$('#tPw'),p=pw.value;if(AU.mode==='signup'&&p.length<8){say('Use 8 or more characters for your password.',pw);return}if(!p){say('Enter your password.',pw);return}
  busy(sb,AU.mode==='signup'?'Creating your account':'Logging in');const a=API();
  if(!a){setTimeout(()=>{AU.step=AU.mode==='signup'?1:'done';drawAuth()},700);return}
  (AU.mode==='signup'?a.emailSignUp(v,p):a.emailSignIn(v,p)).then(r=>{if(!r.ok){undo();say(aErr(r),r.code==='weak'||r.code==='password'?pw:r.code==='taken'?inp:null);if(r.code==='taken')er.textContent='That email already has an account. Log in instead.';return}afterSign(r.data)});return}
 if(f.id==='tProf'){const nk=$('#tNick'),yr=$('#tYear'),n=nk.value.trim(),yv=yr.value.trim(),y=+yv,ag=k=>f.querySelector(`[data-agr=${k}]`).checked;
  if(!NICK.test(n)){say('Use 2 to 20 letters, numbers or _ for your nickname.',nk);return}
  if(AU.nickOk===n+':no'){say('That nickname is taken. Try another.',nk);return}
  if(!/^\d{4}$/.test(yv)||y<YR-100||y>YR){say('Enter the year you were born, like 1990.',yr);return}
  if(y>YR-MINAGE){say(`You need to be ${MINAGE} or older to create an account.`,yr);return}
  if(!ag('terms')||!ag('privacy')){say('Agree to the Terms and the Privacy Policy to continue.',f.querySelector(ag('terms')?'[data-agr=privacy]':'[data-agr=terms]'));return}
  AU.nick=n;AU.year=y;AU.mkt=ag('mkt');busy(sb,'Saving');const a=API();
  if(!a){setTimeout(()=>{AU.step=2;drawAuth()},600);return}
  a.register({nickname:n,birthYear:y,terms:true,privacy:true,marketing:AU.mkt}).then(r=>{if(!r.ok){undo();say(r.code==='taken'?'That nickname is taken or not allowed. Try another.':aErr(r),r.code==='taken'?nk:r.code==='age'?yr:null);return}applySess(r.data);AU.mode='signup';AU.step=2;drawAuth()})}});
/* nickname: checked as you type, like the real form */
wA.addEventListener('input',e=>{const t=e.target;if(t.id==='tYear'){t.value=t.value.replace(/\D/g,'').slice(0,4);return}if(t.id!=='tNick')return;const st=$('#tNickS'),n=t.value.trim();clearTimeout(AU.nkT);st.className='nks';t.removeAttribute('aria-invalid');
 if(!n){st.textContent='2 to 20 letters, numbers or _';return}if(!NICK.test(n)){st.textContent=n.length<2?'At least 2 characters.':'Only letters, numbers and _ work.';return}
 st.textContent='Checking';AU.nkT=setTimeout(()=>{const a=API();(a?a.checkNickname(n):Promise.resolve({ok:true,data:{available:!/^(admin|peace|wewantpeace)$/i.test(n)}})).then(r=>{if(t.value.trim()!==n)return;if(!r.ok){st.textContent='';return}const okN=r.data.available;AU.nickOk=n+(okN?':ok':':no');st.className='nks '+(okN?'av':'tk');st.textContent=okN?'Available':'Taken. Try another.'})},400)});
/* agree to all ticks the three boxes; ticking all three ticks it */
wA.addEventListener('change',e=>{const t=e.target;if(t.matches('[data-all]')){wA.querySelectorAll('[data-agr]').forEach(x=>x.checked=t.checked)}else if(t.matches('[data-agr]')){const all=wA.querySelector('[data-all]');all.checked=[...wA.querySelectorAll('[data-agr]')].every(x=>x.checked)}const er=$('#tErr');if(er&&t.matches('[type=checkbox]'))er.textContent=''});
wA.addEventListener('click',e=>{const t=e.target;
 const so=t.closest('[data-sso]');if(so){const P=so.dataset.sso,a=API(),tx=so.textContent;busy(so,'Connecting to '+P);
  if(!a){if(!AU.email)AU.email=P==='Apple'?'you@icloud.com':'you@gmail.com';setTimeout(()=>{AU.step=AU.mode==='signup'?1:'done';drawAuth()},900);return}
  a.signIn(P.toLowerCase()).then(r=>{if(!r.ok){so.disabled=false;so.textContent=tx;const er=$('#tErr');if(er)er.textContent=aErr(r);return}afterSign(r.data)});return}
 const pv=t.closest('[data-pwv]');if(pv){const i=$('#tPw'),on=i.type==='password';i.type=on?'text':'password';pv.textContent=on?'Hide':'Show';pv.setAttribute('aria-pressed',on);pv.setAttribute('aria-label',on?'Hide password':'Show password');i.focus();return}
 if(t.closest('[data-forgot]')){const em=$('#tEmail');if(em&&em.value.trim())AU.email=em.value.trim();AU.mode='login';AU.step='reset';drawAuth();return}
 if(t.closest('[data-back]')){const s0=AU.step;if(s0===1&&AU.need){const a=API();if(a)a.signOut();AU.need=false}if(s0==='reset'||s0==='sent')AU.mode='login';AU.step=s0===3?2:0;drawAuth();return}
 const rs=t.closest('[data-resend]');if(rs){$('#tErr').textContent='A new code is on its way.';rs.disabled=true;return}
 const c=t.closest('[data-cc]');if(c){const k=c.dataset.cc,i=AU.sel.indexOf(k);if(i>=0)AU.sel.splice(i,1);else if(AU.sel.length>=2){$('#tErr').textContent='Free follows 2 countries. Pro follows 5, Pro+ as many as you like.';return}else AU.sel.push(k);$('#tErr').textContent='';wA.querySelectorAll('[data-cc]').forEach(b=>b.setAttribute('aria-pressed',AU.sel.includes(b.dataset.cc)));return}
 if(t.closest('[data-skip]')){AU.sel=[];AU.step=3;drawAuth();return}
 if(t.closest('[data-next]')){AU.step=3;drawAuth();return}
 const g=t.closest('.tg');if(g){g.setAttribute('aria-checked',g.getAttribute('aria-checked')!=='true');return}
 const dn=t.closest('[data-done]');if(dn){const a=API();if(!a){AU.step='done';drawAuth();return}
  const on=k=>{const x=wA.querySelector(`[data-k=${k}]`);return!!x&&x.getAttribute('aria-checked')==='true'},wk=on('wk');busy(dn,'Saving');
  Promise.all([...AU.sel.slice(0,2).map(cc=>a.follow(cc,{fast:on('fast'),verified:on('ver')})),wk!==!!AU.mkt?a.setMarketing(wk):null]).then(()=>a.session()).then(r=>{if(r.ok)applySess(r.data);AU.step='done';drawAuth()});return}
 if(t.closest('[data-logout]')){const a=API();if(a)a.signOut();AU.user=null;AU.need=false;AU.plan=null;planUI();markSigned();AU.mode='login';AU.step=0;drawAuth();toast('Logged out. Your countries stay on this device until you log in again.',{ic:'info'});return}});
let pendingTour=false;
/* metric events: someone reached the end of today's brief; someone arrived from a shared link */
const caughtObs='IntersectionObserver' in window?new IntersectionObserver(es=>{if(!es.some(x=>x.isIntersecting))return;const a=API();if(a&&!AU.cu){AU.cu=1;a.track('caught_up',{cards:BRIEF.length,edition_date:CAP.toISOString().slice(0,10)})}}):null;
const watchCaught=()=>{if(caughtObs)document.querySelectorAll('.caught,.nfoot').forEach(x=>caughtObs.observe(x))};if(API()&&caughtObs){const cuT=setInterval(()=>{if(AU.cu)clearInterval(cuT);else watchCaught()},3000)}
{const q=new URLSearchParams(location.search),rf=q.get('ref')||'',a=API();if(a&&/^share/.test(rf))a.track('share_landing',{channel:q.get('ch')||rf.replace(/^share[_-]?/,'')||'link'})}
{const a=API();if(a)a.session().then(r=>{if(!r.ok)return;applySess(r.data);if(AU.need&&/^#(signup|login)$/.test(location.hash)){AU.mode='signup';AU.step=1;drawAuth()}})}
const finishAuth=()=>{if(AU.step!=='done')return;const first=AU.mode==='signup';AU.user=AU.user||{email:AU.email||'you@example.com'};if(first&&!API())fol=AU.sel.slice(0,2);drawFollow();markSigned();AU.step=0;
 let seen=false;try{seen=localStorage.getItem('wwp-tour')==='1'}catch(e){}
 pendingTour=HK.cabin&&(first||!seen);if(!HK.cabin)$('#listP').innerHTML=paperHTML();location.hash=HK.cabin?'window':'list';
 setTimeout(()=>toast(first?(fol.length?`Account created. Following ${fol.map(c=>NM[c]).join(' and ')}; alerts are on.`:'Account created. Follow a country from any card to get alerts.'):`Logged in as ${AU.user.nick||AU.user.email}.`,{ic:'ok'}),HK.cabin?900:200)};
/* onboarding: five notes that point at the real controls, never a modal */
const TOUR=[{v:'window',k:'window',h:'This is the window',p:()=>`Pins are today's verified changes. Tap ${esc(S[KY].lb)} to see who reported it: ${S[KY].n} outlets, each with a link.`},
 {v:'board',k:'board',h:'The board',p:()=>'Today\'s brief: five changes, then you\'re done. Each names its outlets, and red or green shows whether reporting is rising or easing.'},
 {v:'console',k:'console',h:'The console',p:()=>fol.length?`Alerts for ${fol.map(c=>NM[c]).join(' and ')} are on: at most 5 a day, never the same event twice. The time machine goes back 7 days.`:'Follow a country and its verified changes reach you here: at most 5 a day, never the same event twice.'},
 {v:'shelf',k:'shelf',h:'The shelf',p:()=>'Put the globe on your desktop and lock screen, or share a card that always carries its source count.'},
 {v:'window',k:'list',h:'Keys 1 to 5',p:()=>'Press 1 to 5, or use these keys, to move around. List opens today\'s brief as a paper you can read without the globe.'}];
let co=-1;
const coPlace=()=>{if(co<0)return;const c=$('#coach');if(innerWidth<900){c.style.left='';c.style.top='';return}const k=$(`.rail .key[data-v="${TOUR[co].k}"]`);if(!k)return;const r=k.getBoundingClientRect(),h=c.offsetHeight;c.style.left=(r.right+18)+'px';c.style.top=Math.max(76,Math.min(innerHeight-h-16,r.top+r.height/2-h/2))+'px'};
const coShow=()=>{const T=TOUR[co];$('#coN').textContent=`${co+1} of ${TOUR.length}`;$('#coH').textContent=T.h;$('#coP').textContent=T.p();$('#coD').innerHTML=TOUR.map((x,k)=>`<i class="${k===co?'on':''}"></i>`).join('');$('#coB').hidden=co===0;$('#coX').textContent=co===TOUR.length-1?'Done':'Next';
 $$('.key').forEach(a=>a.classList.toggle('hl',a.dataset.v===T.k));$('#coach').classList.add('on');coPlace()};
const coGo=k=>{co=k;const T=TOUR[co];if(location.hash.slice(1)!==T.v)location.hash=T.v;coShow()};
const endTour=()=>{if(co<0)return;co=-1;$('#coach').classList.remove('on');$('#coRing').classList.remove('on');$$('.key.hl').forEach(a=>a.classList.remove('hl'));try{localStorage.setItem('wwp-tour','1')}catch(e){}};
$('#coX').onclick=()=>{if(co<TOUR.length-1)coGo(co+1);else{endTour();toast('Tour done. Press 1 to 5, or the keys, to move around the cabin.',{ic:'ok'})}};$('#coB').onclick=()=>{if(co>0)coGo(co-1)};$('#coSkip').onclick=endTour;
/* ambient motion, driven from the frame loop so it survives the walls moving between 3D and flat */
const tkEl=$('#tk'),WEL={board:$('#wBoard'),console:$('#wCons'),shelf:$('#wShelf'),access:$('#wAuth')};let tkW=0;
const amb=t=>{if(RM)return;const v=paperOn?'':HK.cabin?view:'console';
 if(v==='board'){if(!tkW)tkW=tkEl.scrollWidth/2;if(tkW)tkEl.style.transform=`translateX(${(-(t*36)%tkW).toFixed(1)}px)`}
 if(v==='console'){const a=(t*60)%360;$('#sweep').style.transform=`rotate(${a.toFixed(1)}deg)`;blips.forEach(b=>{const d=(a-b.dataset.a+360)%360;b.style.opacity=(.25+.75*Math.exp(-d/70)).toFixed(3)})}
 const w=HK.cabin&&WEL[v];if(w){const sn=w.querySelector('.scan'),hh=w.offsetHeight,q=(t%8)/8;sn.style.opacity=q<.85?'1':'0';sn.style.transform=`translateY(${(q*(hh+150)-150).toFixed(1)}px)`}};
markSigned();
/* reactions: every action answers on screen, where it happened, and can be undone */
const TI={ok:'<svg viewBox="0 0 20 20"><path d="M5 10.4l3.3 3.3L15.2 6.8"/></svg>',info:'<svg viewBox="0 0 20 20"><circle cx="10" cy="10" r="7.2"/><path d="M10 9.2v4.6"/><circle class="f" cx="10" cy="6.4" r="1"/></svg>',lock:'<svg viewBox="0 0 20 20"><rect x="4.8" y="8.8" width="10.4" height="8" rx="1.6"/><path d="M7.2 8.8V6.9a2.8 2.8 0 0 1 5.6 0v1.9"/></svg>',send:'<svg viewBox="0 0 20 20"><path d="M3.2 9.6 16.8 3.4 12.4 16.9 9.6 11.3z"/><path d="M9.6 11.3 16.8 3.4"/></svg>',copy:'<svg viewBox="0 0 20 20"><rect x="7" y="7" width="9" height="9" rx="2"/><path d="M13 7V5.5A1.5 1.5 0 0 0 11.5 4h-6A1.5 1.5 0 0 0 4 5.5v6A1.5 1.5 0 0 0 5.5 13H7"/></svg>'};
const TS=$('#toast');
const toast=(msg,o={})=>{const ic=o.ic||'ok',el=document.createElement('div');el.className='ti ti-'+ic;el.setAttribute('role',ic==='lock'?'alert':'status');
 el.innerHTML=`<span class="tic" aria-hidden="true">${TI[ic]}</span><span class="tm"></span>${o.act?`<button class="ta">${esc(o.act)}</button>`:''}${o.link?`<a class="ta" href="${esc(o.link[1])}">${esc(o.link[0])}</a>`:''}<button class="tx" aria-label="Dismiss"></button>`;
 el.querySelector('.tm').textContent=msg;
 const kill=()=>{if(el._k)return;el._k=1;clearTimeout(el._t);el.classList.add('out');el.classList.remove('in');setTimeout(()=>el.remove(),260)};
 el.addEventListener('click',e=>{const a=e.target.closest('.ta');if(a){if(a.tagName==='BUTTON'&&o.fn)o.fn();kill();return}if(e.target.closest('.tx'))kill()});
 el.addEventListener('pointerenter',()=>clearTimeout(el._t));el.addEventListener('pointerleave',()=>{if(!el._k)el._t=setTimeout(kill,2200)});
 TS.append(el);const all=[...TS.children].filter(x=>!x._k);if(all.length>(innerWidth<900?2:3))all[0]._kill();el._kill=kill;
 requestAnimationFrame(()=>requestAnimationFrame(()=>el.classList.add('in')));el._t=setTimeout(kill,o.ms||(o.act||o.link?6000:4200));return el};
const vis=el=>{if(!el)return null;const r=el.getBoundingClientRect();return r.width>1&&r.height>1&&r.bottom>0&&r.top<innerHeight&&r.right>0&&r.left<innerWidth?r:null};
const pulse=el=>{if(!el)return;el.classList.remove('pulse');void el.offsetWidth;el.classList.add('pulse');setTimeout(()=>el.classList.remove('pulse'),900)};
const shake=el=>{if(!el)return;el.classList.remove('shake');void el.offsetWidth;el.classList.add('shake');setTimeout(()=>el.classList.remove('shake'),460)};
/* a chip with the country's name flies from the button into the list, then the list glows */
const fly=(r0,label,to)=>{const b=vis(to);if(!b)return;if(RM||!r0||!document.body.animate){pulse(to);return}
 const c=document.createElement('div');c.className='fly';c.setAttribute('aria-hidden','true');c.innerHTML=`<span class="fd"></span>${esc(label)}`;document.body.append(c);
 const w=c.offsetWidth,h=c.offsetHeight,x0=r0.left+r0.width/2-w/2,y0=r0.top+r0.height/2-h/2,x1=b.left+b.width/2-w/2,y1=b.top+Math.min(b.height/2,28)-h/2,mx=(x0+x1)/2,my=Math.min(y0,y1)-Math.min(140,Math.abs(x1-x0)*.25+60);
 const a=c.animate([{transform:`translate(${x0}px,${y0}px) scale(.9)`,opacity:0},{transform:`translate(${x0}px,${y0-10}px) scale(1.06)`,opacity:1,offset:.12},{transform:`translate(${mx}px,${my}px) scale(1)`,opacity:1,offset:.55},{transform:`translate(${x1}px,${y1}px) scale(.42)`,opacity:.15}],{duration:680,easing:'cubic-bezier(.45,0,.25,1)',fill:'forwards'});
 a.onfinish=()=>{c.remove();pulse(to)}};
const cabinMode=()=>HK.mode?HK.mode():'list';
const folTarget=()=>{if(cabinMode()==='cabin'&&view==='board'&&!paperOn){const f=vis($('#follow'))&&$('#follow');if(f)return f}return[...$$('.rail .key[data-v=board]'),...$$('.tabs .key[data-v=board]'),$('#accBtn'),$('#suBtn')].find(e=>vis(e))||null};
const badge=()=>{if(cabinMode()==='cabin'&&view==='board'&&!paperOn)return;$$('.key[data-v=board]').forEach(k=>{let b=k.querySelector('.bdg');if(!b){b=document.createElement('span');b.className='bdg';b.setAttribute('aria-label','new in Following');k.append(b)}b.textContent=(+b.textContent||0)+1})};
/* following */
/* the real follow list: changes on screen at once, then on the server; put back if the server says no */
const syncFol=(cc,add)=>{const a=API();if(!a||!AU.user)return;(add?a.follow(cc):a.unfollow(cc)).then(r=>{if(r.ok)return;const i=fol.indexOf(cc);if(add&&i>=0)fol.splice(i,1);else if(!add&&i<0)fol.push(cc);drawFollow();HK.refreshCard&&HK.refreshCard();
 toast(r.code==='limit'?`That is the most your plan follows${r.limit?`, ${r.limit} countries`:''}. Unfollow one first, or see plans.`:`Could not ${add?'follow':'unfollow'} ${NM[cc]}. ${aErr(r)}`,{ic:r.code==='limit'?'lock':'info',link:r.code==='limit'?['See plans','#plans']:null})})};
const follow=(cc,from)=>{if(fol.includes(cc))return;const r0=from&&from.getBoundingClientRect(),lim=LIM();
 if(fol.length>=lim){shake(from);toast(AU.plan==='pro'?`Pro follows 5 countries. Unfollow one on the board, or move to Pro+ to follow as many as you like.`:`Free follows 2 countries. Unfollow one on the board, or follow 5 with Pro.`,{ic:'lock',link:['See plans','#plans'],ms:7000});return}
 fol.push(cc);fNew=cc;drawFollow();HK.refreshCard&&HK.refreshCard();fly(r0,NM[cc],folTarget());badge();syncFol(cc,true);
 const onB=cabinMode()==='cabin'&&view==='board';
 toast(AU.user?`Following ${NM[cc]}. Verified changes there reach you, at most ${AU.plan==='plus'?100:AU.plan?20:5} a day.`:`Following ${NM[cc]} on this device. Create a free account to get alerts.`,{ic:'ok',act:'Undo',fn:()=>unfollow(cc,1),link:!AU.user?['Sign up','#signup']:onB?null:['See your list','#board']})};
const unfollow=(cc,quiet)=>{const i=fol.indexOf(cc);if(i<0)return;syncFol(cc,false);const row=$(`#follow .row3[data-cc="${cc}"]`);
 const done=()=>{const k=fol.indexOf(cc);if(k>=0)fol.splice(k,1);drawFollow();HK.refreshCard&&HK.refreshCard()};
 if(row&&!RM&&vis(row)){row.classList.add('gone');setTimeout(done,220)}else done();
 if(!quiet)toast(`Unfollowed ${NM[cc]}. No more alerts from there.`,{ic:'info',act:'Undo',fn:()=>{if(fol.includes(cc))return;if(fol.length>=LIM()){toast('Your list is full again. Unfollow another country first.',{ic:'lock'});return}fol.splice(Math.min(i,fol.length),0,cc);fNew=cc;drawFollow();HK.refreshCard&&HK.refreshCard();syncFol(cc,true)}})};
/* hiding a topic takes it off the brief, the paper and the globe */
const topicT=t=>{const k=t.dataset.topic,on=!hid.has(k),nm=t.textContent.trim();if(on)hid.add(k);else hid.delete(k);$$(`[data-topic="${k}"]`).forEach(b=>b.setAttribute('aria-pressed',on));drawBrief();if(typeof tickAll==='function')tickAll();window.dispatchEvent(new Event('wwp-range'));
 const n=S.filter(s=>s.topic===k&&recent(s)).length;
 toast(on?`${nm} hidden: ${n} ${n===1?'story':'stories'} left your alerts, the brief and the globe.`:`${nm} is back in your alerts, the brief and on the globe.`,{ic:on?'info':'ok',act:on?'Undo':null,fn:()=>topicT(t)})};

/* alert and email switches belong to the account (window.WWP_API): after login the console is set from the server,
   each change is saved at once and put back if the server says no. Logged out, a switch asks for an account first;
   hiding a topic still works on this device */
const ALS={};let alBusy=0;
const alEls=()=>({verified:$('#alerts [data-lamp]'),fast:$('#alerts .guard .tg'),quiet:$('#alerts [data-quiet]'),weekly:[...$$('#wCons .tg:not([data-pro])')].find(g=>!g.closest('#alerts'))});
const alHid=()=>[...$$('#alerts [data-topic]')].filter(b=>b.getAttribute('aria-pressed')==='true').map(b=>b.dataset.topic);
const alRead=()=>{const o={hidden:alHid()};for(const[k,g]of Object.entries(alEls()))if(g)o[k]=g.getAttribute('aria-checked')==='true';return o};
const alApply=p=>{if(!p)return;alBusy=1;try{const E=alEls();
 for(const k of['verified','fast','quiet','weekly']){const g=E[k],on=p[k];if(!g||typeof on!=='boolean')continue;g.setAttribute('aria-checked',on);
  if(k==='verified'){$('#lpA').classList.toggle('on',on);$('#lpAt').textContent=on?'Alerts on':'Alerts off'}
  if(k==='quiet'){$('#lpQ').classList.toggle('on',on);$('#lpQt').textContent=on?'Quiet hours on':'Quiet hours off'}
  if(k==='fast'&&on){const gd=g.closest('.guard');if(gd&&!gd.classList.contains('up'))guardT(gd)}}
 if(typeof p.weekly==='boolean')AU.mkt=p.weekly;
 if(Array.isArray(p.hidden)){$$('#alerts [data-topic]').forEach(b=>{const k=b.dataset.topic;if(p.hidden.includes(k))hid.add(k);else hid.delete(k)});$$('[data-topic]').forEach(b=>b.setAttribute('aria-pressed',hid.has(b.dataset.topic)));drawBrief();if(typeof tickAll==='function')tickAll();window.dispatchEvent(new Event('wwp-range'))}
 Object.assign(ALS,alRead())}finally{alBusy=0}};
Object.assign(ALS,alRead());
const alSave=()=>{const a=API();if(alBusy||!AU.user||!a||!a.setAlerts)return;const now=alRead(),d={};
 for(const k of['verified','fast','quiet','weekly'])if(k in now&&now[k]!==ALS[k])d[k]=now[k];
 if(now.hidden.join()!==(ALS.hidden||[]).join()){d.hide={};$$('#alerts [data-topic]').forEach(b=>d.hide[b.dataset.topic]=b.getAttribute('aria-pressed')==='true')}
 if(!Object.keys(d).length)return;const prev={...ALS};Object.assign(ALS,now);if('weekly' in d)AU.mkt=d.weekly;
 a.setAlerts(d).then(r=>{if(!r.ok){alApply(prev);toast(`Could not save that change. ${aErr(r)}`,{ic:'info'});return}
  const ps=r.data&&r.data.push;
  if(ps==='blocked')toast('Saved. This browser blocks notifications from us. Allow them in its site settings to get alerts here.',{ic:'info'});
  else if(ps==='unsupported')toast('Saved. This browser cannot show notifications. The app can.',{ic:'info'})})};
/* logged out, a switch here would change nothing real, so it asks for an account (a locked Pro switch keeps its own message) */
$('#wCons').addEventListener('click',e=>{const g=e.target.closest('.tg');if(!g||AU.user||!API())return;if(g.hasAttribute('data-pro')&&!AU.plan)return;
 e.stopPropagation();shake(g);toast('Log in to set alerts and email. They follow your account to every device.',{ic:'info',link:['Log in','#login']})},true);
$('#wCons').addEventListener('click',alSave);addEventListener('wwp-range',alSave);
{const a=API();if(a&&a.onAlerts)a.onAlerts(alApply)}

/* sheets: share, feedback, checkout; Esc or the backdrop closes the top one */
let lastF=null;
const sheetOpen=id=>{const o=$(id);if(!o.classList.contains('on'))lastF=document.activeElement;o.classList.add('on');document.body.classList.add('sheet');setTimeout(()=>{const f=o.querySelector('input:not([readonly]),textarea,select');if(f&&matchMedia('(pointer:fine)').matches)f.focus({preventScroll:true})},80)};
const sheetClose=o=>{o.classList.remove('on');if(o.id==='share')shStop();if(!$('#share.on,#fbOv.on,#buyOv.on'))document.body.classList.remove('sheet');try{lastF&&lastF.focus&&lastF.focus({preventScroll:true})}catch(e){}};
$$('#share,#fbOv,#buyOv').forEach(o=>o.addEventListener('click',e=>{if(e.target===o||e.target.closest('[data-x]'))sheetClose(o)}));
addEventListener('keydown',e=>{if(e.key!=='Escape')return;const o=[...$$('#share.on,#fbOv.on,#buyOv.on')].pop();if(o){e.stopImmediatePropagation();e.preventDefault();sheetClose(o)}},true);

/* share: the phone comes up, its own share sheet opens, the post is written and sent */
const APPS={msg:{n:'Messages',k:'chat',ic:'<svg viewBox="0 0 24 24"><path d="M4 11.3c0-3.9 3.6-6.8 8-6.8s8 2.9 8 6.8-3.6 6.8-8 6.8c-1 0-2-.1-2.9-.4L5 19.4l1.1-3.3C4.8 14.9 4 13.2 4 11.3z"/></svg>'},
 tg:{n:'Telegram',k:'chat',ic:'<svg viewBox="0 0 24 24"><path d="M3.6 11.3 19.8 4.6l-3 14.6-5-3.8"/><path d="M19.8 4.6 9.2 13.4l-.4 5.1 2.9-3.1"/></svg>'},
 wa:{n:'WhatsApp',k:'chat',ic:'<svg viewBox="0 0 24 24"><path d="M9.5 15.5c-3.3 0-6-2.2-6-5s2.7-5 6-5 6 2.2 6 5"/><path d="M20.5 18.5l-1.3-2.2c.8-.8 1.3-1.8 1.3-2.8 0-2.5-2.5-4.5-5.5-4.5s-5.5 2-5.5 4.5S12 18 15 18c.9 0 1.7-.2 2.5-.5z"/></svg>'},
 x:{n:'X',k:'post',ic:'<b>X</b>'},rd:{n:'Reddit',k:'post',ic:'<b>r/</b>'}};
const PPL=[{n:'Mina',a:'tg'},{n:'Jae',a:'msg'},{n:'Family',a:'wa',g:1},{n:'Sam',a:'tg'}];
const OPEN={UA:'Are you seeing the news from Kyiv?',SA:'Anything new on Riyadh?',IR:'What is going on with the oil tankers?',RU:'Did the EU agree anything today?',JP:'Saw something about Japan\'s budget',MV:'Is the cyclone bad?',CO:'Heard anything about Colombia?',BF:'What happened in Burkina Faso?'};
const SH={i:0,kind:'story',app:'tg',to:'Mina',stage:'sheet',text:'',ed:0,busy:0,tm:[]};
const slug=s=>s.cc.toLowerCase()+'-'+s.h.toLowerCase().replace(/[^a-z0-9 ]/g,'').split(' ').filter(w=>w.length>2&&!/^(the|and|for|with|from)$/.test(w)).slice(0,3).join('-');
const shUrl=()=>SH.kind==='invite'?'https://wewantpeace.live/i/k7q2':'https://wewantpeace.live/s/'+slug(S[SH.i]);
const defTxt=()=>{if(SH.kind==='invite')return SH.app==='rd'?'A news globe that only shows changes three outlets agree on':'I follow the world\'s conflicts on WeWantPeace: only changes three outlets agree on, each with its sources, and no ads. Join with my link.';const s=S[SH.i];if(SH.app==='rd')return`${s.place}: ${s.h}`;return s.ver?`${s.place}: ${s.h}. Verified by ${s.n} independent outlets.`:`${s.place}: ${s.h}. Unconfirmed so far, ${s.n} outlet${s.n>1?'s':''}.`};
const lpv=big=>{if(SH.kind==='invite')return`<div class="lpv inv${big?' big':''}"><div class="ipv">${MARK}<b>WeWantPeace</b><span>Verified by three outlets or more. Free.</span></div><div class="lt"><b>Join me on WeWantPeace</b><span>Today's verified changes, each with its sources.</span><small>wewantpeace.live</small></div></div>`;
 const s=S[SH.i];return`<div class="lpv${big?' big':''}"><img src="${WWPH.og(S[SH.i])}" alt="Link preview: ${esc(s.h)}, ${s.n} ${s.n===1?'source':'sources'}"><div class="lt"><b>${esc(s.h)}</b><span>${s.ver?`Verified by ${s.n} independent outlets`:`Unconfirmed, ${s.n} outlet${s.n>1?'s':''} so far`}. ${esc(s.place)}.</span><small>wewantpeace.live</small></div></div>`};
const sbar=`<div class="p-sb"><span class="num">21:20</span><span class="p-di"></span><span class="p-si" aria-hidden="true"><i></i><i></i><i></i><i></i><b></b></span></div>`;
const scrSheet=()=>{const inv=SH.kind==='invite',s=inv?null:S[SH.i];return sbar+`<div class="p-app p-wwp"><div class="p-wh">${MARK}<b>WeWantPeace</b></div>${inv?`<div class="p-wc"><small>Shelf</small><b>Invite 3 friends, get a month of Pro</b><span>1 of 3 joined</span></div>`:`<div class="p-wc"><img src="${WWPH.og(S[SH.i])}" alt=""><small>${esc(s.place)}, ${esc(s.region)}</small><b>${esc(s.h)}</b><span>${s.n} ${s.ver?'outlets, verified':'outlet'+(s.n>1?'s':'')+', unconfirmed'}</span></div>`}</div>
<div class="p-dim"></div><div class="p-sheet"><i class="p-grab"></i><div class="p-sh1">${inv?`<span class="p-th ipvs">${MARK}</span>`:`<img class="p-th" src="${WWPH.og(S[SH.i])}" alt="">`}<span><b>${inv?'Join me on WeWantPeace':esc(s.h)}</b><small>wewantpeace.live</small></span><button class="p-x" data-x aria-label="Close"></button></div>
<div class="p-ppl">${PPL.map(p=>`<button data-app="${p.a}" data-to="${p.n}"><span class="p-av${p.g?' g':''}">${p.g?'<i></i><i></i>':p.n[0]}</span><span>${p.n}</span><i class="p-ab">${APPS[p.a].ic}</i></button>`).join('')}</div>
<div class="p-apps">${Object.entries(APPS).map(([k,a])=>`<button data-app="${k}"><span class="p-ic">${a.ic}</span><span>${a.n}</span></button>`).join('')}</div>
<div class="p-acts"><button data-p="copy"><span>Copy link</span>${TI.copy}</button></div></div>`};
const scrChat=()=>{const a=APPS[SH.app],to=SH.to,s=SH.kind==='invite'?null:S[SH.i],g=to==='Family';return sbar+`<div class="p-app p-chat"><div class="p-top"><button class="p-bk" data-p="back" aria-label="Back to the share sheet"></button><span class="p-av${g?' g':''}">${g?'<i></i><i></i>':to[0]}</span><span class="p-who"><b>${to}</b><small>${a.n}${g?', 4 people':''}</small></span></div>
<div class="p-body" id="pBody"><div class="p-day">Today</div><div class="bub">${g?'<em>Dad</em>':''}<p>${esc(s?OPEN[s.cc]||'Anything new today?':'What is that globe app you use?')}</p><time class="num">21:02</time></div></div>
<div class="p-comp" id="pComp">${lpv()}<div class="p-in"><textarea id="pTxt" rows="3" aria-label="Message">${esc(SH.text)}</textarea><button class="send" data-p="send" aria-label="Send">${TI.send}</button></div></div></div>`};
const scrPost=()=>{const x=SH.app==='x';return sbar+`<div class="p-app p-post"><div class="p-top2"><button data-p="back">Cancel</button><span>${x?'New post':'Create post'}<small>${x?'X':'Reddit'}</small></span><button class="p-pb" data-p="send">Post</button></div>${x?'':`<div class="p-com"><span class="p-av g">r/</span><span><b>r/worldnews</b><small>Link posts from original reporting</small></span></div>`}
<div class="p-pc"><span class="p-av">Y</span><div class="p-pw">${x?'':'<label class="p-lb" for="pTxt">Title</label>'}<textarea id="pTxt" rows="${x?4:3}" aria-label="${x?'Post text':'Title'}">${esc(SH.text)}</textarea>${x?`<span class="p-url">${esc(shUrl().replace('https://',''))}</span>`:''}${lpv(1)}</div></div>${x?`<div class="p-cnt"><span class="num" id="pCnt"></span></div>`:''}</div>`};
const scrFeed=()=>{const x=SH.app==='x';return sbar+`<div class="p-app p-post"><div class="p-top2"><span class="p-bk0"></span><span>${x?'Home':'r/worldnews'}<small>${x?'X':'Reddit'}</small></span><span class="p-bk0"></span></div><div class="p-live">${TI.ok}<span>Your post is live</span></div>
<div class="p-fd"><div class="p-pc sendup"><span class="p-av">Y</span><div class="p-pw"><div class="p-by"><b>You</b><span>now</span></div><p>${esc(SH.text)}</p>${lpv(1)}<div class="p-rx"><span>0 ${x?'replies':'comments'}</span><span id="pLk">0 ${x?'likes':'upvotes'}</span></div></div></div></div></div>`};
const cnt=()=>{const c=$('#pCnt');if(c){const n=280-SH.text.length-24;c.textContent=n;c.classList.toggle('worse',n<0)}const pb=$('.p-pb');if(pb)pb.disabled=!SH.text.trim()||(c&&280-SH.text.length-24<0)};
const shStop=()=>{SH.tm.forEach(clearTimeout);SH.tm=[];SH.busy=0};
const later=(f,ms)=>SH.tm.push(setTimeout(f,RM?Math.min(ms,60):ms));
const shDraw=()=>{shStop();const p=$('#sps'),a=APPS[SH.app];p.classList.remove('posting');
 p.innerHTML=SH.stage==='sheet'?scrSheet():a.k==='chat'?scrChat():SH.stage==='sent'?scrFeed():scrPost();$('#share').dataset.st=SH.stage;
 const t=$('#pTxt');if(t)t.addEventListener('input',()=>{SH.text=t.value;SH.ed=1;const st=$('#shT');if(st)st.value=SH.text;cnt()});cnt();shSide()};
const dest=()=>{const a=APPS[SH.app];return a.k==='chat'?`${SH.to} on ${a.n}`:a.n};
const shSide=()=>{const a=APPS[SH.app],inv=SH.kind==='invite',s=inv?null:S[SH.i],c=$('#shc');
 const note=`<p class="shn"><b>In the real service</b> a phone opens its own share sheet, so any app you have works. On a computer, X, Reddit, Telegram and WhatsApp open their own posting page with this text and link filled in. Nothing to connect: the picture comes from the link itself, the same card you see on the phone.</p>`;
 if(SH.stage==='sent'){c.innerHTML=`<div class="shd"><span class="gk" aria-hidden="true"></span><h2 id="shH">${a.k==='chat'?(inv?'Invite sent to ':'Sent to ')+esc(dest()):'Posted on '+a.n}</h2><p class="shs">${inv?'When 2 more friends join, you get a month of Pro. Paid in Pro time and a badge, never cash.':`The card shows ${s.n} ${s.n===1?'outlet':'outlets'} and the time wherever it lands. Opening it shows the story on the globe, with every source.`}</p><div class="sha"><button class="tbtn" data-p="again">Share again</button><button class="tbtn solid" data-x>Done</button></div>${note}</div>`;return}
 c.innerHTML=`<h2 id="shH">${inv?'Invite friends':'Share this story'}</h2><p class="shs">${inv?'Each friend who joins counts toward a free month of Pro.':esc(s.place)+': '+esc(s.h)}</p><div class="shl">Send with</div><div class="apps" role="group" aria-label="App">${Object.entries(APPS).map(([k,x])=>`<button data-app="${k}" aria-pressed="${SH.stage!=='sheet'&&k===SH.app}"><span class="p-ic">${x.ic}</span>${x.n}</button>`).join('')}</div><label class="shl" for="shT">${SH.app==='rd'?'Title':'Message'}</label><textarea id="shT" rows="3">${esc(SH.text)}</textarea><div class="shu"><input id="shUrl" readonly value="${shUrl()}" aria-label="Link"><button class="btn sm" data-p="copy">Copy link</button></div><div class="sha"><button class="tbtn solid" data-p="send">${TI.send}${a.k==='chat'?'Send to '+esc(dest()):'Post on '+a.n}</button></div>${note}`;
 const st=$('#shT');st.addEventListener('input',()=>{SH.text=st.value;SH.ed=1;const t=$('#pTxt');if(t)t.value=SH.text;cnt()})};
const pick=(k,to)=>{SH.app=k;SH.to=to||(PPL.find(p=>p.a===k)||{n:'Mina'}).n;if(!SH.ed)SH.text=defTxt();SH.stage='compose';shDraw()};
const shSend=()=>{if(SH.busy)return;const a=APPS[SH.app];
 if(SH.stage==='sheet'){SH.stage='compose';shDraw();later(shSend,520);return}
 if(SH.stage==='sent')return;
 if(!SH.text.trim()&&a.k==='post'){shake($('#pTxt'));return}
 SH.busy=1;const inv=SH.kind==='invite',s=inv?null:S[SH.i];
 if(a.k==='chat'){const b=$('#pBody'),c=$('#pComp'),m=document.createElement('div');m.className='bub me sendup';m.innerHTML=`${lpv()}${SH.text.trim()?`<p>${esc(SH.text.trim())}</p>`:''}<time class="num">${D_HM} <span class="dl">Sending</span></time>`;b.append(m);c.classList.add('sent');c.querySelector('textarea').value='';b.scrollTop=b.scrollHeight;
  const dl=m.querySelector('.dl');later(()=>dl.textContent='Delivered',500);later(()=>{dl.textContent='Read';dl.classList.add('rd')},1700);
  later(()=>{const t=document.createElement('div');t.className='bub typ';t.innerHTML='<i></i><i></i><i></i>';b.append(t);b.scrollTop=b.scrollHeight},2200);
  later(()=>{const t=b.querySelector('.typ');if(t)t.remove();const r=document.createElement('div');r.className='bub sendup';r.innerHTML=`${SH.to==='Family'?'<em>Dad</em>':''}<p>${inv?'Joined. Which countries should I follow first?':s.ver?`Thanks. ${s.n} outlets, so it's real. Opening it now.`:'Thanks. I will wait for a third outlet.'}</p><time class="num">21:21</time>`;b.append(r);b.scrollTop=b.scrollHeight;if(inv)joined()},3500);
  SH.stage='sent';$('#share').dataset.st='sent';shSide();SH.busy=0;
  toast(inv?`Invite sent to ${dest()}.`:`Sent to ${dest()}. The card carries its ${s.n}-outlet count.`,{ic:'ok'});return}
 const pb=$('.p-pb');if(pb)pb.innerHTML='<span class="spin" aria-hidden="true"></span>';$('#sps').classList.add('posting');
 later(()=>{SH.stage='sent';shDraw();toast(`Posted on ${a.n}. The link preview shows ${inv?'the invite card':`${s.n} ${s.n===1?'outlet':'outlets'}`}.`,{ic:'ok'});later(()=>{const l=$('#pLk');if(l){l.textContent=SH.app==='x'?'1 like':'1 upvote';l.classList.add('tick')}},1600)},800)};
let invJ=1;const joined=()=>{if(invJ>=3)return;invJ++;const n=$('#invN');if(n)n.innerHTML=`<span class="num">${invJ} of 3</span> joined`;$$('#invP i').forEach((x,k)=>x.classList.toggle('f',k<invJ));pulse($('#invP'));toast(`${SH.to} joined. ${invJ} of 3: ${3-invJ} more for a free month of Pro.`,{ic:'ok'})};
const copyLink=async()=>{const u=shUrl();let ok=false;try{await navigator.clipboard.writeText(u);ok=true}catch(e){}
 const sp=$('#sps');if(sp){const h=document.createElement('div');h.className='p-hud';h.textContent=ok?'Link copied':'Select the link to copy';sp.append(h);setTimeout(()=>h.remove(),1500)}
 if(ok)toast('Link copied. Paste it anywhere; the preview card comes with it.',{ic:'ok'});else{const f=$('#shUrl');if(f&&vis(f)){f.focus();f.select()}toast('Copying is blocked here. The link is selected: press Ctrl+C, or Cmd+C on a Mac.',{ic:'info',ms:6500})}};
const shFit=()=>{const o=$('#share');if(!o.classList.contains('on'))return;const nar=innerWidth<900,c=$('#shc'),aw=nar?innerWidth-56:440,ah=nar?innerHeight-c.offsetHeight-92:Math.min(innerHeight-90,740),k=Math.max(.5,Math.min(1.08,aw/312,ah/660));const w=$('.shp');w.style.width=(312*k).toFixed(1)+'px';w.style.height=(660*k).toFixed(1)+'px';$('#sph').style.transform=`scale(${k.toFixed(4)})`};
addEventListener('resize',shFit);
const shareOpen=(i,app,kind)=>{SH.kind=kind||'story';SH.i=i==null||i<0?shI:i;SH.ed=0;SH.app=app&&APPS[app]?app:'tg';SH.to=(PPL.find(p=>p.a===SH.app)||{n:'Mina'}).n;SH.stage=app?'compose':'sheet';SH.text=defTxt();sheetOpen('#share');shDraw();shFit();requestAnimationFrame(shFit);const w=$('.shp');if(!RM){w.classList.remove('lift');void w.offsetWidth;w.classList.add('lift')}};
$('#share').addEventListener('click',e=>{const ap=e.target.closest('[data-app]');if(ap){pick(ap.dataset.app,ap.dataset.to);requestAnimationFrame(shFit);return}
 const p=e.target.closest('[data-p]');if(!p)return;const k=p.dataset.p;
 if(k==='send')shSend();else if(k==='copy')copyLink();else if(k==='back'){SH.stage='sheet';shDraw()}else if(k==='again'){SH.stage='sheet';SH.ed=0;SH.text=defTxt();shDraw();requestAnimationFrame(shFit)}});
$('#share').addEventListener('keydown',e=>{if(e.key==='Enter'&&(e.metaKey||e.ctrlKey)&&e.target.matches('#pTxt,#shT')){e.preventDefault();shSend()}});
$('#wShelf').addEventListener('click',e=>{const a=e.target.closest('[data-share-app]');if(a){shareOpen(shI,a.dataset.shareApp==='sheet'?null:a.dataset.shareApp);return}
 if(e.target.closest('[data-invite]')){shareOpen(null,null,'invite');return}
 if(e.target.closest('#scard')){shareOpen(shI);return}
 const f=e.target.closest('[data-fb]');if(f)fbOpen(f.dataset.fb,shI)});

/* add a source, report a mistake, talk to us: a short form, then a clear receipt */
const FBK={src:{h:'Add a source',p:'Paste a link to another outlet\'s report of this event. We check that it reports the same event; if it holds up, it counts toward verification and toward your contributor badge.',b:'Send for checking'},
 bad:{h:'Report a mistake',p:'Tell us what looks wrong. A person reviews every report, and each fix is listed in Corrections with its time.',b:'Send report'}};
const BADS=['Wrong country','Wrong place','Wrong topic','Facts are wrong','Same story twice','Something else'],BADK=['wrong_country','wrong_place','wrong_topic','wrong_facts','duplicate','other'];
let fbK='src';
const fbOpen=(k,i)=>{fbK=k;const K=FBK[k],ids=[...BRIEF,...EXTRA,...WAIT].map(s=>S.indexOf(s)),cur=i>=0?i:shI;if(!ids.includes(cur))ids.unshift(cur);
 const story=`<div class="fg"><label for="fbS">Story</label><select id="fbS">${ids.map(j=>`<option value="${j}"${j===cur?' selected':''}>${esc(S[j].place)}: ${esc(S[j].h)}</option>`).join('')}</select></div>`;
 $('#fbC').innerHTML=`<h2 id="fbH">${K.h}</h2><p class="fbp">${K.p}</p><form id="fbF" novalidate>${k==='src'?`${story}<div class="fg"><label for="fbU">Link to the report</label><input id="fbU" type="url" inputmode="url" placeholder="https://" autocomplete="off"></div><div class="fg"><label for="fbM">Anything we should know? <small>Optional</small></label><textarea id="fbM" rows="2"></textarea></div>`
 :`${story}<div class="fg"><span class="fl">What is wrong</span><div class="chips" id="fbR" role="group" aria-label="What is wrong">${BADS.map(b=>`<button type="button" class="chip" aria-pressed="false">${b}</button>`).join('')}</div></div><div class="fg"><label for="fbM">What should it say? <small>Optional</small></label><textarea id="fbM" rows="3"></textarea></div>`}<div class="err" id="fbErr" role="alert"></div><div class="fba"><button type="button" class="tlink" data-x>Cancel</button><button class="tbtn solid" type="submit">${K.b}</button></div></form>`;sheetOpen('#fbOv')};
$('#fbOv').addEventListener('click',e=>{const c=e.target.closest('#fbR .chip');if(c){$$('#fbR .chip').forEach(x=>x.setAttribute('aria-pressed',x===c));$('#fbErr').textContent=''}});
$('#fbOv').addEventListener('input',()=>{const er=$('#fbErr');if(er)er.textContent=''});
$('#fbOv').addEventListener('submit',e=>{e.preventDefault();const er=$('#fbErr');let msg='',f=null;
 if(fbK==='src'){const u=$('#fbU').value.trim();f=$('#fbU');if(!/^https?:\/\/[^\s/]+\.[^\s]{2,}/i.test(u))msg='Paste a full link that starts with https://';else if(/wewantpeace\.live/i.test(u))msg='That is our own page. Paste the outlet\'s report instead.'}
 else if(fbK==='bad'){if(!$('#fbR [aria-pressed=true]')){msg='Pick what is wrong.';f=$('#fbR .chip')}}
 if(msg){er.textContent=msg;if(f){f.focus();shake(f)}return}
 const sel=$('#fbS'),s=sel?S[+sel.value]:null;let host='that outlet';if(fbK==='src')try{host=new URL($('#fbU').value.trim()).hostname.replace(/^www\./,'')}catch(x){}
 const sb=e.target.querySelector('[type=submit]'),t0=sb.textContent,undo=()=>{sb.disabled=false;sb.textContent=t0};busy(sb,'Sending');
 const fin=()=>{$('#fbC').innerHTML=`<div class="grant"><span class="gk" aria-hidden="true"></span><h2 id="fbH">${fbK==='src'?'Link sent for checking':'Report sent'}</h2><p class="fbp">${fbK==='src'?`We check whether ${esc(host)} reports the same event in ${esc(s.place)}. If it does, it joins the ${s.n} outlets already counted and counts toward your contributor badge.`:`A person checks ${esc(s.place)}: ${esc(s.h)}. If we change it, the fix goes into Corrections with its time.`}</p><div class="fba"><button class="tbtn solid" data-x>Done</button></div></div>`;
  toast(fbK==='src'?'Link sent for checking.':'Report sent. A person reviews it.',{ic:'ok'})};
 const a=API();if(!a){setTimeout(fin,800);return}
 if(!AU.user){undo();er.innerHTML='Log in to send this; it keeps spam out. <a href="#login">Log in</a>';return}
 const note=$('#fbM').value.trim(),ki=[...document.querySelectorAll('#fbR .chip')].findIndex(x=>x.getAttribute('aria-pressed')==='true');
 (fbK==='src'?a.addSource(s.id,$('#fbU').value.trim(),note):a.report(s.id,BADK[ki]||'other',note)).then(r=>{if(r.ok){fin();return}undo();er.textContent=aErr(r)})});

/* checkout and plan management; no card is ever asked for in the prototype */
const PRC={pro:{m:'6.99',y:'62.99',l:'149.99'},plus:{m:'9.99',y:'89.99',l:'199.99'}};
const GETS={pro:['Follow 5 countries','20 alerts a day, your own rules and quiet hours','30 days in the time machine','Daily email edition and small CSV exports'],plus:['Follow as many countries as you like','100 alerts a day, rules and quiet hours','90 days in the time machine','Industry risk per issue and a weekly report']};
let byK='pro',byC='m';
const trial=()=>byK==='pro'&&byC!=='l'&&!AU.trialUsed;
const byKnob=()=>{const k=$('#byC .bill'),b=k&&k.querySelector('[aria-pressed=true]');if(!b||!b.offsetWidth)return;k.style.setProperty('--kx',b.offsetLeft+'px');k.style.setProperty('--kw',b.offsetWidth+'px')};
const drawBuy=()=>{const nm=byK==='pro'?'Pro':'Pro+',p=PRC[byK][byC],per=byC==='m'?'a month':byC==='y'?'a year':'once';
 $('#byC').innerHTML=`<h2 id="byH">${trial()?'Try Pro free for 7 days':'Choose '+nm}</h2><div class="bill" role="group" aria-label="Billing period"><span class="kn" aria-hidden="true"></span>${[['m','Monthly'],['y','Yearly'],['l','Lifetime']].map(([c,n])=>`<button data-c="${c}" aria-pressed="${c===byC}">${n}</button>`).join('')}</div>
<div class="byr"><div class="byp"><b class="num roll"><span>$${p}</span></b><span>${per}</span></div><div class="byt">${trial()?`<b>Today: $0.00</b><span>Then $${p} ${per} from ${D_T7}. Cancel before then and you pay nothing; we remind you on 16 December.</span>`:byC==='l'?`<b>Today: $${p}</b><span>One payment, no renewals.</span>`:`<b>Today: $${p}</b><span>Renews on ${byC==='m'?D_M1:D_Y1}. Cancel any time.</span>`}</div></div>
<ul class="byg">${GETS[byK].map(g=>`<li>${g}</li>`).join('')}</ul><div class="fba col"><button class="tbtn solid" data-pay="web">Continue to payment</button><button class="tbtn" data-pay="play">Pay with Google Play, in the app</button></div><p class="fbp sm">Prototype: no payment is taken and no card is asked for. In the real service the web opens the payment page and the app opens Google Play.</p>`;requestAnimationFrame(byKnob)};
const buy=k=>{if(!AU.user){location.hash='signup';toast('Create a free account first. Your plan attaches to it, on the web and in the app.',{ic:'info'});return}if(AU.plan===k){manage();return}
 const a=API();if(a){a.checkout(k,bill).then(r=>{if(r.ok)return;if(r.code==='profile'){AU.mode='signup';AU.step=1;location.hash='signup';drawAuth()}else if(r.code==='auth')location.hash='login';else toast(aErr(r),{ic:'info'})});return}
 byK=k;byC=bill;drawBuy();sheetOpen('#buyOv')};
const manage=()=>{if(!AU.user){toast('Log in to manage your plan.',{ic:'info',link:['Log in','#login']});return}if(!AU.plan){toast('You are on Free. There is nothing to cancel, and Free never runs out.',{ic:'info'});return}const a=API();if(a){a.manage();return}drawManage();sheetOpen('#buyOv')};
const drawManage=conf=>{const nm=PLN(),p=PRC[AU.plan][AU.cycle],per=AU.cycle==='m'?'a month':'a year';
 $('#byC').innerHTML=conf?`<h2 id="byH">Cancel ${nm}?</h2><p class="fbp">You keep ${nm} until ${D_T7}. Then you are back on Free: 2 countries, 5 alerts a day and 7 days of history. Your list stays; countries past the first 2 pause, and come back if you return.</p><div class="fba"><button class="tbtn" data-m="keep">Keep ${nm}</button><button class="tbtn danger" data-m="cancel">Cancel ${nm}</button></div>`
 :`<h2 id="byH">Your plan</h2><div class="byr"><div class="byp"><b>${nm}</b><span>${AU.cycle==='l'?'for life':AU.cycle==='y'?'yearly':'monthly'}</span></div><div class="byt">${AU.cycle==='l'?'<b>Paid once</b><span>No renewals.</span>':AU.cancel?`<b>Ends on ${D_T7}</b><span>Cancelled. You keep ${nm} until then.</span>`:AU.trialUsed&&AU.plan==='pro'?`<b>Free until ${D_T7}</b><span>Then $${p} ${per}.</span>`:`<b>Renews on 11 January</b><span>$${p} ${per}.</span>`}</div></div><div class="fba col">${AU.cycle==='l'?'':AU.cancel?`<button class="tbtn solid" data-m="restart">Keep ${nm} after all</button>`:`<button class="tbtn" data-m="ask">Cancel ${nm}</button>`}<button class="tbtn" data-x>Close</button></div><p class="fbp sm">On Android you can also cancel in Google Play subscriptions. Restore and cancel work the same on the web and in the app.</p>`};
$('#buyOv').addEventListener('click',e=>{const c=e.target.closest('[data-c]');if(c){byC=c.dataset.c;const old=$('#byC .roll span').textContent;drawBuy();const r=$('#byC .roll');r.innerHTML=`<span>${old}</span>`;rollTo(r,'$'+PRC[byK][byC]);return}
 const p=e.target.closest('[data-pay]');if(p){const play=p.dataset.pay==='play',nm=byK==='pro'?'Pro':'Pro+';
  $('#byC').innerHTML=`<div class="paying"><span class="spin" aria-hidden="true"></span><h2 id="byH">${play?'Opening Google Play':'Opening the payment page'}</h2><p class="fbp" id="byS">${play?'In the app, Google Play shows its own sheet here.':'A secure page from our payment provider opens here.'}</p><div class="gbar"><i></i></div></div>`;
  requestAnimationFrame(()=>requestAnimationFrame(()=>{const g=$('#byC .gbar');if(g)g.classList.add('go')}));setTimeout(()=>{const s=$('#byS');if(s)s.textContent='Confirming with your account'},750);
  setTimeout(()=>{const tr=trial();AU.plan=byK;AU.cycle=byC;if(tr)AU.trialUsed=1;AU.cancel=0;planUI();
   $('#byC').innerHTML=`<div class="grant"><span class="gk" aria-hidden="true"></span><h2 id="byH">You're on ${nm}</h2><p class="fbp">${tr?'Your 7 free days start today. ':''}Unlocked just now:</p><ul class="byg on">${GETS[byK].map(g=>`<li>${g}</li>`).join('')}</ul><div class="fba"><button class="tbtn" data-x>Done</button><a class="tbtn solid" href="${HK.cabin?'#console':'#list'}" data-x>Open the console</a></div></div>`;
   toast(`Welcome to ${nm}. ${byK==='pro'?'You can follow 5 countries now.':'Follow as many countries as you like.'}`,{ic:'ok'})},1600);return}
 const m=e.target.closest('[data-m]');if(!m)return;const k=m.dataset.m,nm=PLN();
 if(k==='ask')drawManage(1);else if(k==='keep')drawManage();else if(k==='cancel'){AU.cancel=1;drawManage();toast(`${nm} cancelled. It stays on until ${D_T7}, and nothing more is charged.`,{ic:'info'})}else if(k==='restart'){AU.cancel=0;drawManage();toast(`${nm} continues. Nothing changes.`,{ic:'ok'})}});
const restore=b=>{if(b.disabled)return;const t=b.textContent,a=API();busy(b,'Checking');
 if(a&&AU.user){a.restore().then(r=>{if(!r.ok){b.disabled=false;b.textContent=t;toast(aErr(r),{ic:'info'});return}applySess(r.data);restoreSay(b,t)});return}
 setTimeout(()=>restoreSay(b,t),900)};
const restoreSay=(b,t)=>{{b.disabled=false;b.textContent=t;
 if(!AU.user)toast('Log in first, then restore. Purchases belong to your account.',{ic:'info',link:['Log in','#login']});
 else if(AU.plan)toast(`${PLN()} is active on ${AU.user.email}. Nothing to restore.`,{ic:'ok'});
 else toast(`No purchases found for ${AU.user.email}. Bought in the app? Open the app on that phone and log in to this same account.`,{ic:'info',ms:7500})}};
/* what a plan unlocks shows up everywhere at once */
const planUI=()=>{const p=AU.plan,lim=p==='plus'?100:p?20:5;drawFollow();HK.refreshCard&&HK.refreshCard();
 const set=(q,v)=>{const e=$(q);if(e)e.textContent=v};
 set('#plnA',PLN()+' plan');set('#aLim',lim);set('.kscale b',lim);set('#sentN',`1 of ${lim}`);
 const kn=$('.knob');if(kn){kn.style.setProperty('--kr',p==='plus'?'120deg':p?'-78deg':'-120deg');kn.setAttribute('aria-label',p?`Daily limit ${lim}`:'Daily limit 5, raise it with Pro')}
 $$('#tm button').forEach(b=>{const l=b.querySelector('.lockic');if(l)l.hidden=+b.dataset.r<=maxDays()});
 $$('[data-pro]').forEach(e=>e.classList.toggle('unl',!!p));
 set('#fNote',p?'Lines show the last 7 days.':'Lines show 7 days; 30-day lines come with Pro.');
 set('#wNote',p?`${PLN()} adds more widgets and lets you pick their countries.`:'Free includes one widget; more come with Pro.');
 const bu=$('#backUp');if(bu)bu.hidden=!!p;
 const ap=$('#accP');if(ap){ap.textContent=p?PLN():'';ap.hidden=!p}
 if(AU.user){const fc=$('#freeCta');if(fc)fc.textContent=p?'Included':'Your plan'}
 drawPrice();[['#proCta','pro'],['#plusCta','plus']].forEach(([q,k])=>{const el=$(q);if(!el)return;if(p===k){el.setAttribute('aria-disabled','true');el.textContent='Your plan'}else el.removeAttribute('aria-disabled')})};
HK.planUI=planUI;planUI();
addEventListener('hashchange',()=>{if(/^#(signup|login)$/.test(location.hash))[...TS.children].forEach(x=>x._kill&&x._kill())});
/* clocks and the live tick */
const cdSec=()=>{const n=new Date();let t=Date.UTC(n.getUTCFullYear(),n.getUTCMonth(),n.getUTCDate(),7);if(t<=n)t+=864e5;return Math.floor((t-n)/1000)};
const cdTxt=()=>{const s=cdSec();return`${Math.floor(s/3600)} h ${String(Math.floor(s/60)%60).padStart(2,'0')} min`};
const tickAll=()=>{$$('.ago').forEach(e=>{const k=e.dataset.t,v=k==='cap'?agoTxt(new Date(CAP-3*6e4)):agoTxt(S[+k.slice(1)].t);if(e.textContent.replace(/\u00a0/g,' ')!==v){if(e.textContent&&e.textContent!=='--')e.classList.remove('tick'),void e.offsetWidth,e.classList.add('tick');e.textContent=v}e.title=k==='cap'?'21:17 UTC':utc(S[+k.slice(1)].t)});$$('.cdn,#cdH').forEach(e=>e.textContent=cdTxt())};
tickAll();setInterval(tickAll,30000);
const clk=()=>{const t=new Date().toISOString().slice(11,19)+' UTC',s=cdSec();$('#utc').textContent=t;$('#tClk').textContent=t;$('#cdS').textContent=[Math.floor(s/3600),Math.floor(s/60)%60,s%60].map(v=>String(v).padStart(2,'0')).join(':');devTick()};clk();setInterval(clk,1000);

/* ---------- 3D ---------- */
const cv=$('#gl');let gl3=false;
try{gl3=!!window.THREE&&!!(cv.getContext('webgl2')||cv.getContext('webgl'))}catch(e){}
const forced=location.hash==='#globe',manual=location.hash==='#list';
if(!gl3||(RM&&!forced)||manual){document.body.className='list';$('#skel').hidden=true;
 $('#listWhy').textContent=!gl3?'Your browser can\'t draw the 3D globe, so here is the same brief as a paper.':manual?'You chose the list view: the same brief and the same sources, without the globe.':'Your device asks for reduced motion, so the globe is off and the brief is shown as a paper.';
 if(gl3){const a=document.createElement('a');a.href=manual?'#home':'#globe';a.textContent=manual?'Back to the globe':'Show the globe anyway';a.className='btn sm';a.onclick=()=>setTimeout(()=>location.reload(),0);$('#listWhy').append(' ',a)}
 const P=$('#listP');P.innerHTML=paperHTML();paperEv(P,true);HK.refreshList=()=>{const q=P.querySelector('.pq'),v=q?q.value:'';P.innerHTML=paperHTML();if(v){const n=P.querySelector('.pq');n.value=v;n.dispatchEvent(new Event('input',{bubbles:true}))}};
 $('#listB').append($('#wCons'));
 const authList=()=>{const h=location.hash.slice(1),on=h==='signup'||h==='login';if(on)authStart(h);tabShow(on);if(on)setTimeout(focusAuth,60)};
 addEventListener('hashchange',authList);authList();
 tickAll();ovRoute();$$('[data-close]').forEach(b=>b.onclick=()=>{location.hash='list'});
 addEventListener('keydown',e=>{if(e.key==='Escape'&&$('.ov.on,#tab.on'))location.hash='list'});
 if(!RM){const lp=t=>{amb(t/1000);requestAnimationFrame(lp)};requestAnimationFrame(lp)}}
else{
const T=THREE,small=Math.min(screen.width,screen.height)<700||devicePixelRatio>2.5&&innerWidth<900;
const rd=new T.WebGLRenderer({canvas:cv,antialias:true});rd.setPixelRatio(Math.min(devicePixelRatio,small?1.6:2));rd.setClearColor(0x04070c);
if(T.sRGBEncoding)rd.outputEncoding=T.sRGBEncoding;
const sc=new T.Scene(),cam=new T.PerspectiveCamera(40,1,.05,200);
const Y=new T.Vector3(0,1,0),IDQ=new T.Quaternion();
const lin=h=>new T.Color(h).convertSRGBToLinear();
const clamp=(v,a=0,b=1)=>Math.max(a,Math.min(b,v)),lerp=(a,b,f)=>a+(b-a)*f,smooth=f=>f*f*(3-2*f);
/* cabin size: CW half width, CY0..CY1 floor to ceiling, CZ0 front wall, CZ1 back wall, RW window radius */
const CW=2.6,CY0=-1.65,CY1=1.85,CZ0=-2.1,CZ1=2.4,RW=1.45,WY=.15;

/* earth */
const ER=2.9;
const earthG=new T.Group();earthG.position.set(0,WY,CZ0-5.5);earthG.rotation.x=.38;sc.add(earthG);
const spin=new T.Group();earthG.add(spin);
const v3=(lat,lon,r)=>{const la=lat*Math.PI/180,ph=(lon+180)*Math.PI/180;return new T.Vector3(-Math.cos(ph)*Math.cos(la)*r,Math.sin(la)*r,Math.sin(ph)*Math.cos(la)*r)};
/* key light from the viewer's upper left: the face you look at is in daylight and the night edge, with its city lights, runs down the right side */
const SUNW=new T.Vector3(-.62,.36,.7).normalize();
const L=new T.TextureLoader();let loaded=0,failed=0;const need=5;const done=()=>{if(++loaded>=need&&!failed)$('#skel').hidden=true};
const skelList=t=>{$('#skel').classList.add('fail');$('#skelT').innerHTML=`${t} <a class="btn sm solid" href="#list">Open the list view</a>`};
const fail=()=>{failed++;skelList('The satellite imagery did not load.')};
setTimeout(()=>{if(!$('#skel').hidden&&!failed)skelList('The globe is taking a while.')},12000);
const tex=f=>{const t=L.load('/v2/tex/'+f,done,undefined,fail);t.anisotropy=Math.min(8,rd.capabilities.getMaxAnisotropy());return t};
const day=tex(small?'earth_atmos_2048.jpg':'earth-blue-marble.jpg'),night=tex(small?'earth_lights_2048.png':'earth-night.jpg'),bump=tex('earth-topology.png'),water=tex('earth-water.png'),cloud=tex(small?'clouds-2048.jpg':'clouds-4096.jpg');
const U={day:{value:day},night:{value:night},bump:{value:bump},water:{value:water},sun:{value:new T.Vector3()},dim:{value:1}};
/* night side shows city lights (red channel, so the dark blue sea of the night map stays dark) over a faint moonlit surface */
const em=new T.ShaderMaterial({uniforms:U,
 vertexShader:`varying vec2 vUv;varying vec3 vN;varying vec3 vW;void main(){vUv=uv;vN=normalize(mat3(modelMatrix)*normal);vec4 w=modelMatrix*vec4(position,1.);vW=w.xyz;gl_Position=projectionMatrix*viewMatrix*w;}`,
 fragmentShader:`uniform sampler2D day,night,bump,water;uniform vec3 sun;uniform float dim;varying vec2 vUv;varying vec3 vN;varying vec3 vW;
 void main(){vec3 n=normalize(vN);float e=1./2048.;float h=texture2D(bump,vUv).r;float hx=texture2D(bump,vUv+vec2(e,0.)).r-h;float hy=texture2D(bump,vUv+vec2(0.,e)).r-h;
 vec3 t=normalize(cross(vec3(0.,1.,0.),n)+1e-4);vec3 b=cross(n,t);vec3 bn=normalize(n-(t*hx+b*hy)*2.4);
 float ds=dot(n,sun);float d=dot(bn,sun);float k=smoothstep(-.12,.16,ds);
 vec3 dt=texture2D(day,vUv).rgb;vec3 dc=dt*(.08+1.08*max(d,0.));
 float li=smoothstep(.12,.7,texture2D(night,vUv).r);vec3 nc=vec3(1.,.76,.44)*li*1.3+dt*vec3(.07,.085,.12);
 vec3 v=normalize(cameraPosition-vW);float w=texture2D(water,vUv).r;vec3 hv=normalize(sun+v);float nh=max(dot(n,hv),0.);float sp=(pow(nh,70.)*.38+pow(nh,10.)*.05)*w;
 vec3 c=mix(nc,dc,k)+vec3(1.,.94,.86)*sp*k;c+=vec3(1.,.45,.2)*exp(-ds*ds/.006)*.07*(1.-li);
 float fr=pow(1.-max(dot(n,v),0.),2.6);c+=vec3(.3,.55,1.)*fr*(.04+.6*smoothstep(-.25,.6,ds));gl_FragColor=vec4(c*dim,1.);}`});
const seg=small?96:160;
spin.add(new T.Mesh(new T.SphereGeometry(ER,seg,seg*.75|0),em));
const clouds=new T.Mesh(new T.SphereGeometry(ER*1.012,seg,seg*.75|0),new T.ShaderMaterial({transparent:true,depthWrite:false,uniforms:{map:{value:cloud},sun:U.sun,dim:U.dim},
 vertexShader:`varying vec2 vUv;varying vec3 vN;varying vec3 vV;void main(){vUv=uv;vN=normalize(mat3(modelMatrix)*normal);vec4 w=modelMatrix*vec4(position,1.);vV=cameraPosition-w.xyz;gl_Position=projectionMatrix*viewMatrix*w;}`,
 fragmentShader:`uniform sampler2D map;uniform vec3 sun;uniform float dim;varying vec2 vUv;varying vec3 vN;varying vec3 vV;void main(){vec3 n=normalize(vN);float a=smoothstep(.2,.95,texture2D(map,vUv).r);float l=smoothstep(-.18,.32,dot(n,sun));float lf=smoothstep(.02,.32,dot(n,normalize(vV)));gl_FragColor=vec4(vec3(.97)*(.05+.95*l)*dim,a*.92*(.10+.90*l)*lf);}`}));
earthG.add(clouds);
earthG.add(new T.Mesh(new T.SphereGeometry(ER*1.06,96,64),new T.ShaderMaterial({side:T.BackSide,transparent:true,depthWrite:false,blending:T.AdditiveBlending,uniforms:{sun:U.sun,dim:U.dim},
 vertexShader:`varying vec3 vNv;varying vec3 vNw;void main(){vNv=normalize(normalMatrix*normal);vNw=normalize(mat3(modelMatrix)*normal);gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}`,
 fragmentShader:`uniform vec3 sun;uniform float dim;varying vec3 vNv;varying vec3 vNw;void main(){float i=pow(clamp(-vNv.z/.36,0.,1.),2.2);float l=smoothstep(-.4,.55,dot(vNw,sun));gl_FragColor=vec4(vec3(.36,.62,1.)*i*(.08+.85*l)*dim,1.);}`})));
{const g=new T.BufferGeometry(),p=[];let s=7;const r=()=>(s=s*16807%2147483647)/2147483647;for(let i=0;i<3000;i++){const u=r()*2-1,a=r()*6.283,R=60+r()*30;p.push(Math.sqrt(1-u*u)*Math.cos(a)*R,u*R,Math.sqrt(1-u*u)*Math.sin(a)*R-8)}g.setAttribute('position',new T.Float32BufferAttribute(p,3));sc.add(new T.Points(g,new T.PointsMaterial({color:0xd8e2ee,size:.12,transparent:true,opacity:.7})))}

/* drawing helpers */
const cvTex=(s,draw)=>{const c=document.createElement('canvas');c.width=c.height=s;draw(c.getContext('2d'),s);return new T.CanvasTexture(c)};
const radial=(stops)=>cvTex(128,g=>{const r=g.createRadialGradient(64,64,0,64,64,64);stops.forEach(([o,c])=>r.addColorStop(o,c));g.fillStyle=r;g.fillRect(0,0,128,128)});
const ringT=d=>cvTex(128,g=>{g.strokeStyle='#fff';g.lineWidth=7;if(d)g.setLineDash([14,12]);g.beginPath();g.arc(64,64,54,0,7);g.stroke()});
const thinRingT=cvTex(128,g=>{g.strokeStyle='#fff';g.lineWidth=3;g.beginPath();g.arc(64,64,60,0,7);g.stroke()});
const flashT=radial([[0,'rgba(255,255,255,1)'],[.16,'rgba(255,238,220,.95)'],[.42,'rgba(255,107,87,.45)'],[1,'rgba(255,107,87,0)']]);
const glowT=radial([[0,'rgba(233,238,245,0)'],[.6,'rgba(233,238,245,.05)'],[.77,'rgba(233,238,245,.1)'],[.8,'rgba(233,238,245,.8)'],[.83,'rgba(233,238,245,0)'],[1,'rgba(233,238,245,0)']]);
const dotT=radial([[0,'rgba(255,255,255,1)'],[.3,'rgba(255,255,255,.85)'],[1,'rgba(255,255,255,0)']]);
const shipT=cvTex(64,g=>{g.fillStyle='#fff';g.beginPath();g.ellipse(32,32,28,8,0,0,7);g.fill()});
const hatchT=cvTex(256,g=>{g.save();g.beginPath();g.arc(128,128,118,0,7);g.clip();g.strokeStyle='rgba(255,255,255,.75)';g.lineWidth=3;for(let x=-256;x<512;x+=18){g.beginPath();g.moveTo(x,0);g.lineTo(x+256,256);g.stroke()}g.restore();g.strokeStyle='#fff';g.lineWidth=4;g.setLineDash([16,12]);g.beginPath();g.arc(128,128,120,0,7);g.stroke()});
/* a tropical cyclone seen from above: bands trailing clockwise outward, turning counter-clockwise north of the equator, with a clear eye */
const cycT=cvTex(256,g=>{g.translate(128,128);let r=g.createRadialGradient(0,0,0,0,0,124);r.addColorStop(0,'rgba(255,255,255,.95)');r.addColorStop(.25,'rgba(255,255,255,.5)');r.addColorStop(.6,'rgba(255,255,255,.12)');r.addColorStop(1,'rgba(255,255,255,0)');g.fillStyle=r;g.beginPath();g.arc(0,0,124,0,7);g.fill();
 for(let a=0;a<4;a++)for(let k=0;k<150;k++){const s=k/150,th=a*Math.PI/2-s*5.4,rad=8+s*112,x=Math.cos(th)*rad,y=-Math.sin(th)*rad,w=5+s*15,al=.2*(1-s)+.03;const q=g.createRadialGradient(x,y,0,x,y,w);q.addColorStop(0,`rgba(255,255,255,${al})`);q.addColorStop(1,'rgba(255,255,255,0)');g.fillStyle=q;g.beginPath();g.arc(x,y,w,0,7);g.fill()}
 g.globalCompositeOperation='destination-out';const e=g.createRadialGradient(0,0,0,0,0,11);e.addColorStop(0,'rgba(0,0,0,1)');e.addColorStop(.6,'rgba(0,0,0,.8)');e.addColorStop(1,'rgba(0,0,0,0)');g.fillStyle=e;g.beginPath();g.arc(0,0,11,0,7);g.fill()});
const flat=(w,mat,y=.003)=>{const m=new T.Mesh(new T.PlaneGeometry(w,w),mat);m.rotation.x=-Math.PI/2;m.position.y=y;return m};
const onSurf=(lat,lon,r)=>{const g=new T.Group();const p=v3(lat,lon,r);g.position.copy(p);g.quaternion.setFromUnitVectors(Y,p.clone().normalize());return g};
const frameAt=(lat,lon)=>{const o=v3(lat,lon,1);return{n:o.clone().normalize(),N:v3(lat+.01,lon,1).sub(o).normalize(),E:v3(lat,lon+.01,1).sub(o).normalize()}};
const offs=(lat,lon,bDeg,d,alt=0)=>{const f=frameAt(lat,lon),b=bDeg*Math.PI/180;return f.n.clone().multiplyScalar(ER).addScaledVector(f.N,Math.cos(b)*d).addScaledVector(f.E,Math.sin(b)*d).normalize().multiplyScalar(ER*(1+alt))};
const slerpV=(u,w,f)=>{const om=Math.acos(clamp(u.dot(w),-1,1)),so=Math.sin(om)||1;return u.clone().multiplyScalar(Math.sin((1-f)*om)/so).addScaledVector(w,Math.sin(f*om)/so)};
const dashM=(col,op,k,speed)=>new T.ShaderMaterial({transparent:true,depthWrite:false,uniforms:{c:{value:new T.Color(col)},op:{value:op},t:{value:0},k:{value:k},sp:{value:speed}},
 vertexShader:`attribute float d;varying float vd;void main(){vd=d;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}`,
 fragmentShader:`uniform vec3 c;uniform float op,t,k,sp;varying float vd;void main(){if(fract(vd*k-t*sp)>.55)discard;gl_FragColor=vec4(c,op);}`});
const lineD=(pts,mat)=>{const g=new T.BufferGeometry().setFromPoints(pts),d=[0];for(let i=1;i<pts.length;i++)d.push(d[i-1]+pts[i].distanceTo(pts[i-1]));g.setAttribute('d',new T.Float32BufferAttribute(d,1));return new T.Line(g,mat)};
const shipQ=(p,head)=>{const n=p.clone().normalize(),x=head.clone().addScaledVector(n,-head.dot(n)).normalize(),z=new T.Vector3().crossVectors(x,n);return new T.Quaternion().setFromRotationMatrix(new T.Matrix4().makeBasis(x,n,z))};

/* pins: a dashed ring while fewer than three outlets report, then a solid pin whose height follows the outlet count */
const RS=ringT(0),RD=ringT(1),pins=[],hits=[];
S.forEach((s,i)=>{const col=lin(s.ver?COL[s.dir]:COL.flat),p=v3(s.lat,s.lon,ER),nrm=p.clone().normalize();
 const g=new T.Group();g.position.copy(p);g.quaternion.setFromUnitVectors(Y,nrm);
 const mS=new T.MeshBasicMaterial({color:col,transparent:true});const st=new T.Mesh(new T.CylinderGeometry(.007,.007,1,8),mS),hd=new T.Mesh(new T.SphereGeometry(.028,16,12),mS);
 const rs=flat(.2,new T.MeshBasicMaterial({map:RS,color:col,transparent:true,depthWrite:false}),.004),rdm=flat(.2,new T.MeshBasicMaterial({map:RD,color:lin(COL.flat),transparent:true,depthWrite:false}),.004);
 const hb=new T.Mesh(new T.SphereGeometry(.13,8,6),new T.MeshBasicMaterial({visible:false}));hb.userData.i=i;hits.push(hb);
 g.add(st,hd,rs,rdm,hb);spin.add(g);pins.push({i,g,st,hd,rs,rd:rdm,mS,hb,p,nrm,h:0,c:-1,v:null,em:1,ph:i*.37})});
const setPin=(P,c,v)=>{if(P.c===c&&P.v===v)return;P.c=c;P.v=v;P.g.visible=c>0;const h=v?.12+Math.min(c,25)/25*.3:0;P.h=h;
 P.st.visible=P.hd.visible=P.rs.visible=v;P.rd.visible=!v;P.st.scale.y=Math.max(h,.001);P.st.position.y=h/2;P.hd.position.y=h;P.hb.position.y=Math.max(h/2,.03)};
/* report ripples */
const rip=[];for(let k=0;k<28;k++){const m=flat(1,new T.MeshBasicMaterial({map:thinRingT,transparent:true,depthWrite:false,opacity:0}),.002),g=new T.Group();g.add(m);g.visible=false;spin.add(g);rip.push({g,m,t0:-9,dur:1.6,max:.5})}
let ripK=0,tNow=0;
const ripple=(i,col,max=.45,dur=1.6)=>{const R=rip[ripK++%rip.length],s=S[i];R.g.position.copy(v3(s.lat,s.lon,ER*1.002));R.g.quaternion.setFromUnitVectors(Y,R.g.position.clone().normalize());R.m.material.color.copy(lin(col||COL.flat));R.t0=tNow;R.dur=dur;R.max=max;R.g.visible=true};
/* each event drawn the way it looks; FX[i].upd(t,alpha,dt) */
const FX=[];const ix=(cc,re)=>S.findIndex(s=>s.cc===cc&&(!re||re.test(s.h)));
const boom=(i,sz,ph)=>{if(i<0)return;const s=S[i],g=onSurf(s.lat,s.lon,ER*1.004),fm=new T.SpriteMaterial({map:flashT,blending:T.AdditiveBlending,transparent:true,depthWrite:false}),f=new T.Sprite(fm);f.position.y=.012;g.add(f);
 const rings=[0,1].map(()=>{const m=flat(1,new T.MeshBasicMaterial({map:thinRingT,color:lin(COL.worse),transparent:true,depthWrite:false}));g.add(m);return m});spin.add(g);
 FX.push({i,g,upd:(t,a)=>{const q=(t+ph)%3.6,up=clamp(q/.1);f.visible=q<.9;f.scale.setScalar(sz*(.3+.7*up));fm.opacity=a*(q<.1?up:clamp(1-(q-.1)/.8));
  rings.forEach((m,k)=>{const r=(q-.05-k*.24)/1.4;m.visible=r>0&&r<1;if(m.visible){m.scale.setScalar(.03+r*sz*1.7);m.material.opacity=(1-r)*(1-r)*.85*a}})}})};
boom(KY,.34,0);boom(ix('UA',/bridge/i),.24,1.7);
/* Maldives: a turning cyclone, lit by the sun like the clouds */
{const i=ix('MV');if(i>=0){const s=S[i],g=onSurf(s.lat,s.lon,ER*1.016),mat=new T.ShaderMaterial({transparent:true,depthWrite:false,uniforms:{map:{value:cycT},sun:U.sun,op:{value:1},dim:U.dim},
 vertexShader:`varying vec2 vUv;varying vec3 vN;void main(){vUv=uv;vN=normalize(mat3(modelMatrix)*vec3(0.,0.,1.));gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}`,
 fragmentShader:`uniform sampler2D map;uniform vec3 sun;uniform float op,dim;varying vec2 vUv;varying vec3 vN;void main(){vec4 c=texture2D(map,vUv);float l=smoothstep(-.2,.3,dot(normalize(vN),sun));gl_FragColor=vec4(vec3(.96)*(.34+.66*l)*dim,c.a*op*(.62+.38*l));}`}),m=flat(.8,mat,0);
 g.add(m);spin.add(g);FX.push({i,g,upd:(t,a,dt)=>{m.rotation.z+=dt*.45;mat.uniforms.op.value=a}})}}
/* Riyadh: a missile from Yemen, an interceptor from Riyadh, a burst where they meet */
{const i=ix('SA');if(i>=0){const s=S[i],a=v3(15.37,44.19,1).normalize(),b=v3(s.lat,s.lon,1).normalize(),N=60,mp=[];for(let k=0;k<=N;k++){const f=k/N;mp.push(slerpV(a,b,f).multiplyScalar(ER*(1.004+.06*Math.sin(Math.PI*f))))}
 const mk=Math.round(N*.8),M=mp[mk],md=M.clone().normalize(),mAlt=M.length()/ER-1,ip=[];for(let k=0;k<=30;k++){const f=k/30;ip.push(slerpV(b,md,f).multiplyScalar(ER*(1.004+mAlt*f+.02*Math.sin(Math.PI*f))))}
 const g=new T.Group(),lm=new T.LineBasicMaterial({color:lin(COL.worse),transparent:true}),lg=new T.BufferGeometry().setFromPoints(mp),im=new T.LineBasicMaterial({color:lin(COL.flat),transparent:true}),ig=new T.BufferGeometry().setFromPoints(ip);
 const hm=new T.SpriteMaterial({map:dotT,color:lin('#ffd9cf'),blending:T.AdditiveBlending,transparent:true,depthWrite:false}),hh=new T.Sprite(hm),jm=new T.SpriteMaterial({map:dotT,blending:T.AdditiveBlending,transparent:true,depthWrite:false}),jh=new T.Sprite(jm),bm=new T.SpriteMaterial({map:flashT,blending:T.AdditiveBlending,transparent:true,depthWrite:false}),bs=new T.Sprite(bm);
 hh.scale.setScalar(.06);jh.scale.setScalar(.045);bs.position.copy(M);g.add(new T.Line(lg,lm),new T.Line(ig,im),hh,jh,bs);spin.add(g);
 FX.push({i,g,upd:(t,al)=>{const q=t%5.6,fm=clamp(q/2.4),fi=clamp((q-1.3)/1.1),fade=q<2.4?1:clamp(1-(q-2.4)/1.4);lg.setDrawRange(0,Math.max(2,Math.round(fm*mk)+1));ig.setDrawRange(0,Math.max(2,Math.round(fi*30)+1));
  lm.opacity=.9*fade*al;im.opacity=fi>0?.75*fade*al:0;hh.visible=q<2.4;hh.position.copy(mp[Math.round(fm*mk)]);hm.opacity=al;jh.visible=fi>0&&q<2.4;jh.position.copy(ip[Math.round(fi*30)]);jm.opacity=al;
  const bq=q-2.4;bs.visible=bq>0&&bq<.9;bs.scale.setScalar(.06+.3*clamp(bq/.12));bm.opacity=al*(bq<.12?1:clamp(1-(bq-.12)/.78))}})}}
/* Strait of Hormuz: a dashed blockade line across the exit, warships on it, tankers held inside the Gulf */
{const i=ix('IR');if(i>=0){const C=[26.55,56.45],g=new T.Group(),Cp=v3(C[0],C[1],ER),bar=[];for(let k=0;k<=48;k++)bar.push(offs(C[0],C[1],40+k/48*180,.13,.003));
 const bmat=dashM(COL.flat,.9,90,.6);g.add(lineD(bar,bmat));const sm=[];
 const ship=(b,d,head,sz,op)=>{const m=new T.MeshBasicMaterial({map:shipT,color:lin(COL.flat),transparent:true,depthWrite:false,opacity:op}),pl=new T.Mesh(new T.PlaneGeometry(sz,sz),m),o=new T.Group();pl.rotation.x=-Math.PI/2;o.add(pl);const p=offs(C[0],C[1],b,d,.002);o.position.copy(p);o.quaternion.copy(shipQ(p,head(p)));g.add(o);sm.push([m,op]);return o};
 const toC=p=>Cp.clone().sub(p);[[285,.1],[302,.17],[268,.21],[292,.27]].forEach(([b,d])=>ship(b,d,toC,.06,.8));
 [80,130,180].forEach(b=>ship(b,.13,p=>offs(C[0],C[1],b+10,.13).sub(p),.075,1));
 const mv=ship(278,.34,toC,.06,.9),mvm=sm[sm.length-1][0];spin.add(g);
 FX.push({i,g,upd:(t,a)=>{bmat.uniforms.t.value=t;bmat.uniforms.op.value=.9*a;sm.forEach(([m,op])=>m.opacity=op*a);const q=t%7,f=smooth(clamp(q/4));const p=offs(C[0],C[1],278,lerp(.34,.05,f),.002);mv.position.copy(p);mv.quaternion.copy(shipQ(p,toC(p)));mvm.opacity=.9*a*(q>6.5?clamp((7-q)/.5):1)}})}}
/* Brussels to Moscow: the sanctions package as a dashed arc */
{const i=ix('RU');if(i>=0){const s=S[i],a=v3(s.lat,s.lon,1).normalize(),b=v3(55.75,37.62,1).normalize(),pts=[];for(let k=0;k<=60;k++){const f=k/60;pts.push(slerpV(a,b,f).multiplyScalar(ER*(1.004+.07*Math.sin(Math.PI*f))))}
 const mat=dashM(COL.flat,.8,60,1.2),g=new T.Group();g.add(lineD(pts,mat));const end=onSurf(55.75,37.62,ER*1.002),em2=new T.MeshBasicMaterial({map:thinRingT,color:lin(COL.flat),transparent:true,depthWrite:false});end.add(flat(.12,em2));g.add(end);spin.add(g);
 FX.push({i,g,upd:(t,al)=>{mat.uniforms.t.value=t;mat.uniforms.op.value=.8*al;em2.opacity=.7*al}})}}
/* Burkina Faso: troops, so only a hatched region */
{const i=ix('BF');if(i>=0){const s=S[i],g=onSurf(s.lat,s.lon,ER*1.003),m=new T.MeshBasicMaterial({map:hatchT,color:lin(COL.flat),transparent:true,depthWrite:false});g.add(flat(.5,m,0));spin.add(g);FX.push({i,g,upd:(t,a)=>{m.opacity=.55*a}})}}
/* Colombia: attacks in eight departments, one outlet, so faint scattered dots */
{const i=ix('CO');if(i>=0){const g=new T.Group(),ds=[];let sd=11;const rr=()=>(sd=sd*16807%2147483647)/2147483647;for(let k=0;k<13;k++){const m=new T.SpriteMaterial({map:dotT,color:lin(COL.flat),transparent:true,depthWrite:false}),sp=new T.Sprite(m);sp.position.copy(v3(2+rr()*8.5,-77+rr()*5.5,ER*1.004));sp.scale.setScalar(.035);g.add(sp);ds.push(m)}spin.add(g);
 FX.push({i,g,upd:(t,a)=>ds.forEach((m,k)=>{const q=(t*.5+k/13)%1;m.opacity=a*(.15+.55*Math.max(0,1-q*3))})})}}
/* followed countries glow on the alerts step */
const CEN={UA:[48.5,31.3,1],IR:[32.4,53.7,1.1],RU:[56,40,1.4],SA:[24,45,1],JP:[36.5,138.5,.8],MV:[3.2,73.2,.5],CO:[4,-73,.9],BF:[12.3,-1.7,.7]};
const glows=Object.entries(CEN).map(([cc,[la,lo,sz]])=>{const g=onSurf(la,lo,ER*1.002),m=new T.MeshBasicMaterial({map:glowT,transparent:true,depthWrite:false,opacity:0});g.add(flat(sz,m,0));spin.add(g);return{cc,m}});
/* labels */
const grp=[];S.forEach((s,i)=>{const g=grp.find(g=>Math.hypot(S[g[0]].lat-s.lat,S[g[0]].lon-s.lon)<2.5);g?g.push(i):grp.push([i])});
$('#labels').innerHTML=grp.map(g=>`<span class="lb off" data-i="${g[0]}"></span>`).join('');
const lbs=[...$('#labels').children];
const grpOrd=grp.map((g,k)=>k).sort((p,q)=>Math.max(...grp[q].map(i=>S[i].n))-Math.max(...grp[p].map(i=>S[i].n)));
addEventListener('wwp-range',()=>{if(cardI>=0&&!shown(cardI))closeCard()});

/* cabin */
const cabin=new T.Group();sc.add(cabin);cabin.visible=false;
/* cabin panels, from the same painters as the walls: enamel over aluminium, a recessed seam all round, screws with tool marks,
   chips where the seam edge gets knocked, hairlines from things floating past, lint packed in the lower seam, light-blue velcro squares,
   a stencilled location code and an inventory barcode. A bump map gives the lamps real edges to catch; a roughness map polishes the
   patch where hands push off */
const PN=small?512:1024,PK=PN/1024;
const panelMaps=(()=>{const mk=()=>{const c=document.createElement('canvas');c.width=c.height=PN;return[c,c.getContext('2d')]};
 const [c,g]=mk(),[b,h]=mk(),[r,q]=mk();g.scale(PK,PK);h.scale(PK,PK);q.scale(PK,PK);const N=1024;
 let s=5;const R=()=>(s=s*16807%2147483647)/2147483647;
 /* colour: enamel with orange peel and faint film variation */
 g.fillStyle='#19212b';g.fillRect(0,0,N,N);g.fillStyle=g.createPattern(MAT.grain(256,18),'repeat');g.fillRect(0,0,N,N);
 const lg=g.createLinearGradient(0,0,N,N);lg.addColorStop(0,'rgba(255,255,255,.025)');lg.addColorStop(1,'rgba(0,0,0,.05)');g.fillStyle=lg;g.fillRect(0,0,N,N);
 /* bump: mid grey, seams sunk, heads raised */
 h.fillStyle='#808080';h.fillRect(0,0,N,N);h.globalAlpha=.5;h.fillStyle=h.createPattern(MAT.grain(256,30),'repeat');h.fillRect(0,0,N,N);h.globalAlpha=1;
 /* roughness: satin paint everywhere, a polished push-off patch low in the middle */
 q.fillStyle='#d2d2d2';q.fillRect(0,0,N,N);const pg=q.createRadialGradient(560,700,10,560,700,190);pg.addColorStop(0,'#8c8c8c');pg.addColorStop(1,'rgba(210,210,210,0)');q.fillStyle=pg;q.fillRect(0,0,N,N);
 g.globalAlpha=.9;g.drawImage(MAT.scuff(160),400,560,320,280);g.globalAlpha=1;
 /* hairline scratches */
 g.drawImage(MAT.scratch(1024,.25,46,.85),0,0);h.globalAlpha=.35;h.drawImage(MAT.scratch(1024,.25,30,1),0,0);h.globalAlpha=1;
 /* the seam: an 8px gap, lit bevel on the top and left, shadow on the bottom and right */
 const E=10;g.fillStyle='#07090c';g.fillRect(0,0,N,E);g.fillRect(0,N-E,N,E);g.fillRect(0,0,E,N);g.fillRect(N-E,0,E,N);
 g.fillStyle='rgba(255,255,255,.12)';g.fillRect(E,E,N-2*E,2);g.fillRect(E,E,2,N-2*E);g.fillStyle='rgba(0,0,0,.4)';g.fillRect(E,N-E-3,N-2*E,3);g.fillRect(N-E-3,E,3,N-2*E);
 h.fillStyle='#000';h.fillRect(0,0,N,E);h.fillRect(0,N-E,N,E);h.fillRect(0,0,E,N);h.fillRect(N-E,0,E,N);
 /* chipped paint along the seam edges, lint in the bottom seam */
 const ch=MAT.chips(1024,12,30);g.drawImage(ch,0,E);g.drawImage(MAT.rot(ch,2),0,N-E-12);g.drawImage(MAT.rot(MAT.chips(1024,12,18),3),E,0);g.drawImage(MAT.rot(MAT.chips(1024,12,18),1),N-E-12,0);
 g.drawImage(MAT.seam(1024,22),0,N-E-22);
 /* screws: pan heads with a cross recess; the corner ones get opened, so they carry tool marks */
 const screw=(x,y,tm)=>{if(tm)g.drawImage(MAT.tool(26),x-26,y-26,52,52);
  const sg=g.createRadialGradient(x-3,y-3,1,x,y,9);sg.addColorStop(0,'#e3e7ea');sg.addColorStop(.6,'#8d939a');sg.addColorStop(1,'#3a3f45');g.fillStyle='rgba(0,0,0,.55)';g.beginPath();g.arc(x+1.5,y+2,10,0,7);g.fill();g.fillStyle=sg;g.beginPath();g.arc(x,y,9,0,7);g.fill();
  g.strokeStyle='#1b1e22';g.lineWidth=2.4;const a=R()*Math.PI;for(const d of[0,Math.PI/2]){g.beginPath();g.moveTo(x+Math.cos(a+d)*5.5,y+Math.sin(a+d)*5.5);g.lineTo(x-Math.cos(a+d)*5.5,y-Math.sin(a+d)*5.5);g.stroke()}
  const hb=h.createRadialGradient(x,y,1,x,y,10);hb.addColorStop(0,'#e0e0e0');hb.addColorStop(.85,'#b0b0b0');hb.addColorStop(1,'rgba(128,128,128,0)');h.fillStyle=hb;h.beginPath();h.arc(x,y,10,0,7);h.fill();
  q.fillStyle='#707070';q.beginPath();q.arc(x,y,9,0,7);q.fill()};
 for(const[x,y,t]of[[34,34,1],[990,34,0],[34,990,0],[990,990,1],[512,34,0],[512,990,1],[34,512,0],[990,512,0]])screw(x,y,t);
 /* velcro squares, light blue as on the Shuttle and the station, greyed with lint at the edges */
 const lp=g.createPattern(MAT.loops(48),'repeat');for(const[x,y,w,hh]of[[150,170,70,46],[760,620,92,46]]){g.fillStyle='rgba(0,0,0,.45)';g.fillRect(x+2,y+3,w,hh);g.fillStyle='#86a2c4';g.fillRect(x,y,w,hh);g.fillStyle=lp;g.fillRect(x,y,w,hh);g.strokeStyle='rgba(200,206,214,.35)';g.lineWidth=1.5;g.strokeRect(x+1,y+1,w-2,hh-2);
  h.fillStyle='#a8a8a8';h.fillRect(x,y,w,hh);q.fillStyle='#fff';q.fillRect(x,y,w,hh)}
 /* stencilled location code, worn through in places */
 g.save();g.font='600 30px "JetBrains Mono",monospace';g.fillStyle='rgba(226,231,238,.5)';g.fillText('WWP1 S2',64,96);g.font='500 17px "JetBrains Mono",monospace';g.fillStyle='rgba(226,231,238,.32)';g.fillText('AFT  ▸  NADIR',66,122);
 g.globalCompositeOperation='destination-out';for(let k=0;k<70;k++){g.fillStyle=`rgba(0,0,0,${.3+R()*.6})`;g.fillRect(60+R()*170,70+R()*58,1+R()*3,1+R()*2)}g.restore();
 /* inventory barcode, its corner lifting a little */
 g.drawImage(MAT.bar('WWP1 S2 0417'),820,880,124,34);g.fillStyle='rgba(0,0,0,.25)';g.beginPath();g.moveTo(944,880);g.lineTo(944,892);g.lineTo(932,880);g.fill();q.fillStyle='#606060';q.fillRect(820,880,124,34);
 /* dust specks everywhere, sparse */
 g.globalAlpha=.55;g.drawImage(MAT.dust(1024,true,260,12),0,0);g.globalAlpha=1;
 return{c,b,r}})();
const mkTex=(rx,ry)=>{const w=(cvs,srgb)=>{const t=new T.CanvasTexture(cvs);t.wrapS=t.wrapT=T.RepeatWrapping;t.repeat.set(rx,ry);t.anisotropy=8;if(srgb&&T.sRGBEncoding)t.encoding=T.sRGBEncoding;return t};return{map:w(panelMaps.c,1),bumpMap:w(panelMaps.b),roughnessMap:w(panelMaps.r)}};
const wallM=(rx,ry)=>new T.MeshStandardMaterial({...mkTex(rx,ry),bumpScale:.012,roughness:.95,metalness:.25});
/* the window frame: anodized aluminium, brushed, its inner lip polished by hands steadying a camera */
const frameMaps=(()=>{const N=512,c=document.createElement('canvas'),r=document.createElement('canvas');c.width=c.height=r.width=r.height=N;const g=c.getContext('2d'),q=r.getContext('2d');
 g.fillStyle='#4b5563';g.fillRect(0,0,N,N);g.fillStyle=g.createPattern(MAT.grain(256,14),'repeat');g.fillRect(0,0,N,N);g.globalAlpha=.7;g.drawImage(MAT.scratch(512,.1,22,.8),0,0);g.globalAlpha=.5;g.drawImage(MAT.dust(512,true,80,4),0,0);g.globalAlpha=1;
 q.fillStyle='#7a7a7a';q.fillRect(0,0,N,N);q.globalAlpha=.35;q.fillStyle=q.createPattern(MAT.grain(256,40),'repeat');q.fillRect(0,0,N,N);q.globalAlpha=1;
 const t=new T.CanvasTexture(c),tr=new T.CanvasTexture(r);for(const x of[t,tr]){x.wrapS=x.wrapT=T.RepeatWrapping;x.repeat.set(.7,.7);x.anisotropy=8}if(T.sRGBEncoding)t.encoding=T.sRGBEncoding;return{map:t,roughnessMap:tr}})();
const frameM=new T.MeshStandardMaterial({...frameMaps,color:0xffffff,roughness:.62,metalness:.62});
const darkM=new T.MeshStandardMaterial({color:0x0b0f14,roughness:.75,metalness:.35});
const rubberM=new T.MeshStandardMaterial({color:0x07080a,roughness:.6,metalness:0});
const oct=(r,cx,cy)=>{const s=new T.Shape();for(let i=0;i<8;i++){const a=Math.PI/8+i*Math.PI/4,x=cx+Math.cos(a)*r,y=cy+Math.sin(a)*r;i?s.lineTo(x,y):s.moveTo(x,y)}s.closePath();return s};
const octP=(r,cx,cy)=>{const p=new T.Path();for(let i=0;i<8;i++){const a=Math.PI/8+i*Math.PI/4,x=cx+Math.cos(a)*r,y=cy+Math.sin(a)*r;i?p.lineTo(x,y):p.moveTo(x,y)}p.closePath();return p};
/* front wall with a large octagonal window */
{const s=new T.Shape();s.moveTo(-CW,CY0);s.lineTo(CW,CY0);s.lineTo(CW,CY1);s.lineTo(-CW,CY1);s.closePath();s.holes.push(octP(RW,0,WY));
 const m=new T.Mesh(new T.ExtrudeGeometry(s,{depth:.1,bevelEnabled:false}),wallM(.25,.25));m.position.z=CZ0;cabin.add(m);
 const f=oct(RW+.24,0,WY);f.holes.push(octP(RW,0,WY));const fm=new T.Mesh(new T.ExtrudeGeometry(f,{depth:.26,bevelEnabled:true,bevelSize:.03,bevelThickness:.03,bevelSegments:2}),frameM);fm.position.z=CZ0+.02;cabin.add(fm);
 const bolts=new T.InstancedMesh(new T.CylinderGeometry(.03,.03,.035,6),frameM,16),wash=new T.InstancedMesh(new T.CylinderGeometry(.044,.044,.008,24),frameM,16);const M=new T.Matrix4(),q=new T.Quaternion().setFromAxisAngle(new T.Vector3(1,0,0),Math.PI/2);for(let i=0;i<16;i++){const a=i*Math.PI/8;M.compose(new T.Vector3(Math.cos(a)*(RW+.12),WY+Math.sin(a)*(RW+.12),CZ0+.31),q,new T.Vector3(1,1,1));bolts.setMatrixAt(i,M);M.compose(new T.Vector3(Math.cos(a)*(RW+.12),WY+Math.sin(a)*(RW+.12),CZ0+.295),q,new T.Vector3(1,1,1));wash.setMatrixAt(i,M)}cabin.add(bolts,wash);
 /* the rubber seal between frame and pane */
 {const gk=oct(RW+.03,0,WY);gk.holes.push(octP(RW-.012,0,WY));const gm=new T.Mesh(new T.ExtrudeGeometry(gk,{depth:.04,bevelEnabled:true,bevelSize:.008,bevelThickness:.008,bevelSegments:2}),rubberM);gm.position.z=CZ0+.03;cabin.add(gm)}
 /* engraved placard on the lower-left frame face, the way station windows are labelled; set high on the face so the console below never covers it */
 {const pc=cvTex(512,g=>{g.fillStyle='#14171b';g.fillRect(0,96,512,320);g.fillStyle=g.createPattern(MAT.brushed(256,64,500),'repeat');g.fillRect(0,96,512,320);
   g.strokeStyle='rgba(255,255,255,.18)';g.lineWidth=3;g.strokeRect(6,102,500,308);g.fillStyle='rgba(236,240,244,.92)';g.font='600 60px Inter,system-ui,sans-serif';g.fillText('WINDOW  W1',36,192);
   g.font='500 30px Inter,system-ui,sans-serif';g.fillStyle='rgba(236,240,244,.8)';g.fillText('SCRATCH PANE INSTALLED',36,264);g.fillText('CLEAN WITH LENS TISSUE ONLY',36,310);
   g.fillStyle='rgba(236,240,244,.55)';g.font='500 26px "JetBrains Mono",monospace';g.fillText('WWP1-W1  P/N 683-17049-3',36,380);
   for(const[x,y]of[[24,118],[488,118],[24,392],[488,392]]){const r=g.createRadialGradient(x-2,y-2,1,x,y,9);r.addColorStop(0,'#e8ebee');r.addColorStop(1,'#4a5058');g.fillStyle=r;g.beginPath();g.arc(x,y,8,0,7);g.fill()}});
  if(T.sRGBEncoding)pc.encoding=T.sRGBEncoding;
  const pl=new T.Mesh(new T.PlaneGeometry(.33,.33),new T.MeshStandardMaterial({map:pc,transparent:true,roughness:.5,metalness:.3}));const d=(RW+.12)*Math.cos(Math.PI/8),a=5*Math.PI/4;
  pl.position.set(Math.cos(a)*d-.707*.47,WY+Math.sin(a)*d+.707*.47,CZ0+.318);pl.rotation.z=Math.PI/4;cabin.add(pl)}
 /* a blue anodized handrail beside the window, worn bare where hands grab it */
 {const hm=new T.MeshStandardMaterial({color:0x3f6fae,roughness:.38,metalness:.55}),bare=new T.MeshStandardMaterial({color:0xb9c2cc,roughness:.3,metalness:.85}),sm=new T.MeshStandardMaterial({color:0x9aa3ad,roughness:.4,metalness:.8});
  for(const sx of[-1,1]){const x=sx*1.74,rail=new T.Group();const top=new T.Mesh(new T.CylinderGeometry(.03,.03,.62,16),hm),mid=new T.Mesh(new T.CylinderGeometry(.031,.031,.26,16),bare),bot=new T.Mesh(new T.CylinderGeometry(.03,.03,.62,16),hm);
   top.position.y=.44;bot.position.y=-.44;rail.add(top,mid,bot);for(const y of[-.7,.7]){const so=new T.Mesh(new T.BoxGeometry(.07,.07,.12),sm);so.position.set(0,y,-.06);rail.add(so)}
   rail.position.set(x,WY,CZ0+.2);cabin.add(rail)}}
 const gT=cvTex(1024,g=>{const r=g.createLinearGradient(0,0,1024,1024);r.addColorStop(0,'rgba(255,255,255,.06)');r.addColorStop(.3,'rgba(255,255,255,0)');r.addColorStop(.64,'rgba(255,255,255,0)');r.addColorStop(.7,'rgba(255,255,255,.03)');r.addColorStop(.77,'rgba(255,255,255,0)');g.fillStyle=r;g.fillRect(0,0,1024,1024);
  /* the two cabin lamps, reflected softly near the top */
  for(const[x,y,rad,al]of[[300,130,150,.1],[724,130,150,.1]]){const l=g.createRadialGradient(x,y,3,x,y,rad);l.addColorStop(0,`rgba(235,242,250,${al})`);l.addColorStop(.25,`rgba(235,242,250,${al*.45})`);l.addColorStop(1,'rgba(235,242,250,0)');g.fillStyle=l;g.beginPath();g.ellipse(x,y,rad*1.4,rad*.7,0,0,7);g.fill()}
  /* smears where hands and foreheads steady the body: oily haze, with prints inside */
  for(const[x,y,rx,ry,a,al]of[[190,880,70,100,.6,.04],[90,560,40,60,.3,.03],[880,890,60,84,-.5,.035]]){const m=g.createRadialGradient(x,y,4,x,y,Math.max(rx,ry));m.addColorStop(0,`rgba(255,255,255,${al})`);m.addColorStop(1,'rgba(255,255,255,0)');g.fillStyle=m;g.beginPath();g.ellipse(x,y,rx,ry,a,0,7);g.fill()}
  g.drawImage(MAT.prints(320,200,3,'255,255,255',1.5),70,770,330,206);g.drawImage(MAT.prints(320,200,2,'255,255,255',1.3),760,800,240,150);g.drawImage(MAT.prints(320,200,2,'255,255,255',1.2),20,470,190,118);
  /* micro scratches on the scratch pane, mostly from wiping in arcs */
  g.globalAlpha=.55;g.drawImage(MAT.scratch(1024,2.3,40,.4),0,0);g.globalAlpha=.6;g.drawImage(MAT.dust(1024,true,240,10),0,0);g.globalAlpha=1;
  const v=g.createRadialGradient(512,512,360,512,512,600);v.addColorStop(0,'rgba(0,0,0,0)');v.addColorStop(1,'rgba(150,165,185,.06)');g.fillStyle=v;g.fillRect(0,0,1024,1024)});
 const gg=new T.ShapeGeometry(oct(RW,0,WY)),uv=gg.attributes.uv,pp=gg.attributes.position;for(let k=0;k<uv.count;k++)uv.setXY(k,(pp.getX(k)+RW)/(2*RW),(pp.getY(k)-WY+RW)/(2*RW));
 const gl=new T.Mesh(gg,new T.MeshBasicMaterial({map:gT,transparent:true,depthWrite:false}));gl.position.z=CZ0+.05;cabin.add(gl)}
const plane=(w,h,mat,pos,rot)=>{const m=new T.Mesh(new T.PlaneGeometry(w,h),mat);m.position.copy(pos);m.rotation.set(...rot);cabin.add(m);return m};
const DZ=CZ1-CZ0,MZ=(CZ0+CZ1)/2,HY=CY1-CY0,MY=(CY0+CY1)/2;
plane(DZ,HY,wallM(1.1,.9),new T.Vector3(CW,MY,MZ),[0,-Math.PI/2,0]);
plane(DZ,HY,wallM(1.1,.9),new T.Vector3(-CW,MY,MZ),[0,Math.PI/2,0]);
plane(2*CW,DZ,wallM(1.3,1.1),new T.Vector3(0,CY1,MZ),[Math.PI/2,0,0]);
plane(2*CW,DZ,darkM,new T.Vector3(0,CY0,MZ),[-Math.PI/2,0,0]);
plane(2*CW,HY,darkM,new T.Vector3(0,MY,CZ1),[0,Math.PI,0]);
for(const x of[-1.1,1.1]){const l=new T.Mesh(new T.BoxGeometry(.12,.02,DZ-.5),new T.MeshBasicMaterial({color:0xbfcad8}));l.position.set(x,CY1-.01,MZ);cabin.add(l)}
for(const sx of[-1,1])for(const y of[-1.1,1.42]){const r=new T.Mesh(new T.CylinderGeometry(.022,.022,DZ-.3,10),frameM);r.rotation.x=Math.PI/2;r.position.set(sx*(CW-.12),y,MZ);cabin.add(r)}
for(const sx of[-1,1]){const fr=new T.Mesh(new T.BoxGeometry(.05,2.36,3.7),darkM);fr.position.set(sx*(CW-.03),.1,.15);cabin.add(fr)}
/* the console desk sits low, so from the window view it frames the bottom of the glass and never covers the Earth */
const CON_P=new T.Vector3(0,-1.15,-1.2),CON_R=-1.0,CON_N=new T.Vector3(0,Math.sin(-CON_R),Math.cos(CON_R));
{const slab=new T.Mesh(new T.BoxGeometry(2.52,1.44,.06),darkM);slab.position.copy(CON_P).addScaledVector(CON_N,-.05);slab.rotation.x=CON_R;cabin.add(slab);
 const ped=new T.Mesh(new T.BoxGeometry(2.3,.42,.7),darkM);ped.position.set(0,CY0+.21,-1.05);cabin.add(ped);
 const lip=new T.Mesh(new T.BoxGeometry(2.6,.04,.06),frameM);lip.position.copy(CON_P).addScaledVector(new T.Vector3(0,Math.cos(-CON_R),-Math.sin(-CON_R)),.73);lip.rotation.x=CON_R;cabin.add(lip)}
{const ledge=new T.Mesh(new T.BoxGeometry(.34,.05,DZ-.8),frameM);ledge.position.set(-CW+.17,-1.05,MZ);cabin.add(ledge)}
/* your own legs at the console, built in the cabin so the camera finds them as it looks down and loses them as it turns away.
   Posture from NASA's STS-57 neutral body posture study (TM-2003-104805, Table 1): crew knees bent 11-87 deg, hips spread 3.5-20 deg, ankles pointed 6-41 deg; the body leans back with the feet hooked ahead.
   Toes hooked under off-white webbing foot loops on blue anodized plates at the console base, teal socks, navy cotton twill trousers, as in NASA photo iss061e026260.
   Materials are made, not painted flat: twill with double-stitched seams, a turned and stitched hem, folds stacked over the ankle and pulled at the knee (valleys darker, ridges lighter);
   a ribbed sock cuff, tube-knit foot with darker reinforced toe and heel, a toe seam, fibres standing off the edge; webbing with a twill weave, two stitch rows and frayed edges.
   Thigh and shin are solved from hip and ankle each frame (two-bone IK), so a heel can lift, a foot can twist and a knee can sway while the toes stay hooked. */
const LEGS=(()=>{const cv=(w,h,f)=>{const c=document.createElement('canvas');c.width=w;c.height=h;f(c.getContext('2d'),w,h);return c};
 const tx=(c,rx,ry,srgb)=>{const t=new T.CanvasTexture(c);t.wrapS=t.wrapT=T.RepeatWrapping;t.repeat.set(rx,ry);t.anisotropy=8;if(srgb&&T.sRGBEncoding)t.encoding=T.sRGBEncoding;return t};
 let sd=11;const rn=()=>(sd=sd*16807%2147483647)/2147483647;
 /* tube-knit jersey: each stitch is a V of two slanted loops; height and colour drawn together so the bump and the shading agree */
 const knitPair=(N,base,col)=>{const c=cv(N,N,()=>{}),h=cv(N,N,()=>{}),g=c.getContext('2d'),q=h.getContext('2d'),S=N/16;g.fillStyle=col(0);g.fillRect(0,0,N,N);q.fillStyle='#202020';q.fillRect(0,0,N,N);
  for(let j=0;j<16;j++)for(let i=0;i<16;i++){const x=i*S+S/2,y=j*S+S/2,v=(rn()-.5)*.12;
   for(const s of[-1,1]){g.save();g.translate(x+s*S*.2,y);g.rotate(s*.42);const gr=g.createLinearGradient(-S*.21,0,S*.21,0);gr.addColorStop(0,col(-.12+v));gr.addColorStop(.45,col(.13+v));gr.addColorStop(1,col(-.08+v));g.fillStyle=gr;g.beginPath();g.ellipse(0,0,S*.21,S*.6,0,0,7);g.fill();g.restore();
    q.save();q.translate(x+s*S*.2,y);q.rotate(s*.42);const hr=q.createLinearGradient(-S*.2,0,S*.2,0);hr.addColorStop(0,'#505050');hr.addColorStop(.5,'#e0e0e0');hr.addColorStop(1,'#505050');q.fillStyle=hr;q.beginPath();q.ellipse(0,0,S*.2,S*.58,0,0,7);q.fill();q.restore()}}
  /* the sinker loops between wales sit deeper: a dark furrow down each column edge */
  for(let i=0;i<=16;i++){g.fillStyle='rgba(0,20,25,.32)';g.fillRect(i*S-S*.06,0,S*.12,N);q.fillStyle='rgba(0,0,0,.6)';q.fillRect(i*S-S*.06,0,S*.12,N)}
  /* heather: the yarn is plied from slightly different teals, so the colour drifts in soft patches */
  for(let i=0;i<90;i++){const x=rn()*N,y=rn()*N,r=S*(.6+rn()*1.6),m=g.createRadialGradient(x,y,0,x,y,r);m.addColorStop(0,rn()<.5?'rgba(150,230,215,.05)':'rgba(0,40,45,.06)');m.addColorStop(1,'rgba(0,0,0,0)');g.fillStyle=m;g.fillRect(x-r,y-r,2*r,2*r)}
  /* stray fibres and a few pills */
  for(let i=0;i<N*1.2;i++){const x=rn()*N,y=rn()*N,a=rn()*6.3,l=S*(.3+rn()*.8);g.strokeStyle=col(.3).replace('rgb','rgba').replace(')',`,${(.18+rn()*.2).toFixed(2)})`);g.lineWidth=.6;g.beginPath();g.moveTo(x,y);g.quadraticCurveTo(x+Math.cos(a)*l*.6+S*.1,y+Math.sin(a)*l*.6,x+Math.cos(a)*l,y+Math.sin(a)*l);g.stroke()}
  return[c,h]};
 const teal=d=>{const k=1+d,r=Math.round(Math.min(255,58*k)),gg=Math.round(Math.min(255,158*k)),b=Math.round(Math.min(255,149*k));return`rgb(${r},${gg},${b})`};
 const[kC,kH]=knitPair(512,'',teal);
 /* ribbed cuff: 2x2 rib, so the wales stand in raised columns */
 const[rC,rH]=(()=>{const N=256,c=cv(N,N,()=>{}),h=cv(N,N,()=>{}),g=c.getContext('2d'),q=h.getContext('2d'),W=N/16;g.fillStyle=teal(-.1);g.fillRect(0,0,N,N);
  for(let i=0;i<16;i++){const up=(i%4)<2,x=i*W;const gr=g.createLinearGradient(x,0,x+W,0);gr.addColorStop(0,teal(up?-.12:-.3));gr.addColorStop(.5,teal(up?.12:-.18));gr.addColorStop(1,teal(up?-.12:-.3));g.fillStyle=gr;g.fillRect(x,0,W,N);
   const hr=q.createLinearGradient(x,0,x+W,0);hr.addColorStop(0,up?'#707070':'#202020');hr.addColorStop(.5,up?'#f0f0f0':'#404040');hr.addColorStop(1,up?'#707070':'#202020');q.fillStyle=hr;q.fillRect(x,0,W,N);
   for(let y=0;y<N;y+=W*.9){g.strokeStyle='rgba(0,0,0,.18)';g.lineWidth=1;g.beginPath();g.moveTo(x+W*.15,y);g.lineTo(x+W*.5,y+W*.6);g.lineTo(x+W*.85,y);g.stroke()}}
  for(let i=0;i<220;i++){g.fillStyle=`rgba(210,250,245,${(.06+rn()*.1).toFixed(2)})`;g.fillRect(rn()*N,rn()*N,1,1+rn()*2)}return[c,h]})();
 /* trouser cloth: one non-repeating map around the whole leg. 3/1 cotton twill, double-stitched in- and outseams at the sides, a turned hem stitched 22 mm up,
    the knee rubbed paler, lint in the folds. Height map carries the twill wale, the seam ridges and the stitch dents */
 const[pC,pH]=(()=>{const N=1024,c=cv(N,N,()=>{}),h=cv(N,N,()=>{}),g=c.getContext('2d'),q=h.getContext('2d');g.fillStyle='#34415b';g.fillRect(0,0,N,N);q.fillStyle='#808080';q.fillRect(0,0,N,N);
  for(let i=-N;i<N;i+=5){g.strokeStyle='rgba(0,0,0,.20)';g.lineWidth=1.6;g.beginPath();g.moveTo(i,N);g.lineTo(i+N*.62,0);g.stroke();g.strokeStyle='rgba(190,205,235,.07)';g.lineWidth=1.2;g.beginPath();g.moveTo(i+2.5,N);g.lineTo(i+2.5+N*.62,0);g.stroke();
   q.strokeStyle='#5a5a5a';q.lineWidth=1.8;q.beginPath();q.moveTo(i,N);q.lineTo(i+N*.62,0);q.stroke();q.strokeStyle='#b4b4b4';q.lineWidth=1.4;q.beginPath();q.moveTo(i+2.5,N);q.lineTo(i+2.5+N*.62,0);q.stroke()}
  /* slub: uneven yarn shows as short pale and dark streaks along the weft */
  for(let i=0;i<900;i++){const x=rn()*N,y=rn()*N,l=6+rn()*26;g.fillStyle=rn()<.5?`rgba(150,170,210,${(.05+rn()*.06).toFixed(2)})`:`rgba(0,0,0,${(.05+rn()*.06).toFixed(2)})`;g.fillRect(x,y,l,1.4)}
  /* knee rub at the front (u .5), near the top of the map */
  const kr=g.createRadialGradient(N*.5,N*.12,10,N*.5,N*.12,N*.2);kr.addColorStop(0,'rgba(170,185,215,.16)');kr.addColorStop(1,'rgba(170,185,215,0)');g.fillStyle=kr;g.fillRect(0,0,N,N*.4);
  /* in- and outseams at u .25 and .75: a raised welt, its shadow, two rows of stitches in a slightly lighter thread */
  for(const u of[.25,.75]){const x=u*N;g.fillStyle='rgba(0,0,0,.28)';g.fillRect(x+5,0,4,N);g.fillStyle='rgba(185,200,230,.10)';g.fillRect(x-4,0,7,N);q.fillStyle='#d0d0d0';q.fillRect(x-5,0,10,N);q.fillStyle='#3a3a3a';q.fillRect(x+5,0,3,N);
   for(const o of[-4,3])for(let y=0;y<N;y+=9){g.fillStyle='rgba(150,165,198,.85)';g.fillRect(x+o,y,1.8,5.5);q.fillStyle='#262626';q.fillRect(x+o,y+5.5,1.6,3.5)}}
  /* turned hem at the bottom: the fold edge is worn paler, a stitch row 22 mm up (about 50 px at 0.45 mm/px) */
  const hm=g.createLinearGradient(0,N-30,0,N);hm.addColorStop(0,'rgba(0,0,0,0)');hm.addColorStop(1,'rgba(180,195,225,.22)');g.fillStyle=hm;g.fillRect(0,N-30,N,30);
  for(let x=0;x<N;x+=9){g.fillStyle='rgba(150,165,198,.9)';g.fillRect(x,N-50,5.5,1.9);q.fillStyle='#262626';q.fillRect(x+5.5,N-50,3.5,1.6)}q.fillStyle='#d8d8d8';q.fillRect(0,N-48,N,40);
  /* lint and a couple of pale threads */
  for(let i=0;i<160;i++){g.fillStyle=`rgba(220,225,235,${(.12+rn()*.18).toFixed(2)})`;const x=rn()*N,y=rn()*N;g.fillRect(x,y,1+rn()*2,1+rn()*2)}
  return[c,h]})();
 /* webbing: tight twill weave across, two stitch rows, edges fraying into loose fibres (alpha), a grey patch where toes push */
 const[wC,wA]=(()=>{const W=256,H=128,c=cv(W,H,()=>{}),a=cv(W,H,()=>{}),g=c.getContext('2d'),q=a.getContext('2d');g.fillStyle='#d6d3ca';g.fillRect(0,0,W,H);
  for(let x=-H;x<W;x+=3){g.strokeStyle='rgba(0,0,0,.17)';g.lineWidth=1.1;g.beginPath();g.moveTo(x,H);g.lineTo(x+H*.5,0);g.stroke();g.strokeStyle='rgba(255,255,255,.1)';g.lineWidth=.8;g.beginPath();g.moveTo(x+1.5,H);g.lineTo(x+1.5+H*.5,0);g.stroke()}
  for(let y=0;y<H;y+=4){g.fillStyle='rgba(255,255,255,.07)';g.fillRect(0,y,W,1.5)}
  for(const y of[17,H-18])for(let x=3;x<W;x+=8){g.fillStyle='rgba(84,72,52,.7)';g.fillRect(x,y,5,1.6)}
  const dt=g.createRadialGradient(W/2,H/2,4,W/2,H/2,W*.3);dt.addColorStop(0,'rgba(92,86,74,.2)');dt.addColorStop(1,'rgba(92,86,74,0)');g.fillStyle=dt;g.fillRect(0,0,W,H);
  g.fillStyle='rgba(0,0,0,.22)';g.fillRect(0,8,W,2);g.fillRect(0,H-10,W,2);
  q.fillStyle='#000';q.fillRect(0,0,W,H);q.fillStyle='#fff';q.fillRect(0,9,W,H-18);for(let i=0;i<70;i++){const x=rn()*W,top=rn()<.5;q.fillRect(x,top?9-(2+rn()*7):H-9,1,2+rn()*7)}return[c,a]})();
 const fuzz=cv(256,256,(g,w,h)=>{g.fillStyle='#000';g.fillRect(0,0,w,h);for(let i=0;i<2600;i++){g.fillStyle=`rgba(255,255,255,${(.3+rn()*.7).toFixed(2)})`;g.fillRect(rn()*w,rn()*h,1,1)}});
 const track=cv(256,16,(g,w,h)=>{const r=g.createLinearGradient(0,0,0,h);r.addColorStop(0,'#7d858e');r.addColorStop(.5,'#5c636b');r.addColorStop(1,'#3a4047');g.fillStyle=r;g.fillRect(0,0,w,h);for(let x=4;x<w;x+=16){g.fillStyle='#0d1014';g.beginPath();g.arc(x,8,4.2,0,7);g.fill();g.fillStyle='rgba(150,140,120,.45)';g.beginPath();g.arc(x+1,9,1.6,0,7);g.fill()}});
 const blob=cv(64,64,(g,w,h)=>{const r=g.createRadialGradient(32,32,2,32,32,32);r.addColorStop(0,'rgba(0,0,0,.8)');r.addColorStop(.55,'rgba(0,0,0,.38)');r.addColorStop(1,'rgba(0,0,0,0)');g.fillStyle=r;g.fillRect(0,0,w,h)});
 const anod=cv(256,256,(g,w,h)=>{g.fillStyle='#24467f';g.fillRect(0,0,w,h);for(let y=0;y<h;y++){g.fillStyle=`rgba(255,255,255,${(rn()*.05).toFixed(3)})`;g.fillRect(0,y,w,1)}g.strokeStyle='rgba(205,215,228,.5)';g.lineWidth=2;g.beginPath();g.moveTo(10,2);g.lineTo(w-14,2);g.stroke();g.strokeStyle='rgba(205,215,228,.25)';g.beginPath();g.moveTo(40,h-2);g.lineTo(150,h-2);g.stroke()});
 const sockM=new T.MeshStandardMaterial({map:tx(kC,6,7,1),bumpMap:tx(kH,6,7),bumpScale:.0007,roughness:.98,metalness:0,vertexColors:true});
 const cuffM=new T.MeshStandardMaterial({map:tx(rC,5,1.6,1),bumpMap:tx(rH,5,1.6),bumpScale:.002,roughness:.98,metalness:0,vertexColors:true});
 const fuzzM=new T.MeshStandardMaterial({color:0x6cb8ad,alphaMap:tx(fuzz,6,6),transparent:true,opacity:.32,depthWrite:false,roughness:1,metalness:0});
 const pantM=new T.MeshStandardMaterial({map:tx(pC,1,1,1),bumpMap:tx(pH,1,1),bumpScale:.0011,roughness:.88,metalness:0,vertexColors:true});
 const strapM=new T.MeshStandardMaterial({map:tx(wC,1,1,1),alphaMap:tx(wA,1,1),bumpMap:tx(wC,1,1),bumpScale:.0004,alphaTest:.5,roughness:.92,metalness:0,side:T.DoubleSide});strapM.map.wrapT=strapM.alphaMap.wrapT=strapM.bumpMap.wrapT=T.ClampToEdgeWrapping;
 const pc=cv(256,256,(g,w,h)=>{g.fillStyle='#808080';g.fillRect(0,0,w,h);for(let i=0;i<5000;i++){const v=110+rn()*40|0;g.fillStyle=`rgb(${v},${v},${v})`;g.beginPath();g.arc(rn()*w,rn()*h,1+rn()*2.2,0,7);g.fill()}}),
  cm=cv(256,256,(g,w,h)=>{g.fillStyle='#2b56a2';g.fillRect(0,0,w,h);for(let i=0;i<900;i++){g.fillStyle=`rgba(${rn()<.5?'255,255,255':'0,0,20'},${(rn()*.05).toFixed(3)})`;g.fillRect(rn()*w,rn()*h,2,2)}
   /* scuffs where boots and socks rub: short pale strokes, mostly fore and aft */for(let i=0;i<26;i++){const x=rn()*w,y=rn()*h,l=6+rn()*22;g.strokeStyle=`rgba(190,205,230,${(.12+rn()*.18).toFixed(2)})`;g.lineWidth=.7;g.beginPath();g.moveTo(x,y);g.lineTo(x+(rn()-.5)*4,y+l);g.stroke()}}),
  lab=cv(256,128,(g,w,h)=>{g.fillStyle='#8d949b';g.fillRect(0,0,w,h);g.fillStyle='#e9e6dc';g.fillRect(28,24,200,80);g.fillStyle='#2a2f36';g.font='700 22px sans-serif';g.fillText('FOOT RESTR',40,58);g.font='15px sans-serif';g.fillText('SEG1 P/N 683-1',40,86);g.fillStyle='rgba(0,0,0,.25)';g.fillRect(28,100,200,4)});
 const cradleM=new T.MeshStandardMaterial({map:tx(cm,9,9,1),bumpMap:tx(pc,14,14),bumpScale:.00025,roughness:.5,metalness:.25}),clampM=new T.MeshStandardMaterial({color:0x8d949b,roughness:.45,metalness:.6}),labelM=new T.MeshStandardMaterial({map:tx(lab,1,1,1),roughness:.7,metalness:.1}),
  blackM=new T.MeshStandardMaterial({color:0x14171b,roughness:.55,metalness:.1}),buckleM=new T.MeshStandardMaterial({color:0x2a2e34,roughness:.35,metalness:.3});
 const aoC=cv(128,128,(g,w,h)=>{for(let i=0;i<14;i++){g.strokeStyle=`rgba(0,0,10,${(.22*(1-i/14)).toFixed(3)})`;g.lineWidth=2;g.beginPath();g.moveTo(i,h);g.lineTo(i,i);g.lineTo(w-i,i);g.lineTo(w-i,h);g.stroke()}}),aoM=new T.MeshBasicMaterial({map:new T.CanvasTexture(aoC),transparent:true,depthWrite:false});
 const screwG=new T.CylinderGeometry(.0038,.0038,.0016,16),hexG=new T.CylinderGeometry(.0017,.0017,.0004,6),clipG=new T.BoxGeometry(.018,.009,.042);
 /* a strap laid along a curve; u runs along it by arc length, v across, so the weave and the stitch rows follow the strap */
 const strapGeo=(curve,w,steps)=>{const sh=new T.Shape();sh.moveTo(-w,-.0012);sh.lineTo(w,-.0012);sh.lineTo(w,.0012);sh.lineTo(-w,.0012);sh.closePath();
  const g=new T.ExtrudeGeometry(sh,{steps,extrudePath:curve,bevelEnabled:false}),p=g.attributes.position,uv=g.attributes.uv,S=curve.getSpacedPoints(160),q=new T.Vector3(),L=curve.getLength();
  for(let i=0;i<uv.count;i++){q.fromBufferAttribute(p,i);let bi=0,bd=1e9;for(let k=0;k<S.length;k++){const d=S[k].distanceToSquared(q);if(d<bd){bd=d;bi=k}}const o=q.clone().sub(S[bi]);uv.setXY(i,bi/160*L/.11,.5+Math.sign(o.z||1)*Math.min(w,o.length())/(2*w))}g.computeVertexNormals();return g};
 /* a loose strap end as a ribbon: its face kept toward the room, turning over a little along its length as webbing does when it floats */
 const ribbon=(pts,w,tw)=>{const c=new T.CatmullRomCurve3(pts),N=40,P=[],U=[],I=[],up=new T.Vector3(),tg=new T.Vector3(),sd=new T.Vector3(),L=c.getLength();
  for(let i=0;i<=N;i++){const t=i/N,p=c.getPointAt(t);tg.copy(c.getTangentAt(t));up.set(0,1,0).addScaledVector(tg,-tg.y).normalize().applyAxisAngle(tg,tw*t);sd.crossVectors(tg,up).normalize().multiplyScalar(w);
   P.push(p.x-sd.x,p.y-sd.y,p.z-sd.z,p.x+sd.x,p.y+sd.y,p.z+sd.z);U.push(t*L/.11,0,t*L/.11,1);if(i<N){const a=2*i;I.push(a,a+1,a+2,a+1,a+3,a+2)}}
  const g=new T.BufferGeometry();g.setAttribute('position',new T.Float32BufferAttribute(P,3));g.setAttribute('uv',new T.Float32BufferAttribute(U,2));g.setIndex(I);g.computeVertexNormals();return g};
 const plateM=new T.MeshStandardMaterial({map:tx(anod,1,1,1),roughness:.42,metalness:.5}),blueM=new T.MeshStandardMaterial({color:0x264a86,roughness:.42,metalness:.5}),steelM=new T.MeshStandardMaterial({color:0x8d96a0,roughness:.4,metalness:.75});
 const trackM=new T.MeshStandardMaterial({map:tx(track,20,1,1),roughness:.5,metalness:.65}),seamM=new T.MeshBasicMaterial({color:0x07090c}),blobM=new T.MeshBasicMaterial({map:new T.CanvasTexture(blob),transparent:true,depthWrite:false});
 const G=new T.Group();cabin.add(G);
 const Y=CY0,lin2=(tab,s)=>{for(let i=1;i<tab.length;i++)if(s<=tab[i][0]){const[a,b]=[tab[i-1],tab[i]],k=(s-a[0])/(b[0]-a[0]);return a[1]+(b[1]-a[1])*k}return tab[tab.length-1][1]};
 /* foot: a sphere with its poles at heel and toe (so the knit runs round the foot like a real tube sock), pulled into shape; right foot, big toe toward -x */
 const footGeo=()=>{const g=new T.SphereGeometry(1,56,40,Math.PI/2);g.rotateX(Math.PI/2);const p=g.attributes.position,c=[];const HW=[[0,.047],[.2,.042],[.5,.041],[.7,.054],[.85,.063],[1,.066]],HV=[[0,.12],[.1,.117],[.25,.1],[.42,.086],[.6,.066],[.72,.056],[.86,.05],[1,.046]];
  for(let i=0;i<p.count;i++){const x=p.getX(i),y=p.getY(i),z=p.getZ(i),s=(1-z)/2;let X=x*lin2(HW,s),Yv=y>0?y*lin2(HV,s):y*.016,Z=z*.13;
   X-=.011*Math.max(0,(s-.55)/.45)**1.5;                                   // toes lean toward the big toe
   if(y>0&&s>.84)Yv+=.0018*Math.cos((x+.3)*9)*Math.min(1,(s-.84)/.08);       // toes show through the knit
   if(y>-.2&&Math.abs(s-.885)<.012)Yv+=.0011*(1-Math.abs(s-.885)/.012);     // the toe seam, a little ridge across
   if(y>.2&&s>.18&&s<.34)Yv+=.0014*Math.sin(s*190)*Math.max(0,y);          // the sock bunches where the ankle bends
   p.setXYZ(i,X,Yv+.016,Z);
   const cap=s>.83||s<.16?.6:1,stretch=(y>.55&&s>.3&&s<.62)?1.1:1,worn=(s>.8&&x<-.3&&y>.3)?1.14:1,seam=Math.abs(s-.885)<.006?.72:1;const k=cap*stretch*worn*seam;c.push(k,k,k)}
  g.setAttribute('color',new T.Float32BufferAttribute(c,3));g.computeVertexNormals();return g};
 const FG=footGeo();
 /* a limb segment as a lathe along +y. fold(y,a) pushes the cloth in and out; valleys get darker vertex colour, ridges lighter, as cloth does under one lamp */
 const seg=(prof,fold,rs=64,dk=7)=>{const pts=[];for(let i=0;i<prof.length-1;i++){const[a,b]=[prof[i],prof[i+1]],n=Math.max(1,Math.round((b[0]-a[0])/.004));for(let j=0;j<n;j++){const k=j/n;pts.push(new T.Vector2(a[1]+(b[1]-a[1])*k,a[0]+(b[0]-a[0])*k))}}pts.push(new T.Vector2(prof[prof.length-1][1],prof[prof.length-1][0]));
  const g=new T.LatheGeometry(pts,rs),p=g.attributes.position,c=[];for(let i=0;i<p.count;i++){const x=p.getX(i),y=p.getY(i),z=p.getZ(i),a=Math.atan2(x,z),f=fold(y,a),k=1+f;p.setX(i,x*k);p.setZ(i,z*k);const m=(fold(y-.01,a)+fold(y+.01,a)+fold(y,a-.16)+fold(y,a+.16))/4,v=Math.max(.6,Math.min(1.14,1+(f-m)*dk*1.6+f*1.2));c.push(v,v,v)}
  g.setAttribute('color',new T.Float32BufferAttribute(c,3));g.computeVertexNormals();return g};
 const L1=.44,L2=.45,hemY=.085,gs=(y,c,w)=>Math.exp(-(((y-c)/w)**2)),da=(a,c)=>((a-c)%(2*Math.PI)+3*Math.PI)%(2*Math.PI)-Math.PI,fr=(a,w)=>gs(da(a,Math.PI),0,w);
 /* lathe angle a: 0 faces back (+z), pi faces the console. Seams sit at the sides (a = +-pi/2) */
 const seamR=a=>.012*(gs(Math.abs(a),Math.PI/2,.05)),lump=(y,a)=>.012*Math.sin(a*2+y*7)+.008*Math.sin(a*5-y*11);
 const thighG=seg([[-.03,.066],[.06,.071],[.2,.079],[.33,.087],[L1+.05,.094]],(y,a)=>{let f=lump(y,a)+seamR(a);
  /* pull folds fanning up the front of the thigh from the bent knee */
  for(const[c,o]of[[.1,-.5],[.15,.3],[.21,-.1]])f+=.045*gs(y-.25*da(a,Math.PI+o),c,.012)*fr(a-o*.2,1.1);
  /* the knee bags out a little in front */
  f+=.04*gs(y,0,.06)*fr(a,.9);return f});
 const shinG=seg([[hemY,.066],[hemY+.022,.065],[.15,.064],[.25,.065],[.35,.067],[L2+.03,.066]],(y,a)=>{let f=lump(y,a)+seamR(a);
  /* folds stacked over the ankle where the leg rides up: tilted rings, each one a little off round */
  for(const[c,t,ph,w]of[[.118,.012,.4,.008],[.148,.016,2.1,.009],[.183,.013,4.0,.01],[.222,.01,5.2,.011]])f+=.16*gs(y,c+t*Math.sin(a+ph),w*.85)*(.55+.45*Math.sin(a*2+ph));
  /* two long twisting folds down the shin from the knee */
  for(const o of[0,2.6])f+=.04*fr(a+o-(y-.25)*7,.22)*gs(y,.33,.08);
  /* hem: the turned edge is a touch thicker */
  f+=.03*gs(y,hemY+.004,.006);
  f+=.035*gs(y,L2,.05)*fr(a,.9);return f});
 const cuffG=seg([[-.04,.039],[0,.041],[.05,.043],[.1,.045],[hemY+.035,.046]],(y,a)=>.024*gs(y,.012+.004*Math.sin(a*2),.006)+.018*gs(y,.032+.004*Math.sin(a*2+1),.006),48,4);
 const kneeG=new T.SphereGeometry(.064,32,20);{const c=[];for(let i=0;i<kneeG.attributes.position.count;i++)c.push(1,1,1);kneeG.setAttribute('color',new T.Float32BufferAttribute(c,3))}
 const legs=[-1,1].map(side=>{const piv=new T.Group(),foot=new T.Mesh(FG,sockM),fz=new T.Mesh(FG,fuzzM);foot.scale.x=side>0?1:-1;foot.position.set(0,0,.058);fz.scale.set(foot.scale.x*1.035,1.04,1.02);fz.position.copy(foot.position);piv.add(foot,fz);
  piv.position.set(side*.17,Y+.007,-.54);piv.userData.yaw=-side*.14;G.add(piv);
  const thigh=new T.Mesh(thighG,pantM),shin=new T.Mesh(shinG,pantM),cuff=new T.Mesh(cuffG,cuffM),knee=new T.Mesh(kneeG,pantM);G.add(thigh,shin,cuff,knee);
  /* foot restraint as in NASA photo iss061e026260: a blue moulded cradle with raised sides clamped to the handrail, a grey webbing loop over the forefoot
     anchored in black clips on the side walls, a black cam buckle on the outer side and the loose tail of the strap floating up out of it */
  const st=new T.Group();st.position.set(side*.17,Y,-.54);G.add(st);
  const W=.068,Ft=.095,Bk=-.062,t=.013,r=.03,PI=Math.PI;
  const base=new T.Shape();base.moveTo(-W,Bk);base.lineTo(-W,Ft-r);base.absarc(-W+r,Ft-r,r,PI,PI/2,true);base.lineTo(W-r,Ft);base.absarc(W-r,Ft-r,r,PI/2,0,true);base.lineTo(W,Bk);base.closePath();
  const rim=new T.Shape();rim.moveTo(-W,Bk);rim.lineTo(-W,Ft-r);rim.absarc(-W+r,Ft-r,r,PI,PI/2,true);rim.lineTo(W-r,Ft);rim.absarc(W-r,Ft-r,r,PI/2,0,true);rim.lineTo(W,Bk);rim.lineTo(W-t,Bk);rim.lineTo(W-t,Ft-r);rim.absarc(W-r,Ft-r,r-t,0,PI/2,false);rim.lineTo(-W+r,Ft-t);rim.absarc(-W+r,Ft-r,r-t,PI/2,PI,false);rim.lineTo(-W+t,Bk);rim.closePath();
  const ex=(sh,d,b)=>{const g=new T.ExtrudeGeometry(sh,{depth:d,bevelEnabled:true,bevelThickness:b,bevelSize:b,bevelSegments:3,curveSegments:12});g.rotateX(-PI/2);return g};
  const cb=new T.Mesh(ex(base,.004,.0015),cradleM);cb.position.y=.0015;st.add(cb);
  const cr=new T.Mesh(ex(rim,.018,.003),cradleM);cr.position.y=.006;st.add(cr);
  {const ao=new T.Mesh(new T.PlaneGeometry(2*(W-t),Ft-t-Bk),aoM);ao.rotation.x=-PI/2;ao.position.set(0,.0073,-(Ft-t+Bk)/2);st.add(ao);const fs=new T.Mesh(new T.PlaneGeometry(.1,.25),blobM);fs.rotation.x=-PI/2;fs.rotation.z=side*.14;fs.position.set(-side*.004,.0075,.05);st.add(fs)}
  /* socket-head screws on the rim tops, a black hex in each */
  for(const[x,z]of[[-.03,-.0885],[.03,-.0885],[-(W-t/2),.04],[W-t/2,.04]]){const h=new T.Mesh(screwG,steelM),k=new T.Mesh(hexG,blackM);h.position.set(x,.0275,z);k.position.set(x,.0283,z);st.add(h,k)}
  /* clamp block round the handrail under the front of the cradle, with its printed label */
  const cl=new T.Mesh(new T.BoxGeometry(.07,.05,.046),[clampM,clampM,labelM,clampM,clampM,clampM]);cl.position.set(0,.025,-.12);st.add(cl);
  /* the loop: tilted a little across the foot, sagging where it bears on the instep */
  const ap=[[-.064,.027],[-.062,.05],[-.048,.072],[-.024,.081],[0,.083],[.024,.081],[.048,.072],[.062,.05],[.064,.027]];
  /* the loop hangs from the two side clips, so when the heel comes up and the foot tips forward the webbing swings forward with the instep and rides up a touch instead of the foot pushing through it */
  const lg=new T.Group(),li=new T.Group();lg.position.y=.03;li.position.y=-.03;lg.add(li);st.add(lg);
  const arch=new T.CatmullRomCurve3(ap.map(([x,y])=>new T.Vector3(x,y,0))),loop=new T.Mesh(strapGeo(arch,.017,64),strapM);loop.rotation.y=side*.1;li.add(loop);
  for(const e of[-1,1]){const c=new T.Mesh(clipG,blackM);c.position.set(e*.0645,.03,0);c.rotation.y=side*.1;st.add(c)}
  /* cam buckle on the outer leg of the loop, the free end coming out of it */
  const bt=side>0?.8:.2,bp=arch.getPointAt(bt),btg=arch.getTangentAt(bt),bk=new T.Group();bk.position.copy(bp);bk.quaternion.setFromUnitVectors(new T.Vector3(0,1,0),btg);
  const bf=new T.Mesh(new T.BoxGeometry(.009,.03,.044),blackM),bc=new T.Mesh(new T.BoxGeometry(.004,.012,.038),buckleM);bf.position.x=side*.004;bc.position.set(side*.009,.004,0);bk.add(bf,bc);
  const bw=new T.Group();bw.rotation.y=side*.1;bw.add(bk);li.add(bw);
  const tp=[[0,0,0],[.014,.006,.006],[.032,.012,.016],[.05,.02,.03],[.064,.03,.048],[.074,.042,.066]].map(([x,y,z])=>new T.Vector3(bp.x+side*(.01+x),bp.y+.004+y,z));
  const tl=new T.Mesh(ribbon(tp,.0135,side*.9),strapM);tl.rotation.y=side*.1;li.add(tl);
  const sh2=new T.Mesh(new T.PlaneGeometry(.15,.34),blobM);sh2.rotation.x=-Math.PI/2;sh2.rotation.z=-piv.userData.yaw;sh2.position.set(side*.17+.02,Y+.002,-.43);G.add(sh2);
  return{side,piv,lg,thigh,shin,cuff,knee,hip:new T.Vector3(side*.1,Y+.86,0),A:new T.Vector3(),K:new T.Vector3()}});
 /* the handrail the plates clamp to, standoffs, a seat track, floor seams with fasteners: all in perspective because they are in the room */
 {const r=new T.Mesh(new T.CylinderGeometry(.016,.016,1.0,14),blueM);r.rotation.z=Math.PI/2;r.position.set(0,Y+.025,-.66);G.add(r);for(const x of[-.5,.5]){const so=new T.Mesh(new T.BoxGeometry(.04,.034,.05),steelM);so.position.set(x,Y+.017,-.66);G.add(so)}
  const tr=new T.Mesh(new T.BoxGeometry(2.3,.006,.03),trackM);tr.position.set(0,Y+.003,-.34);cabin.add(tr);
  for(const x of[-1.65,-.62,.62,1.65]){const sm=new T.Mesh(new T.BoxGeometry(.004,.002,2.9),seamM);sm.position.set(x,Y+.001,.75);cabin.add(sm)}
  for(const z of[-.3,1.1]){const sm=new T.Mesh(new T.BoxGeometry(5.1,.002,.006),seamM);sm.position.set(0,Y+.001,z);cabin.add(sm)}
  const fg=new T.CylinderGeometry(.006,.006,.003,10),fm=new T.MeshStandardMaterial({color:0x3a4048,roughness:.8,metalness:.2});for(const x of[-1.6,-.67,.67,1.6])for(const z of[-.36,-.24,1.04,1.16]){const f=new T.Mesh(fg,fm);f.position.set(x,Y+.002,z);cabin.add(f)}}
 /* true size from where your eyes are: this camera sits about 2.0 m from the feet, but in the neutral body posture a person's eyes are about 1.45 m from their own feet,
    so the body and its restraints are scaled 1.35x about the floor at the console base. On screen that is exactly how big your feet look from your own eyes; the room's floor stays as it is */
 {const k=1.35;G.scale.setScalar(k);G.position.set(0,Y*(1-k),-.6*(1-k))}
 /* a ceiling lamp up and to the left lights the floor at your feet */
 {const sl=new T.SpotLight(0xe8eef6,1.15,6,.42,.7,1.4);sl.position.set(-1.05,CY1-.3,.15);sl.target.position.set(.05,Y,-.5);cabin.add(sl,sl.target)}
 const up=new T.Vector3(0,1,0),d=new T.Vector3(),n=new T.Vector3(),pv=new T.Vector3(),pole=new T.Vector3();
 const aim=(m,P,Q)=>{m.position.copy(P);d.subVectors(Q,P).normalize();m.quaternion.setFromUnitVectors(up,d)};
 const ANK=new T.Vector3(0,.075,.13);
 const bump=(t,P,o,w)=>{const ph=((t+o)%P+P)%P;return ph<w?Math.sin(Math.PI*ph/w)**2:0};
 const upd=t=>{const sway=RM?0:.012*Math.sin(t*.37);
  for(const L of legs){const sg=L.side,lift=RM?0:.17*bump(t,sg<0?7.3:9.7,sg<0?2.2:6.1,1.5),twist=RM?0:.13*bump(t,sg<0?11.9:8.3,sg<0?7.4:1.3,1.3)*(sg<0?1:-1);
   L.piv.rotation.set(-lift,L.piv.userData.yaw+twist,0,'YXZ');L.lg.rotation.x=-lift*1.45;L.lg.position.y=.03+.012*lift;L.piv.updateMatrix();L.A.copy(ANK).applyMatrix4(L.piv.matrix);
   const H=pv.copy(L.hip);H.x+=sway;const dd=Math.min(H.distanceTo(L.A),(L1+L2)*.998);n.subVectors(L.A,H).normalize();
   const ka=RM?0:.2*Math.sin(t*.53+sg*1.9)+.09*Math.sin(t*1.21+sg);pole.set(sg*.42,.12,-1).normalize().applyAxisAngle(n,ka);pole.addScaledVector(n,-pole.dot(n)).normalize();
   const a=(L1*L1-L2*L2+dd*dd)/(2*dd),h=Math.sqrt(Math.max(0,L1*L1-a*a));L.K.copy(H).addScaledVector(n,a).addScaledVector(pole,h);
   aim(L.thigh,L.K,H);aim(L.shin,L.A,L.K);aim(L.cuff,L.A,L.K);L.knee.position.copy(L.K)}};
 upd(0);return{upd,G}})();
cabin.add(new T.AmbientLight(0x9fb2c8,.1));cabin.add(new T.HemisphereLight(0xb8c8dc,0x06090e,.22));
for(const x of[-1.1,1.1]){const p=new T.PointLight(0xe6eef8,.6,7,2);p.position.set(x,CY1-.25,MZ);cabin.add(p)}
{const dl=new T.DirectionalLight(0x86b4ff,.45);dl.position.set(0,.4,-3);dl.target.position.set(0,0,0);cabin.add(dl);cabin.add(dl.target)}
/* access terminal on the back wall: a bezel behind the screen */
const BZ=CZ1-.06;
{const bz=new T.Mesh(new T.BoxGeometry(2.08,1.32,.05),darkM);bz.position.set(0,.1,CZ1-.03);cabin.add(bz);for(const y of[.1+.68,.1-.68]){const r=new T.Mesh(new T.BoxGeometry(2.14,.03,.07),frameM);r.position.set(0,y,CZ1-.04);cabin.add(r)}}
/* walls: placed in the cabin in 3D, then laid flat at the same place once the camera arrives, so text is sharp and panels scroll */
const css=new T.CSS3DRenderer();$('#css3d').append(css.domElement);const CAM_EL=css.domElement.firstChild;
const WALL={board:{el:$('#wBoard'),pos:new T.Vector3(CW-.04,.1,.15),rot:[0,-Math.PI/2,0],w:3.4,h:2.6,dmax:4.8},
 console:{el:$('#wCons'),pos:CON_P,rot:[CON_R,0,0],w:2.4,h:1.38,dmax:3.3},
 shelf:{el:$('#wShelf'),pos:new T.Vector3(-CW+.04,.1,.15),rot:[0,Math.PI/2,0],w:3.4,h:2.6,dmax:4.8},};
for(const k in WALL){const A=WALL[k],e=new T.Euler(...A.rot);A.n=new T.Vector3(0,0,1).applyEuler(e);A.up=new T.Vector3(0,1,0).applyEuler(e);A.rt=A.up.clone().cross(A.n)}
const VIEWS=['window','board','console','shelf','access'];let under='window';
let objs={},mob=null,flatK=null,railR=98;
const tabsH=()=>innerWidth<900?($('#tabs').offsetHeight||66):0;
const floorB=()=>Math.round(clamp(innerHeight*.11,84,132));
const fitRect=k=>{const W=innerWidth,H=innerHeight;return mob?{l:12,t:topB+8,r:W-12,b:H-tabsH()-8}:{l:railR+16,t:topB+12,r:W-24,b:H-16-(k==='console'?floorB():0)}};
const layout=()=>{mob=innerWidth<900;const R=fitRect(),rw=R.r-R.l,rh=R.b-R.t;
 for(const k in WALL){const A=WALL[k],el=A.el;let px,ph;
  if(mob){px=Math.round(Math.min(rw,600));ph=Math.round(Math.max(260,rh));el.classList.add('m');A.mw=Math.min(A.w,A.h*px/ph)}
  else{el.classList.remove('m');{px=clamp(Math.round(rw),960,1320);ph=k==='board'?clamp(Math.round(rh),600,Math.min(800,Math.round(px*.74))):k==='console'?clamp(Math.round(rh),520,Math.round(px*.575)):0}A.mw=A.w}
  el.style.width=px+'px';el.style.height=ph?ph+'px':'';A.px=px;el.classList.toggle('short',k==='console'&&!mob&&ph<700);
  if(!objs[k]){const o=new T.CSS3DObject(el);o.position.copy(A.pos);o.rotation.set(...A.rot);el.classList.add('wall');sc.add(o);objs[k]=o}
  A.ph=0;objs[k].scale.setScalar(A.mw/px)}};
/* a panel shows in 3D whenever any part of it is on screen. The outline is clipped where it passes behind the eye (as the browser does when it draws it), so a side wall half behind you during a turn still shows */
const WV=[0,1,2,3].map(()=>new T.Vector3()),WP=new T.Vector3(),WC=[[-1,1],[1,1],[1,-1],[-1,-1]];
const wallVis=()=>{for(const k in objs){const o=objs[k],el=o.element;if(!o.parent)continue;const A=WALL[k];if(!A.ph)A.ph=el.offsetHeight;const w=A.px/2,h=A.ph/2,N=-.05;
  for(let i=0;i<4;i++)WV[i].set(WC[i][0]*w,WC[i][1]*h,0).applyMatrix4(o.matrixWorld).applyMatrix4(cam.matrixWorldInverse);
  let x0=9,x1=-9,y0=9,y1=-9,n=0;const add=(x,y,z)=>{WP.set(x,y,z).applyMatrix4(cam.projectionMatrix);x0=Math.min(x0,WP.x);x1=Math.max(x1,WP.x);y0=Math.min(y0,WP.y);y1=Math.max(y1,WP.y);n++};
  for(let i=0;i<4;i++){const a=WV[i],b=WV[(i+1)%4];if(a.z<=N)add(a.x,a.y,a.z);if((a.z<=N)!==(b.z<=N)){const t=(N-a.z)/(b.z-a.z);add(a.x+(b.x-a.x)*t,a.y+(b.y-a.y)*t,N)}}
  const ok=n>0&&x1>-1&&x0<1&&y1>-1&&y0<1;if(ok!==!!el._iv){el._iv=ok;el.classList.toggle('idle',ok)}}};
const keepScroll=el=>[el,...el.querySelectorAll('.pb,.tmain')].map(e=>[e,e.scrollTop]);
const settle=()=>{if(mode!=='cabin'||view==='window'||tw||flatK)return;const k=view,o=objs[k];if(!o||!o.parent)return;const el=WALL[k].el,w=el.offsetWidth,h=el.offsetHeight;
 applyCam();sc.updateMatrixWorld(true);cam.updateMatrixWorld(true);let x0=1e9,y0=1e9,x1=-1e9;
 for(const[cx,cy]of[[-w/2,h/2],[w/2,h/2],[-w/2,-h/2],[w/2,-h/2]]){tmp.set(cx,cy,0).applyMatrix4(o.matrixWorld).project(cam);const X=(tmp.x+1)/2*innerWidth,Yv=(1-tmp.y)/2*innerHeight;x0=Math.min(x0,X);x1=Math.max(x1,X);y0=Math.min(y0,Yv)}
 const sx=(x1-x0)/w,ks=keepScroll(el);el._t3=el.style.transform;sc.remove(o);el.style.transformOrigin='0 0';el.style.left='0';el.style.top='0';el.style.transform=`translate(${x0.toFixed(2)}px,${y0.toFixed(2)}px) scale(${sx.toFixed(4)})`;$('#flat').append(el);ks.forEach(([e,s])=>e.scrollTop=s);flatK=k};
const unsettle=()=>{if(!flatK)return;const k=flatK,o=objs[k],el=WALL[k].el,ks=keepScroll(el);flatK=null;el.style.transform=el._t3||'';el.style.transformOrigin='';el.style.left='';el.style.top='';sc.add(o);CAM_EL.append(el);ks.forEach(([e,s])=>e.scrollTop=s)};

/* camera: poses carry position, rotation, view offset and field of view, so every move can be eased */
const vo={x:0,y:0};let camFov=40,tw=null,seq=[],seqEnd=null,mode='';
const EZ={o:f=>1-Math.pow(1-f,3),io:f=>f<.5?4*f*f*f:1-Math.pow(-2*f+2,3)/2};
const nx=()=>{const n=seq.shift();if(!n){tw=null;if(seqEnd){const e=seqEnd;seqEnd=null;e()}return}if(n.cb)n.cb();tw={f:{p:cam.position.clone(),q:cam.quaternion.clone(),ox:vo.x,oy:vo.y,fov:camFov},to:n,t:0}};
const run=(list,end)=>{seq=list.slice();seqEnd=end||null;nx()};
const snap=P=>{tw=null;seq=[];seqEnd=null;cam.position.copy(P.p);cam.quaternion.copy(P.q);vo.x=P.ox;vo.y=P.oy;camFov=P.fov};
const applyCam=()=>{cam.fov=camFov;if(Math.abs(vo.x)<.5&&Math.abs(vo.y)<.5)cam.clearViewOffset();else cam.setViewOffset(innerWidth,innerHeight,vo.x,vo.y,innerWidth,innerHeight);cam.updateProjectionMatrix()};
const cabFov=()=>innerWidth/innerHeight<.8?70:52;
/* eyes on the window: the glass fills most of the screen. On a tall phone the glass would only span the width and leave
   two bands of wall above and below, so the eye moves up to the glass instead: it fills 70% of the height and the side pillars slip off screen */
const winD=()=>{const asp=innerWidth/innerHeight,f=Math.tan(cabFov()*Math.PI/360),a=RW*Math.cos(Math.PI/8),fit=.95;return Math.min(Math.max(a/(f*fit),a/(f*asp*fit)),a/(f*.7))};
const winPose=()=>({p:new T.Vector3(0,WY,CZ0+winD()),q:IDQ,ox:0,oy:0,fov:cabFov()});
/* the earth's distance sets its size in the glass: on wide screens a fixed gap, on tall ones as wide as the screen but inside the glass */
const ecZ=()=>{const asp=innerWidth/innerHeight;if(asp>=.9)return CZ0-5.5;const f=Math.tan(cabFov()*Math.PI/360),d=winD(),a=RW*Math.cos(Math.PI/8),t=Math.min(asp*.98,.86*a/(d*f));return CZ0+d-ER/Math.sin(Math.atan(t*f))};
/* one step back from the window: the cabin comes into view */
const midPose=()=>{const w=winPose();return{p:new T.Vector3(0,WY-.05,Math.max(CZ1-.45,w.p.z+1.3)),q:IDQ,ox:0,oy:0,fov:w.fov}};
/* facing a wall: the panel fills the free area beside the menu, at the size it was designed for */
const viewPose=k=>{if(k==='window')return winPose();const A=WALL[k],W=innerWidth,H=innerHeight,asp=W/H,fv=cabFov(),f=Math.tan(fv*Math.PI/360),R=fitRect(k),Aw=A.mw,Ah=Aw*(A.el.offsetHeight||600)/A.px;
 let s=mob?A.px/Aw:Math.min((R.r-R.l)/Aw,(R.b-R.t)/Ah,A.px*1.4/Aw),d=W/(2*f*asp*s);if(d>A.dmax){d=A.dmax;s=W/(2*f*asp*d)}
 const t=A.pos.clone().addScaledVector(A.rt,-((R.l+R.r)/2-W/2)/s).addScaledVector(A.up,((R.t+R.b)/2-H/2)/s),p=t.clone().addScaledVector(A.n,d),m=new T.Matrix4().lookAt(p,t,Y);
 return{p,q:new T.Quaternion().setFromRotationMatrix(m),ox:0,oy:0,fov:fv}};

/* home: the globe's place, size and subject for each step */
const steps=$$('.st'),NS=steps.length;let hp=0,act=-1,stepR=[],hudR=[],topB=64,SLOT=null;
const homeStates=(W,H)=>{const land=H<560&&W>H&&W>=500,s5=f0=>SLOT?{cx:SLOT.cx,cy:SLOT.cy,r:SLOT.r*.97,f:KY,k:.8}:f0;
 if(land){const r0=.36*H;return[{cx:.75,cy:.52,r:r0,f:null},{cx:.75,cy:.52,r:r0*1.12,f:KY,k:.9},{cx:.75,cy:.55,r:.95*H,f:KY,k:1},{cx:.75,cy:.52,r:r0,f:'tour',k:.85},{cx:.75,cy:.52,r:r0,f:[42,44],k:.9},s5({cx:.66,cy:.5,r:40,f:KY,k:.8}),{cx:.75,cy:.52,r:r0,f:null,dim:.6}]}
 if(W<900){const sh=H<700,tab=W>=600,r0=Math.min(.4*W,(sh?.17:tab?.24:.2)*H),cy=sh?.23:tab?.3:.27;return[{cx:.5,cy,r:r0,f:null},{cx:.5,cy,r:r0*1.12,f:KY,k:.9},{cx:.5,cy:sh?.24:.3,r:Math.min(1.2*W,(sh?.38:.48)*H),f:KY,k:1},{cx:.5,cy,r:r0,f:'tour',k:.85},{cx:.5,cy,r:r0*1.05,f:[42,44],k:.9},s5({cx:.5,cy:.22,r:Math.min(46,.12*W),f:KY,k:.8}),{cx:.5,cy:.28,r:r0,f:null,dim:.5}]}
 const r0=Math.min(.4*H,.27*W),r1=Math.min(.44*H,.29*W),r2=Math.min(.62*H,.42*W),tr=Math.max(40,.07*W)+Math.min(390,.29*W);return[{cx:.63,cy:.53,r:r0,f:null},{cx:.36,cy:.52,r:r1,f:KY,k:.9},{cx:(tr+28+r2)/W,cy:.52,r:r2,f:KY,k:1},{cx:.37,cy:.52,r:r0,f:'tour',k:.85},{cx:.63,cy:.52,r:r1,f:[42,44],k:.9},s5({cx:.27,cy:.5,r:76,f:KY,k:.8}),{cx:.5,cy:.52,r:Math.min(.46*H,.3*W),f:null,dim:.3}]};
const homeTarget=(W,H)=>{const A=homeStates(W,H),sp=hp*(NS-1),k0=Math.min(NS-2,Math.floor(sp)),f=smooth(clamp((sp-k0-.2)/.6)),a=A[k0],b=A[k0+1];return{cx:lerp(a.cx,b.cx,f),cy:lerp(a.cy,b.cy,f),r:Math.exp(lerp(Math.log(a.r),Math.log(b.r),f)),dim:lerp(a.dim||1,b.dim||1,f)}};
const homePose=st=>{const W=innerWidth,H=innerHeight,tf=Math.tan(20*Math.PI/180),d=ER/Math.sin(Math.atan(st.r/(H/2)*tf)),E=earthG.position;return{p:new T.Vector3(E.x,E.y,E.z+d),q:IDQ,ox:W/2-st.cx*W,oy:H/2-st.cy*H,fov:40}};
/* step 5: a laptop and a phone; the real globe lands in the laptop's widget */
const placeDevs=()=>{const el=$('#wf');if(mode!=='home'||getComputedStyle(el).display==='none')return;const W=innerWidth,H=innerHeight,land=H<560&&W>H&&W>=500,nar=W<900&&!land,st=steps[5];
 let L,Tp,R,B;if(land){L=16+st.offsetWidth+20;R=W-16;Tp=topB+6;B=H-10}else if(nar){L=16;R=W-16;Tp=topB+10;B=H-24-st.offsetHeight-14}else{L=Math.max(40,.07*W);R=W-Math.max(40,.07*W)-st.offsetWidth-40;Tp=topB+20;B=H-30}
 el.className=nar?'n':'w';const bw=nar?29:50,bh=nar?38.3:38,fs=clamp(Math.min((R-L)/bw,(B-Tp)/bh),4,16);
 el.style.fontSize=fs.toFixed(2)+'px';el.style.left=(L+(R-L-bw*fs)/2).toFixed(1)+'px';el.style.top=(Tp+(B-Tp-bh*fs)/2).toFixed(1)+'px';
 const g=el.querySelector('.gslot').getBoundingClientRect();SLOT=g.width?{cx:(g.left+g.width/2)/W,cy:(g.top+g.height/2)/H,r:g.width/2}:null};

/* earth rotation and focus */
let ry=-1.2,ty=ry,rx=0,tx=0,drag=null,moved=0,idle=0;
const focusLL=(lat,lon,k=.8)=>{const p=v3(lat,lon,1);let t=-Math.atan2(p.x,p.z);while(t-ty>Math.PI)t-=2*Math.PI;while(t-ty<-Math.PI)t+=2*Math.PI;ty=t;tx=lat*Math.PI/180*k-.38;idle=-9};
const focus=(i,k)=>focusLL(S[i].lat,S[i].lon,k);
focusLL(36,38,.6);ry=ty;rx=tx;idle=0;
const canDrag=()=>mode==='cabin'?view==='window'&&!tw&&!paperOn:(act===0||act===6);
/* zoom at the window: binoculars, 1x to 3x, by wheel, trackpad or two-finger pinch, double tap, the +/- pill or the + - 0 keys */
let wz=1,wzT=1,pinch=null,tap0={t:0,x:0,y:0};const pts=new Map();
const canZoom=()=>mode==='cabin'&&view==='window'&&!paperOn;
const drawZ=()=>{$('#zoomV').textContent=wzT.toFixed(1)+'×';$('#zoomC [data-z="1"]').disabled=wzT>2.99;$('#zoomC [data-z="-1"]').disabled=wzT<1.01};
const setZ=z=>{wzT=clamp(z,1,3);drawZ()};
$('#zoomC').addEventListener('click',e=>{const b=e.target.closest('[data-z]');if(b&&canZoom())setZ(Math.round((wzT+(+b.dataset.z)*.5)*2)/2)});
addEventListener('wheel',e=>{if(!canZoom()||!(e.target===cv||e.target.closest('#labels')))return;e.preventDefault();setZ(wzT*Math.exp(-e.deltaY*(e.ctrlKey?.01:.0015)))},{passive:false});
cv.addEventListener('pointerdown',e=>{moved=0;if(e.pointerType!=='mouse')pts.set(e.pointerId,{x:e.clientX,y:e.clientY});
 if(pts.size===2&&canZoom()){const[a,b]=[...pts.values()];pinch={d:Math.hypot(a.x-b.x,a.y-b.y)||1,z:wzT};drag=null;moved=99;return}
 if(!canDrag())return;drag={x:e.clientX,y:e.clientY,ry:ty,rx:tx,id:e.pointerId};moved=0});
addEventListener('pointermove',e=>{if(pts.has(e.pointerId)){pts.set(e.pointerId,{x:e.clientX,y:e.clientY});if(pinch&&pts.size>1){const[a,b]=[...pts.values()];setZ(pinch.z*Math.hypot(a.x-b.x,a.y-b.y)/pinch.d);moved=99;return}}
 if(!drag)return;const dx=e.clientX-drag.x,dy=e.clientY-drag.y,zk=mode==='cabin'?wz:1;moved=Math.max(moved,Math.abs(dx)+Math.abs(dy));if(e.pointerType==='touch'&&mode==='home'&&Math.abs(dy)>Math.abs(dx))return;ty=drag.ry+dx*.006/zk;tx=Math.max(-1,Math.min(.9,drag.rx+dy*.004/zk));idle=0});
const ptEnd=e=>{pts.delete(e.pointerId);if(pts.size<2)pinch=null};addEventListener('pointercancel',e=>{ptEnd(e);drag=null});
const ray=new T.Raycaster(),mv=new T.Vector2();
addEventListener('pointerup',e=>{ptEnd(e);drag=null;if(moved>6||e.target!==cv)return;if(mode==='cabin'&&view!=='window')return;mv.set(e.clientX/innerWidth*2-1,-e.clientY/innerHeight*2+1);ray.setFromCamera(mv,cam);const hw=warOn&&WG.visible?ray.intersectObjects(WHIT.filter(o=>o.parent.visible))[0]:null;if(hw){openEv(hw.object.userData.w);return}const h=ray.intersectObjects(hits.filter(o=>pins[o.userData.i].g.visible))[0];if(h){openCard(h.object.userData.i);return}
 if(canZoom()){const now=performance.now();if(now-tap0.t<330&&Math.hypot(e.clientX-tap0.x,e.clientY-tap0.y)<30){setZ(wzT>1.4?1:2);tap0.t=0}else tap0={t:now,x:e.clientX,y:e.clientY}}});
$('#labels').addEventListener('click',e=>{const b=e.target.closest('.lb');if(b)openCard(+b.dataset.i)});

let evI=-1,warOn=false;
/* issue card */
let cardI=-1,cardR=null;
const GR={A:1,B:.62,C:.36,D:.18};
const mixBar=s=>{const c={};s.outlets.forEach(o=>c[o.tier]=(c[o.tier]||0)+1);const k=Object.keys(GR).filter(g=>c[g]);return`<div class="mix"><div class="mixb" aria-hidden="true">${k.map(g=>`<i style="flex:${c[g]};background:rgba(233,238,245,${GR[g]})"></i>`).join('')}</div><div class="mixl"><span>Outlet grades, ${s.outlets.length} listed:</span>${k.map(g=>`<span><b>${g}</b> <span class="num">${c[g]}</span></span>`).join('')}<span>A is the highest. Political lean comes once we have lean ratings.</span></div></div>`};
const folBtn=cc=>fol.includes(cc)?`<button class="btn" data-unfollow="${cc}" aria-pressed="true">Following ${esc(NM[cc])}</button>`:`<button class="btn solid" data-follow="${cc}">Follow ${esc(NM[cc])}</button>`;
const openCard=i=>{evI=-1;closePaper();cardI=i;const s=S[i];if(mode==='cabin')focus(i);drawShare(s);
 $('#cardC').innerHTML=`<div class="pl">${esc(s.place)}, ${esc(s.region)}. ${esc(s.loc)}</div><h3 id="cardH">${esc(s.h)}</h3><p>${esc(s.why)}</p><div class="cmeta">${lab(s)}<span><span class="num">${s.n}</span> ${s.n===1?'outlet':'independent outlets'}${s.ver?'':s.need>0?', needs '+s.need+' more':''}</span>${dirTxt(s.dir)}</div><div class="sevl">${sevH(i)}<span>${esc(sevL(i))}</span><a href="#method">What this means</a></div>${s.fix?`<div class="fixn">${esc(s.fix)}</div>`:''}${mixBar(s)}<div class="outs">${s.outlets.slice(0,5).map(o=>`<a href="${esc(o.u)}" rel="noopener" target="_blank"><span>${esc(o.n)}</span><span class="num">${utc(o.t)}</span></a>`).join('')}</div>${s.n>5?`<details id="cDet" style="font-size:13px;color:var(--dim);margin-top:6px"><summary>Full details: all ${s.n} outlets, earliest first</summary><div class="outs">${s.outlets.slice(5).map(o=>`<a href="${esc(o.u)}" rel="noopener" target="_blank"><span>${esc(o.n)}</span><span class="num">${utc(o.t)}</span></a>`).join('')}${s.more?`<a><span>and ${s.more} more</span><span></span></a>`:''}</div></details>`:''}<div class="meta2">First report <span class="num">${utc(s.first)}</span>, latest <span class="num">${utc(s.t)}</span> (${agoTxt(s.t)} ago)</div><div class="acts" id="cActs">${folBtn(s.cc)}<button class="btn" data-share="${i}">Share</button></div><div class="acts2"><button class="tlink" data-fb="src">Add a source</button><button class="tlink" data-fb="bad">Report a mistake</button></div>`;
 $('#card').classList.add('on');placeCard()};
const closeCard=()=>{cardI=-1;evI=-1;$('#card').classList.remove('on')};
HK.openCard=openCard;HK.closeCard=closeCard;HK.refreshCard=()=>{if(cardI>=0)$('#cActs').firstElementChild.outerHTML=folBtn(S[cardI].cc)};
$('#cardX').onclick=closeCard;
$('#card').addEventListener('click',e=>{const f=e.target.closest('[data-follow]');if(f){follow(f.dataset.follow,f);return}
 const u=e.target.closest('[data-unfollow]');if(u){unfollow(u.dataset.unfollow);return}
 const sh=e.target.closest('[data-share]');if(sh){shareOpen(+sh.dataset.share);return}
 const fb=e.target.closest('[data-fb]');if(fb)fbOpen(fb.dataset.fb,cardI)});
const tmp=new T.Vector3(),cdir=new T.Vector3();
const placeCard=()=>{if(cardI<0||innerWidth<900||tw){cardR=null;return}const c=$('#card'),P=pins[cardI];tmp.copy(P.p).addScaledVector(P.nrm,P.h+.05).applyMatrix4(spin.matrixWorld).project(cam);let x=(tmp.x+1)/2*innerWidth+28,y=(1-tmp.y)/2*innerHeight-60;if(x+390>innerWidth)x=(tmp.x+1)/2*innerWidth-398;x=Math.max(mode==='cabin'?railR+12:20,Math.min(innerWidth-386,x));y=Math.max(70,Math.min(innerHeight-c.offsetHeight-(warOn?wPB():96),y));c.style.left=x+'px';c.style.top=y+'px';cardR={left:x,top:y,right:x+c.offsetWidth,bottom:y+c.offsetHeight}};

/* routing: from the window, a menu click first steps back from the glass, then turns to the wall */
const setView=k=>{if(k!=='window'&&view==='window'){wz=wzT=1;drawZ()}view=k;VIEWS.forEach(v=>document.body.classList.remove('v-'+v));document.body.classList.add('v-'+k);markKeys();for(const n in objs)objs[n].element.classList.toggle('on',n===(k==='access'?under:k));if(k==='board')$$('.key .bdg').forEach(b=>b.remove())};
const showAccess=()=>{if(view==='access')tabShow(true)};
const arrive=()=>{if(view==='access')focusAuth();if(pendingTour&&view==='window'){pendingTour=false;setTimeout(()=>{if(mode==='cabin')coGo(0)},450)}coPlace()};
const toHome=was=>{unsettle();closePaper();endTour();mode='home';document.body.className='home';closeCard();act=-1;onScroll();measure();const P=homePose(homeTarget(innerWidth,innerHeight));if(was==='cabin')run([{...P,dur:.3,e:EZ.io}],()=>{if(mode==='home')cabin.visible=false});else{cabin.visible=false;snap(P)}};
const route=()=>{let h=location.hash.slice(1)||'home';
 if(paperOn&&!['list','plans','method'].includes(h)){foldPaper(()=>{route();const k=HK.afterFold;HK.afterFold=null;if(k)k()});return}
 if(h==='plans'||h==='method'){if(mode)return;h='home'}
 if(h==='globe')h='window';
 let pap=false;if(h==='list'){pap=true;if(!paperOn){papFrom=mode==='cabin'&&view!=='access'?view:mode==='home'?'home':'window';papBack=!!lastHash&&lastHash!=='#list';$('#pBack').href='#'+papFrom;$('#pBackT').textContent=PBACK[papFrom]}h=mode==='cabin'&&view!=='access'?view:'window'}
 if(h==='signup'||h==='login'){authStart(h);h='access'}
 if(!VIEWS.includes(h)){const was=mode;if(was!=='home')toHome(was);if(h==='how')jumpHow();return}
 if(!pap)closePaper();
 const was=mode;let pv=view;if(h==='access'&&!(was==='cabin'&&pv==='access'))under=was==='cabin'&&VIEWS.includes(pv)?pv:'window';if(pv==='access'&&h!=='access'){tabShow(false);pv=under}unsettle();mode='cabin';document.body.className='cabin noscroll';cabin.visible=true;setView(h);if(h!=='window'||pap)closeCard();
 const fin=()=>{showAccess();settle();if(pap)openPaper();arrive()};
 const stp=(P,dur,e)=>({...P,dur,e});
 /* sign up and log in: the camera stays where it is and the tablet comes up into your hands */
 if(!was){snap(viewPose(h==='access'?under:h));fin()}
 else if(was==='home')run([stp(winPose(),.32,EZ.io)].concat(h==='window'||h==='access'?[]:[stp(midPose(),.26,EZ.io),stp(viewPose(h),.3,EZ.o)]),fin);
 else if(h==='access')fin();
 else if(pv===h&&!tw)fin();
 else if(h==='window')run([stp(midPose(),.28,EZ.io),stp(winPose(),.3,EZ.o)],fin);
 else if(pv==='window')run([stp(midPose(),.28,EZ.io),stp(viewPose(h),.3,EZ.o)],fin);
 else run([stp(viewPose(h),.32,EZ.o)],fin);
 if(was==='home'&&scrollY)scrollTo(0,0)};
const jumpHow=()=>requestAnimationFrame(()=>scrollTo({top:($('#home').offsetHeight-innerHeight)/(NS-1),behavior:'smooth'}));
$$('[data-how]').forEach(a=>a.addEventListener('click',e=>{e.preventDefault();if(mode!=='home')location.hash='home';jumpHow()}));
/* close buttons never use history.back(): inside an embedded viewer it is blocked or moves the host page. We keep our own trail: the last real place, and the overlays opened on top of it */
let baseH='',ovS=[];const OVH=['plans','method','signup','login'];
const noteH=()=>{const h=location.hash.slice(1);if(OVH.includes(h)){const i=ovS.indexOf(h);if(i>=0)ovS.length=i+1;else ovS.push(h)}else{baseH=h;ovS=[]}};addEventListener('hashchange',noteH);noteH();
const closeTo=()=>{const h=location.hash.slice(1);if(ovS[ovS.length-1]===h)ovS.pop();return ovS.pop()||baseH||(mode==='home'?'home':view==='access'?under:view)};
$$('[data-close]').forEach(b=>b.onclick=()=>{location.hash=closeTo()});
addEventListener('hashchange',route);
addEventListener('keydown',e=>{if(canZoom()&&!e.target.closest('input,textarea')&&!$('.ov.on')&&!e.metaKey&&!e.ctrlKey){const zk={'+':.5,'=':.5,'-':-.5,'_':-.5}[e.key];if(zk){setZ(Math.round((wzT+zk)*2)/2);return}if(e.key==='0'){setZ(1);return}}
 if(e.key==='Escape'){const o=$('.ov.on:not(#ovPlans):not(#ovMethod)')||$('.ov.on');if(o){o.querySelector('[data-x],[data-close]').click();return}if(paperOn){paperBack();return}if(co>=0){endTour();return}if(mode==='cabin'&&view==='access'){$('.tback').click();return}closeCard();return}
 if(mode==='cabin'&&view!=='access'&&!e.target.closest('input,textarea')&&!$('.ov.on')&&/^[1-5]$/.test(e.key))location.hash=['window','board','console','shelf','list'][+e.key-1]});
$('#brief').addEventListener('click',e=>{const b=e.target.closest('.it');if(!b)return;location.hash='window';setTimeout(()=>openCard(+b.dataset.i),640)});

/* home scroll: the text changes, and so does the globe */
let tour=0,tourT=0,demoT0=0,rcpT0=0,rpStart=0,demoC=1,vStage=-1;
const drawTour=()=>$$('#tour li').forEach((li,j)=>li.classList.toggle('on',j===tour));
const nextTour=k=>{tour=k===undefined?(tour+1)%BRIEF.length:k;tourT=tNow;const i=S.indexOf(BRIEF[tour]);focus(i,.85);drawTour();ripple(i,COL[S[i].dir],.6,1.6)};
$('#tour').addEventListener('click',e=>{const b=e.target.closest('button');if(b)nextTour(+b.dataset.k)});
const onStep=k=>{act=k;const A=homeStates(innerWidth,innerHeight)[k];closeCard();
 if(A.f==='tour')nextTour(0);else if(typeof A.f==='number')focus(A.f,A.k);else if(A.f)focusLL(A.f[0],A.f[1],A.k);
 if(k===0)rpStart=tNow;if(k===1){demoT0=tNow;vStage=-1}if(k===2){rcpT0=tNow;$$('#homeRcp .rw').forEach(r=>r.classList.remove('in'))}
 $('#hNotif').classList.remove('in');if(k===4)setTimeout(()=>{if(act===4&&mode==='home'){$('#hNotif').classList.add('in');ripple(KY,COL[S[KY].dir],.9,2)}},450);if(k===5)placeDevs()};
function onScroll(){if(mode!=='home')return;const H=$('#home').offsetHeight-innerHeight;hp=clamp(scrollY/(H||1));
 steps.forEach((s,k)=>{const c=k/(NS-1),dist=(hp-c)*(NS-1);let o=1-clamp((Math.abs(dist)-.18)/.3);if(k===0&&hp<c)o=1;if(k===NS-1&&hp>c)o=1;s.style.setProperty('--o',o.toFixed(3));s.style.setProperty('--y',(dist*-36).toFixed(1)+'px');s.classList.toggle('act',o>.6);s._o=o});
 stepR=steps.filter(s=>s._o>.15).map(s=>s.getBoundingClientRect());
 const a=Math.round(hp*(NS-1));if(a!==act)onStep(a)}
addEventListener('scroll',onScroll,{passive:true});
const measure=()=>{topB=$('.top').getBoundingClientRect().bottom;const rl=$('#rail');railR=rl.offsetWidth?rl.getBoundingClientRect().right:98;hudR=$$('.hud').map(e=>e.getBoundingClientRect()).filter(r=>r.width>0);placeDevs()};
addEventListener('hashchange',()=>requestAnimationFrame(measure));

/* the last 24 hours, replayed: each outlet's report lands where it happened */
const OT=S.map(s=>s.outlets.map(o=>+new Date(o.t))),W0=+CAP-864e5,RPL=22,RPH=5;
const cntAt=(i,tt)=>{const L=OT[i].length;let c=0;for(const x of OT[i])if(x<=tt)c++;return c===L?S[i].n:c+Math.floor(c/L*(S[i].n-L))};
let rpLast='';
const updStates=t=>{let rt=null,q=0;if(mode==='home'&&act===0){q=(t-rpStart)%(RPL+RPH);rt=q<RPL?W0+q/RPL*864e5:+CAP}
 if(mode==='home'&&act===1){const dq=(t-demoT0)%8.4;demoC=dq<1.2?1:dq<2.4?2:dq<3.6?3:Math.min(S[KY].n,3+Math.floor((dq-3.6)/.14));const vs=demoC>=3?2:demoC-1;if(vs!==vStage){vStage=vs;$$('#vsteps li').forEach((li,j)=>{li.classList.toggle('on',j===vs);if(j===vs){li.classList.remove('tick');void li.offsetWidth;li.classList.add('tick')}})}}
 S.forEach((s,i)=>{let c,v;if(!shown(i)){c=0;v=false}else if(rt!==null){c=cntAt(i,rt);v=s.ver&&c>=3}else if(mode==='home'&&act===1&&s.cc==='UA'){c=i===KY?demoC:0;v=c>=3}else{c=s.n;v=s.ver}
  const P=pins[i],pc=P.c,pvv=P.v;setPin(P,c,v);if(c>pc&&pc>=0&&(rt!==null||act===1&&mode==='home'&&i===KY))ripple(i);if(v&&pvv===false&&mode==='home')ripple(i,COL[s.dir],.8,1.8)});
 if(rt!==null){$('#rpB').style.setProperty('--pg',(q<RPL?q/RPL:1).toFixed(3));const vN=pins.filter(P=>P.v).length,txt=q<RPL?`Replaying<span class="xs-hide"> the last</span> 24 hours: <b class="num">${new Date(rt).toISOString().slice(11,16)}</b> UTC, <b class="num">${vN}</b> verified`:`Live now. Updated <b>${agoTxt(new Date(CAP-3*6e4))}</b> ago`;if(txt!==rpLast){$('#rpT').innerHTML=txt;rpLast=txt}}};
const emT=i=>{if(mode!=='home')return 1;const s=S[i];switch(act){case 1:case 2:return i===KY?1:.3;case 3:return BRIEF[tour]===s?1:BRIEF.includes(s)?.55:.25;case 4:return fol.includes(s.cc)?1:.22;case 6:return .1;default:return 1}};
const lblOK=i=>{if(tw)return false;if(mode!=='home')return view==='window'&&!paperOn;switch(act){case 0:return true;case 1:case 2:return i===KY;case 3:return BRIEF[tour]===S[i];case 4:return fol.includes(S[i].cc);default:return false}};
const drawLabels=()=>{const W=innerWidth,H=innerHeight,AV=(mode==='home'?stepR:hudR).concat(cardR&&W>=900?[cardR]:[]),placed=[];
 const dist=cam.position.distanceTo(earthG.position);cdir.copy(cam.position).sub(earthG.position).normalize();const lim=Math.max(W<600?.4:0,Math.min(.92,ER/dist+.08));
 grpOrd.forEach(k=>{const g=grp[k],lb=lbs[k],vis=g.filter(i=>pins[i].c>0&&lblOK(i));if(!vis.length){lb.classList.add('off');return}
  const i0=vis.reduce((a,b)=>S[b].n>S[a].n?b:a),P=pins[i0],txt=vis.length>1?`${sevH(i0)}${esc(S[i0].lb)}<span class="n">${vis.length} stories</span>`:`${sevH(i0)}${esc(S[i0].lb)}<span class="n num">${P.c}</span>`;
  if(lb._t!==txt){const grew=lb._t&&P.c>(lb._c||0)&&!lb.classList.contains('off');lb.innerHTML=txt;lb._t=txt;if(grew){lb.classList.remove('tick');void lb.offsetWidth;lb.classList.add('tick')}}lb._c=P.c;
  lb.dataset.i=i0;lb.classList.toggle('u',vis.length===1&&!P.v);lb.classList.toggle('sel',vis.includes(cardI));
  tmp.copy(P.p).addScaledVector(P.nrm,P.h+.05).applyMatrix4(spin.matrixWorld);const f=tmp.clone().sub(earthG.position).normalize().dot(cdir);tmp.project(cam);
  const w=lb.offsetWidth||80,h=lb.offsetHeight||22,x=Math.max(w/2+6,Math.min(W-w/2-6,(tmp.x+1)/2*W)),minY=topB+6+1.2*h;let y=Math.max(minY,(1-tmp.y)/2*H);
  /* a label never sits on the top bar, on the text beside the globe, on the HUD, or on another label */
  const bad=yy=>{const Lx=x-w/2-4,R=x+w/2+4,Tp=yy-1.2*h-4,B=yy-.2*h+4;return placed.some(r=>Math.abs(r.x-x)<(r.w+w)/2+4&&Math.abs(r.y-yy)<h+3)||AV.some(a=>Lx<a.right&&R>a.left&&Tp<a.bottom&&B>a.top)||yy>H-8};
  let ok=f>=lim&&tmp.z<1;if(ok&&bad(y)){if(y-h-4>=minY&&!bad(y-h-4))y-=h+4;else if(!bad(y+h+4))y+=h+4;else ok=false}
  if(ok)placed.push({x,y,w});lb.style.transform=`translate(${x.toFixed(1)}px,${y.toFixed(1)}px) translate(-50%,-120%)`;lb.classList.toggle('off',!ok)})};
/* the step-5 devices fade with their step; the globe itself moves into the widget */
const drawWF=()=>{const el=$('#wf'),o=mode==='home'&&!tw?(steps[5]._o||0):0,v=o<.02?'0':o.toFixed(3);if(el.style.opacity!==v)el.style.opacity=v};
/* the tour's first note rings the Kyiv label */
const drawRing=()=>{const r=$('#coRing');if(co!==0||mode!=='cabin'||view!=='window'||tw){if(r.classList.contains('on'))r.classList.remove('on');return}const lb=$(`.lb[data-i="${KY}"]:not(.off)`);if(!lb){r.classList.remove('on');return}const b=lb.getBoundingClientRect();r.style.cssText=`left:${(b.left-6).toFixed(1)}px;top:${(b.top-6).toFixed(1)}px;width:${(b.width+12).toFixed(1)}px;height:${(b.height+12).toFixed(1)}px`;r.classList.add('on')};


/* conflict layer: engagement marks (solid = confirmed, dashed = estimated), strike paths from an estimated launch area, replay. Sample events only. */
const DAY=864e5,HR=36e5,CAPms=+CAP,kmU=d=>d/6371*ER;
const areaT=radial([[0,'rgba(255,255,255,.08)'],[.8,'rgba(255,255,255,.2)'],[.97,'rgba(255,255,255,.32)'],[1,'rgba(255,255,255,0)']]);
const discT=cvTex(64,g=>{const r=g.createRadialGradient(32,32,0,32,32,30);r.addColorStop(0,'rgba(255,255,255,1)');r.addColorStop(.7,'rgba(255,255,255,1)');r.addColorStop(.86,'rgba(255,255,255,.45)');r.addColorStop(1,'rgba(255,255,255,0)');g.fillStyle=r;g.fillRect(0,0,64,64)});
const WTY={shell:'Shelling',drone:'Drone strike',missile:'Missile strike',air:'Air strike',clash:'Armed clash',bomb:'Bombing',civ:'Attack on civilians',other:'Other attack'};
const WPREC={city:'City-level location',town:'Town-level location',region:'Region only'};
const WOFF={UA:'Ukrainian regional administration',RU:'Russian regional governor',PS:'Gaza Civil Defence',LB:'Lebanese Health Ministry',YE:'Local authorities',SD:'Sudanese army'};
const WE=[];
/* live events (window.WWP.war, frontend lib/v2/war.ts) replace the samples; an empty list means the server had none to show */
const LIVEW=Array.isArray(D.war);if(LIVEW)WE.push(...D.war);
if(!LIVEW){let sd=91127;const r=()=>(sd=sd*16807%2147483647)/2147483647;
 const PL=[['Pokrovsk','UA',48.28,37.18,9,'Donetsk oblast','town'],['Kostiantynivka','UA',48.53,37.71,7,'Donetsk oblast','town'],['Kharkiv','UA',49.99,36.23,6,'Kharkiv oblast','city'],['Zaporizhzhia','UA',47.84,35.14,5,'Zaporizhzhia oblast','city'],['Kherson','UA',46.64,32.62,5,'Kherson oblast','city'],['Sumy','UA',50.91,34.8,4,'Sumy oblast','city'],['Odesa','UA',46.48,30.72,3,'Odesa oblast','city'],['Belgorod','RU',50.6,36.59,3,'Belgorod oblast','city'],['Kursk','RU',51.73,36.19,2,'Kursk oblast','region'],
  ['Gaza City','PS',31.52,34.45,7,'Gaza Strip','city'],['Khan Yunis','PS',31.35,34.31,5,'Gaza Strip','city'],['Jenin','PS',32.46,35.3,2,'West Bank','town'],['Nabatieh','LB',33.38,35.48,3,'South Lebanon','town'],['Hodeidah','YE',14.8,42.95,2,'Al Hudaydah','city'],['El Fasher','SD',13.63,25.35,6,'North Darfur','city'],['Omdurman','SD',15.65,32.48,3,'Khartoum state','city']];
 const TY={UA:['shell','shell','drone','drone','missile','clash'],RU:['drone','drone','shell'],PS:['air','air','clash'],LB:['air'],YE:['air'],SD:['clash','clash','shell','drone']};
 const tot=PL.reduce((a,p)=>a+p[4],0),pick=()=>{let x=r()*tot;for(const p of PL)if((x-=p[4])<0)return p;return PL[0]};
 for(let k=0;k<170;k++){const p=pick(),u=r(),age=u<.13?r()*DAY:u<.38?DAY+r()*6*DAY:7*DAY+r()*83*DAY,ty=TY[p[1]][Math.floor(r()*TY[p[1]].length)];let c,basis='outlets',n=0,deaths=null;
  if(age>21*DAY){if(r()<.72){c=true;basis='ucdp';deaths=Math.max(1,Math.round(Math.pow(r(),2.2)*(p[1]==='SD'||p[1]==='PS'?40:14)))}else{c=false;n=1+Math.floor(r()*2)}}
  else if(r()<.42){c=true;if(r()<.4)basis='official';else n=3+Math.floor(r()*6)}else{c=false;n=1+Math.floor(r()*2)}
  WE.push({place:p[0],cc:p[1],area:p[5],prec:p[6],lat:p[2]+(r()-.5)*.36,lon:p[3]+(r()-.5)*.5,t:CAPms-age,ty,c,basis,n,deaths,src:basis==='official'?WOFF[p[1]]+' statement':''})}}
/* strikes in the last 24 hours that come with a stated launch area */
if(!LIVEW)WE.push({place:'Kyiv',cc:'UA',area:'Kyiv',prec:'city',lat:50.42,lon:30.56,t:CAPms-12.3*HR,ty:'missile',c:true,basis:'official',n:3,src:'Ukrainian Air Force statement and 3 outlets',title:'Missile strike on Kyiv\'s Southern Bridge',tk:'missile strike, Ukrainian Air Force and 3 outlets',why:'The Air Force said cruise missiles were launched by bombers over the Saratov region. The same strike is in today\'s stories.',from:{lat:51.48,lon:46.21,r:120,name:'Saratov region, Russia',src:'the Ukrainian Air Force statement'}},
 {place:'Odesa',cc:'UA',area:'Odesa oblast',prec:'city',lat:46.49,lon:30.74,t:CAPms-7*HR,ty:'drone',c:true,basis:'outlets',n:4,title:'Drone strike on Odesa port',tk:'drone strike on the port, 4 outlets',why:'Four outlets reported damage to port buildings. The Air Force named the area the drones came from.',from:{lat:46.05,lon:38.17,r:55,name:'Primorsko-Akhtarsk area, Russia',src:'the Ukrainian Air Force statement'}},
 {place:'Eilat',cc:'IL',area:'Southern District',prec:'city',lat:29.56,lon:34.95,t:CAPms-10.5*HR,ty:'missile',c:true,basis:'official',n:6,src:'Israeli military statement and 6 outlets',title:'Missile fired at Eilat, intercepted',tk:'missile from Yemen intercepted, Israeli military',why:'The Israeli military said it intercepted a missile from Yemen. The Houthis claimed the launch.',from:{lat:15.6,lon:44.0,r:160,name:'northern Yemen',src:'the Houthi claim and the Israeli military'}});
const DEMO={place:'Kharkiv',cc:'UA',area:'Kharkiv oblast',prec:'city',lat:49.97,lon:36.27,t:CAPms-6e4,ty:'drone',c:false,basis:'outlets',n:1,live:false,demo:true};WE.push(DEMO);

const WG=new T.Group();WG.visible=false;spin.add(WG);const WHIT=[],WARC=[];
const wMark=e=>{e.core.material.map=e.c?discT:RD;e.core.material.color.copy(lin(e.c?COL.worse:COL.flat));e.core.material.needsUpdate=true;e.pr.material.color.copy(lin(e.c?COL.worse:COL.flat));const s=(e.c?.07+Math.min(.05,(e.deaths||e.n||2)*.004):.085)*(Math.min(innerWidth,innerHeight)<600?1.45:1);e.core.scale.setScalar(s/.05);e.sz=s;if(e.glow)e.glow.scale.setScalar(s*2.6)};
WE.forEach((e,k)=>{const g=onSurf(e.lat,e.lon,ER*1.0015),core=flat(.05,new T.MeshBasicMaterial({map:discT,transparent:true,depthWrite:false}),.002),gm=new T.SpriteMaterial({map:dotT,color:lin(COL.worse),blending:T.AdditiveBlending,transparent:true,depthWrite:false,opacity:0}),glow=new T.Sprite(gm);glow.position.y=.004;
 const pr=flat(1,new T.MeshBasicMaterial({map:thinRingT,transparent:true,depthWrite:false,opacity:0}),.003),hb=new T.Mesh(new T.SphereGeometry(.05,8,6),new T.MeshBasicMaterial({visible:false}));pr.visible=false;hb.userData.w=k;WHIT.push(hb);
 g.add(core,glow,pr,hb);WG.add(g);Object.assign(e,{g,core,glow,gm,pr,pop:-9,sz:.05,wi:k});wMark(e)});
WE.forEach(e=>{if(!e.from)return;const F=e.from,a=v3(F.lat,F.lon,1).normalize(),b=v3(e.lat,e.lon,1).normalize(),ang=Math.acos(clamp(a.dot(b),-1,1)),N=72,h=.01+ang*.24,pts=[];
 for(let k=0;k<=N;k++){const f=k/N;pts.push(slerpV(a,b,f).multiplyScalar(ER*(1.003+h*Math.sin(Math.PI*f))))}
 const g=new T.Group(),fullM=dashM(COL.worse,.5,70,.5),trM=new T.MeshBasicMaterial({color:lin(COL.worse),transparent:true,opacity:0,blending:T.AdditiveBlending,depthWrite:false}),trG=new T.TubeGeometry(new T.CatmullRomCurve3(pts),N,.0065,6,false);
 const hm=new T.SpriteMaterial({map:dotT,color:lin('#ffd9cf'),blending:T.AdditiveBlending,transparent:true,depthWrite:false}),hd=new T.Sprite(hm),fm=new T.SpriteMaterial({map:flashT,blending:T.AdditiveBlending,transparent:true,depthWrite:false}),fl=new T.Sprite(fm);fl.position.copy(pts[N]);
 const AR=Math.max(kmU(F.r),.09),cp=[];for(let k=0;k<=72;k++)cp.push(offs(F.lat,F.lon,k*5,AR,.0015));const cm=dashM(COL.flat,.85,90,.25),ag=onSurf(F.lat,F.lon,ER*1.001);ag.add(flat(AR*2,new T.MeshBasicMaterial({map:areaT,color:lin(COL.flat),transparent:true,depthWrite:false,opacity:.9}),.001));
 g.add(lineD(pts,fullM),new T.Mesh(trG,trM),hd,fl,lineD(cp,cm),ag);WG.add(g);
 const lab=document.createElement('div');lab.className='wlab';lab.innerHTML=`<b>Launch area, est.</b> ${esc(F.name)}`;$('#wLab').appendChild(lab);
 e.arc={lw:0,g,pts,N,fullM,trG,trM,hd,hm,fl,fm,cm,lab,c:v3(F.lat,F.lon,ER*1.003),cr:kmU(F.r),fire:-99,pq:0,k:WARC.length};WARC.push(e)});

/* effect level fixed at B (standard): one pass per strike, a short flash and one ring */
let warLv=1,wSpan=DAY,wFrom=CAPms-DAY,prevCur=CAPms,wBin=-1,demoDone=LIVEW;const rp={on:false,q:1,dur:9};
const wv=new T.Vector3(),wn=new T.Vector3(),wc=new T.Vector3();
const facing=p=>{wv.copy(p).applyMatrix4(spin.matrixWorld);wn.copy(wv).sub(earthG.position).normalize();wc.copy(cam.position).sub(wv).normalize();return wn.dot(wc)};
const scr=p=>{wv.copy(p).applyMatrix4(spin.matrixWorld).project(cam);return[(wv.x+1)/2*innerWidth,(1-wv.y)/2*innerHeight]};
const fmtT=t=>new Date(t).toLocaleDateString('en-GB',{day:'numeric',month:'short',timeZone:'UTC'})+', '+utc(t);
const agoT=t=>{const m=(CAPms-t)/6e4;return m<60?`${Math.max(1,Math.round(m))} min ago`:m<2880?`${Math.round(m/60)} h ago`:`${Math.round(m/1440)} days ago`};
const playIc=()=>{$('#wPlay').innerHTML=rp.on?'<svg viewBox="0 0 12 12" aria-hidden="true"><path d="M2 1h3v10H2zM7 1h3v10H7z" fill="currentColor"/></svg>':'<svg viewBox="0 0 12 12" aria-hidden="true"><path d="M2 1L11 6L2 11Z" fill="currentColor"/></svg>';$('#wPlay').setAttribute('aria-label',rp.on?'Pause the replay':'Replay this range')};
const wBins=()=>wSpan<=DAY?24:wSpan<=7*DAY?28:Math.round(wSpan/DAY);
const wCount=()=>{const L=WE.filter(e=>e.live!==false&&e.t>=wFrom&&e.t<=CAPms),c=L.filter(e=>e.c).length;$('#wCnt').textContent=rp.q<1?(rp.on?'Replaying, ':'Paused at ')+fmtT(wFrom+wSpan*rp.q):`${L.length} events · ${c} confirmed`};
const drawBars=()=>{const nb=wBins(),bw=wSpan/nb,B=Array.from({length:nb},()=>({c:0,e:0}));WE.forEach(e=>{if(e.live===false||e.t<wFrom||e.t>CAPms)return;B[Math.min(nb-1,Math.floor((e.t-wFrom)/bw))][e.c?'c':'e']++});const mx=Math.max(1,...B.map(b=>b.c+b.e));
 $('#wBars').innerHTML=B.map(b=>`<span><i class="c" style="height:${(b.c/mx*100).toFixed(1)}%"></i><i class="e" style="height:${(b.e/mx*100).toFixed(1)}%"></i></span>`).join('')+'<i class="wcur" id="wCur" style="left:100%"></i>';
 $('#wBars').setAttribute('aria-label',`Events per ${nb===24?'hour':nb===28?'6 hours':'day'}, ${B.reduce((a,b)=>a+b.c+b.e,0)} in all`);wBin=-1;wCount()};
const wRange=()=>{wSpan=(rng||1)*DAY;wFrom=CAPms-wSpan;rp.on=false;rp.q=1;prevCur=CAPms;playIc();$$('#warP .wseg button').forEach(b=>b.setAttribute('aria-pressed',+b.dataset.r===rng));drawBars()};
addEventListener('wwp-range',wRange);
const warUpd=(t,dt)=>{const on=warOn&&mode==='cabin';WG.visible=on;if(!on){WARC.forEach(e=>e.arc.lab.style.opacity=0);return}
 const lv=RM?0:warLv;if(rp.on){rp.q=Math.min(1,rp.q+dt/rp.dur);if(rp.q>=1){rp.on=false;playIc();wCount()}}
 const cur=wFrom+wSpan*rp.q;
 WE.forEach(e=>{const vis=e.live!==false&&e.t>=wFrom&&e.t<=cur;e.g.visible=vis;if(!vis)return;if(rp.on&&e.t>prevCur)e.pop=t;
  const age=clamp((cur-e.t)/wSpan);e.core.material.opacity=e.c?.4+.6*(1-age):.35+.5*(1-age);
  e.gm.opacity=e.c&&cur-e.t<DAY&&lv>0?(lv===2?.32+.22*Math.sin(t*2.4+e.lat*3):.26):0;
  const q=(t-e.pop)/(lv===2?1.5:1.1);e.pr.visible=lv>0&&q>=0&&q<1;if(e.pr.visible){e.pr.scale.setScalar(e.sz*(1.2+q*(lv===2?8:5)));e.pr.material.opacity=Math.pow(1-q,1.5)*.9}});
 let lb=null,lbq=1e9;WARC.forEach(e=>{const A=e.arc;if(!(e.g.visible&&cur-e.t<DAY)||facing(A.c)<=.12)return;const lq=lv&&(rp.on||t-A.fire<6)?t-A.fire:(t+A.k*2.9)%9,w=evI===e.wi?-1e3:lv>0&&lq>-.3&&lq<5.4?lq:1e9;if(w<lbq){lbq=w;lb=A}});
 WARC.forEach(e=>{const A=e.arc,vis=e.g.visible&&cur-e.t<DAY;A.g.visible=vis;
  if(A===lb){facing(A.c);const[x,y]=scr(A.c);if(!A.lw)A.lw=A.lab.offsetWidth;A.lab.style.opacity=1;A.lab.style.transform=`translate(${clamp(x+10,8,innerWidth-A.lw-8).toFixed(1)}px,${clamp(y-34,64,innerHeight-40).toFixed(1)}px)`}else A.lab.style.opacity=0;
  if(!vis)return;A.fullM.uniforms.t.value=lv?t:0;A.cm.uniforms.t.value=lv?t:0;
  if(lv===0){A.fullM.uniforms.op.value=.75;A.trM.opacity=0;A.hd.visible=A.fl.visible=false;return}
  A.fullM.uniforms.op.value=.55;if(rp.on&&e.t>prevCur)A.fire=t;
  const tr=lv===2?2.1:1.7,q=rp.on||t-A.fire<6?t-A.fire:(t+A.k*2.9)%9,fe=smooth(clamp(q/tr)),hi=Math.round(fe*A.N);
  A.trG.setDrawRange(0,hi*36);A.trM.opacity=q<tr?.95:Math.max(0,.95-(q-tr)*(lv===2?.35:.7));
  A.hd.visible=q>=0&&q<tr;A.hd.position.copy(A.pts[hi]);A.hd.scale.setScalar(lv===2?.13:.095);
  const bq=q-tr;A.fl.visible=bq>0&&bq<.8;if(A.fl.visible){A.fl.scale.setScalar((lv===2?.46:.3)*(.3+.7*clamp(bq/.1)));A.fm.opacity=bq<.1?1:clamp(1-(bq-.1)/.7)}
  if(A.pq<tr&&q>=tr)e.pop=t;A.pq=q});
 if(rp.q<1||wBin!==-2){const el=$('#wCur');if(el){el.style.left=(rp.q*100).toFixed(2)+'%';const nb=wBins(),bi=Math.floor(rp.q*nb);if(bi!==wBin){$$('#wBars>span').forEach((s,j)=>s.classList.toggle('fut',rp.q<1&&j>bi));wBin=rp.q<1?bi:-2;if(rp.on)wCount()}}}
 prevCur=cur};
const setWar=on=>{warOn=on;$('#warBtn').setAttribute('aria-pressed',on);$('#warP').hidden=!on;if(on){focusLL(41,36,.7);if(!demoDone){demoDone=true;setTimeout(()=>{if(warOn&&DEMO.live===false)runDemo()},4000)}}else{rp.on=false;rp.q=1;prevCur=CAPms;playIc();wCount()}};
$('#warBtn').addEventListener('click',()=>setWar(!warOn));
$('#wPlay').addEventListener('click',()=>{if(rp.on)rp.on=false;else{if(rp.q>=1)rp.q=0;prevCur=wFrom+wSpan*rp.q;rp.on=true;WARC.forEach(e=>e.arc.fire=-99)}playIc();wCount()});
$('#wBars').addEventListener('click',ev=>{const b=$('#wBars').getBoundingClientRect();rp.on=false;rp.q=clamp((ev.clientX-b.left)/b.width);prevCur=wFrom+wSpan*rp.q;playIc();wCount()});
$$('#warP .wseg button').forEach(b=>b.addEventListener('click',()=>{const t=$(`#tm button[data-r="${b.dataset.r}"]`);if(t)t.click()}));
const openEv=k=>{const e=WE[k];if(!e)return;closePaper();cardI=-1;evI=k;focusLL(e.lat,e.lon,.8);const F=e.from;
 const basis=e.basis==='ucdp'?'UCDP confirmed record':e.basis==='official'?(e.src||'Official statement'):`${e.n} independent outlet${e.n>1?'s':''}`;
 const why=e.why||(e.basis==='ucdp'?`UCDP confirmed this event weeks later, with a best estimate of ${e.deaths} ${e.deaths===1?'death':'deaths'}.`:e.c?(e.basis==='official'?'Confirmed by an official statement. Outlet reports are still coming in.':`Confirmed by ${e.n} independent outlets.`):`${e.n===1?'One outlet':e.n+' outlets'} so far. It stays estimated until 3 independent outlets or an official statement agree.`);
 $('#cardC').innerHTML=`<div class="pl">${esc(e.place)}, ${esc(e.area)}</div><h3 id="cardH">${esc(e.title||(WTY[e.ty]+(e.c?' in ':' reported in ')+e.place))}</h3><p>${esc(why)}</p><div class="cmeta">${e.c?'<span class="lbl wc">Confirmed</span>':'<span class="lbl u">Estimated</span>'}<span>${agoT(e.t)}, ${fmtT(e.t)}</span></div>
 <dl class="wdl"><dt>Type</dt><dd>${WTY[e.ty]}</dd><dt>Basis</dt><dd>${esc(basis)}</dd><dt>Deaths</dt><dd>${e.deaths!=null?e.deaths+', UCDP best estimate':'Shown only once UCDP confirms'}</dd><dt>Launch area</dt><dd>${F?`${esc(F.name)}, estimated from ${esc(F.src)}`:'Not stated'}</dd><dt>Location</dt><dd>${e.loc?esc(e.loc):WPREC[e.prec]}</dd></dl><div class="wfoot">${e.foot?esc(e.foot)+(e.url?` <a href="${esc(e.url)}" target="_blank" rel="noopener noreferrer">Source</a>`:''):'Sample event drawn for this prototype. Live events will come from GDELT signals, outlet counts and UCDP records.'}</div>`;
 $('#card').classList.add('on');placeEv()};
const wPB=()=>warOn&&!$('#warP').hidden?innerHeight-$('#warP').getBoundingClientRect().top+12:96;
const placeEv=()=>{if(evI<0)return;const c=$('#card');if(!c.classList.contains('on')){evI=-1;return}if(innerWidth<900||tw)return;const[px,py]=scr(WE[evI].g.position);let x=px+24,y=py-60;if(x+390>innerWidth)x=px-394;x=Math.max(railR+12,Math.min(innerWidth-386,x));y=Math.max(70,Math.min(innerHeight-c.offsetHeight-wPB(),y));c.style.left=x+'px';c.style.top=y+'px'};

/* top strip: confirmed changes and notices, newest first */
const TK=[];
S.forEach((s,i)=>{if(s.ver&&recent(s))TK.push({t:+new Date(s.t),tg:'Verified',cls:'',pl:s.place,tx:`verified by ${s.n} outlets · ${s.h}`,dir:s.dir==='worse'?'w':s.dir==='ease'?'e':'',i})});
S.forEach((s,i)=>{if(s.fixTk)TK.push({t:s.fixT?+new Date(s.fixT):CAPms,tg:'Correction',cls:'n',pl:s.place,tx:s.fixTk,i})});
WE.forEach((e,k)=>{if(e.from)TK.push({t:e.t,tg:'Strike confirmed',cls:'w',pl:e.place,tx:e.tk,w:k})});
TK.sort((a,b)=>b.t-a.t);(D.notices||[{tx:'Death tolls come only from UCDP records, weeks after an event',h:'method'}]).forEach((x,k)=>TK.splice(Math.min(TK.length,3+k*4),0,Object.assign({tg:'Notice',cls:'n'},x)));
const tkHTML=x=>`<button type="button" class="tki${x.nw?' new':''}" ${x.i!=null?`data-i="${x.i}"`:x.w!=null?`data-w="${x.w}"`:x.u?`data-u="${esc(x.u)}"`:`data-h="${x.h}"`}>${x.t?`<span class="num">${utc(x.t).slice(0,5)}</span>`:''}<em class="${x.cls}">${x.tg}</em>${x.pl?`<b>${esc(x.pl)}</b>`:''}<span>${esc(x.tx)}</span>${x.dir?`<em class="${x.dir}">${x.dir==='w'?'Getting worse':'Easing'}</em>`:''}</button>`;
let tkRm=null,tkOn=0;
const tkRender=wr=>{const el=$('#tkt'),one=TK.map(tkHTML).join('');clearInterval(tkRm);
 if(RM){$('#tkx').classList.add('rm');el.innerHTML=one;const B=$$('#tkt .tki');tkOn=0;B.forEach((b,j)=>b.classList.toggle('on',j===0));tkRm=setInterval(()=>{if($('#tkx').matches(':hover,:focus-within'))return;tkOn=(tkOn+1)%B.length;B.forEach((b,j)=>b.classList.toggle('on',j===tkOn))},6000);return}
 el.innerHTML=`<span class="tkc">${one}</span><span class="tkc" aria-hidden="true">${one.replace(/<button type="button"/g,'<button type="button" tabindex="-1"')}</span>`;tkFit(wr)};
/* 숨겨진(display:none) 상태에선 너비가 0으로 재지므로, 보일 때 다시 잰다. 길이가 그대로면 흐름을 끊지 않는다 */
/* 부드럽게 연속으로 흐른다(초당 TKV px). 다시 그릴 때는 지금 보이던 글자 자리를 그대로 이어받아 튀지 않는다 */
const TKV=45;
const tkFit=wr=>{const el=$('#tkt'),C=el.querySelectorAll('.tkc');if(RM||C.length<2)return;const W0=+el.dataset.w||0,o0=W0?-new DOMMatrix(getComputedStyle(el).transform).m41||0:0;C.forEach(c=>c.style.width='');const w=C[0].scrollWidth;if(w<2)return;tkBase(el);const W=Math.ceil(w/2)*2;C.forEach(c=>c.style.width=W+'px');if(W===W0&&wr==null)return;const d=W/TKV,o=((o0+(wr?W-W0:0))%W+W)%W;el.dataset.w=W;el.style.animation='none';void el.offsetWidth;el.style.animation='';el.style.setProperty('--d',d.toFixed(2)+'s');el.style.animationDelay=(-o/W*d).toFixed(3)+'s'};
/* 글자 밑선(baseline)을 2px 격자에 맞춰, 꺼진 점 무늬와 켜진 점이 같은 자리에 오게 한다 */
const tkBase=el=>{const s=el.querySelector('.tki span');if(!s)return;const i=document.createElement('i');i.style.cssText='display:inline-block;width:0;height:0';s.appendChild(i);const y=i.getBoundingClientRect().top-el.parentNode.getBoundingClientRect().top-(parseFloat(el.style.getPropertyValue('--sy'))||0);i.remove();el.style.setProperty('--sy',(Math.round(y/2)*2-y).toFixed(2)+'px')};
const tkRO=new ResizeObserver(()=>tkFit());tkRO.observe($('#tkx'));
/* 새 소식은 지금 화면 오른쪽 끝 바로 다음 자리에 끼워 넣어, 몇 초 안에 흘러 들어오게 한다 */
const tkAdd=x=>{x.nw=true;const el=$('#tkt'),C=el.querySelectorAll('.tkc');let ix=0,wr;if(!RM&&C.length===2&&C[0].offsetWidth){const W0=C[0].offsetWidth,o=-new DOMMatrix(getComputedStyle(el).transform).m41||0;let r=o+el.parentNode.clientWidth;wr=r>=W0;if(wr)r-=W0;const B=[...C[0].children];ix=B.findIndex(b=>b.offsetLeft>=r);if(ix<0)ix=B.length}TK.splice(ix,0,x);tkRender(RM?undefined:!!wr);const k=$('#tkx');k.classList.remove('blink');void k.offsetWidth;k.classList.add('blink');setTimeout(()=>{x.nw=false;$$('#tkt .tki.new').forEach(b=>b.classList.remove('new'))},9000)};
tkRender();if(document.fonts)document.fonts.ready.then(tkRender);
$('#tkx').addEventListener('click',ev=>{const b=ev.target.closest('.tki');if(!b)return;if(b.dataset.u){location.href=b.dataset.u;return}if(b.dataset.h){location.hash=b.dataset.h;return}
 const go=()=>{if(b.dataset.i)openCard(+b.dataset.i);else{if(!warOn)setWar(true);openEv(+b.dataset.w)}};if(mode==='cabin'&&view==='window')go();else{location.hash='window';setTimeout(go,900)}});
const runDemo=()=>{const e=DEMO;clearTimeout(e.tm);e.live=true;e.c=false;e.n=1;wMark(e);e.pop=tNow;drawBars();toast('New report: a possible drone strike in Kharkiv. One outlet so far, so it shows as estimated.',{ic:'ok'});
 e.tm=setTimeout(()=>{e.c=true;e.n=3;wMark(e);e.pop=tNow;drawBars();if(!TK.some(x=>x.w===WE.indexOf(e)))tkAdd({t:CAPms,tg:'Strike confirmed',cls:'w',pl:'Kharkiv',tx:'drone strike, verified by 3 outlets',w:WE.indexOf(e)});toast('Kharkiv: 3 outlets now agree. The mark turns solid and goes on the top strip.',{ic:'ok'})},7000)};
$('#wDemo').addEventListener('click',()=>{if(rp.q<1){rp.on=false;rp.q=1;prevCur=CAPms;playIc()}DEMO.live=false;TK.splice(0,TK.length,...TK.filter(x=>x.w!==WE.indexOf(DEMO)));tkRender();runDemo()});
HK.war=setWar;HK.openEv=openEv;window.__war={setWar,openEv,closeCard:()=>closeCard(),WE};
drawBars();playIc();

/* live updates (frontend lib/v2/live.ts calls window.__live): a story already on the globe takes its new outlet count and verified
   state, and its pin follows on the next frame; new verified changes, corrections and notices go on the top strip */
const tkKind=y=>y.k||({Verified:'verified',Correction:'correction',Notice:'notice'})[y.tg]||y.tg;
window.__live={
 story:(id,p)=>{const i=S.findIndex(s=>s.id===id);if(i<0)return null;const s=S[i],was={n:s.n,ver:s.ver};
  if(p.n>s.n)s.n=p.n;if(p.ver&&!s.ver){s.ver=true;s.need=0}else if(p.need!=null&&!s.ver)s.need=Math.min(s.need,p.need);
  if(p.t&&new Date(p.t)>new Date(s.t))s.t=p.t;return{i,was}},
 tk:(x,quiet)=>{if(TK.some(y=>tkKind(y)===tkKind(x)&&(x.i!=null?y.i===x.i:y.u===x.u)))return false;
  if(!quiet){tkAdd(x);return true}
  const j=TK.findIndex(y=>y.t&&y.t<x.t);TK.splice(j<0?TK.length:j,0,x);tkRender();return true}};
/* with live conflict events the panel drops the sample note and the demo */
if(LIVEW){const has=WE.some(e=>!e.demo);$('#wDemo').style.display='none';
 $('#warP .wnote .wl').textContent=has?'Solid marks are reviewed UCDP records, dashed ones are estimated from news reports. Locations are blurred to about 55 km. Deaths appear only from UCDP records.':'No conflict events to show right now.';
 $('#warP .wnote .ws').textContent=has?'Locations blurred to about 55 km.':'No conflict events right now.'}

/* map layers, drawn plainly until the design pass. Data comes from window.WWP_API.layer(id) (frontend lib/v2/layers.ts) in one shape:
   points [{lat,lon,v,label}] or a whole-Earth texture, plus the source line, which stays on screen while the layer is on.
   Colours and sizes live only in LYS; the layers show with the conflict panel and hide with it. */
const LYS={night:{op:.8},damage:{col:'#ffb84d',sz:.15},displacement:{col:'#7fb2ff',sz:.08,max:.42},airspace:{col:'#ff8a7a',sz:.15},fires:{col:'#ff7a2e',sz:.045},outage:{col:'#c08bff',sz:.12}};
const LYN={night:'Night lights',damage:'Damage maps',displacement:'Displaced people',airspace:'Airspace warnings',fires:'Fires',outage:'Internet outages'};
const LY={};
const lyBuild=(id,d)=>{const st=LYS[id],g=new T.Group();g.visible=false;spin.add(g);
 if(d.texture){const m=new T.MeshBasicMaterial({transparent:true,opacity:0,blending:T.AdditiveBlending,depthWrite:false});g.add(new T.Mesh(new T.SphereGeometry(ER*1.002,96,64),m));
  new T.TextureLoader().setCrossOrigin('anonymous').load(d.texture,tx=>{tx.encoding=T.sRGBEncoding;m.map=tx;m.opacity=st.op;m.needsUpdate=true},undefined,()=>toast(`Could not load ${LYN[id]}.`,{ic:'info'}));return g}
 const B=new Map();(d.points||[]).forEach(p=>{const k=st.max&&p.v!=null?Math.min(3,Math.floor(p.v*4)):-1;if(!B.has(k))B.set(k,[]);B.get(k).push(v3(p.lat,p.lon,ER*1.004))});
 B.forEach((ps,k)=>{const sz=k<0?st.sz:st.sz+(st.max-st.sz)*k/3;
  g.add(new T.Points(new T.BufferGeometry().setFromPoints(ps),new T.PointsMaterial({map:dotT,color:lin(st.col),size:sz,sizeAttenuation:true,transparent:true,opacity:.9,depthWrite:false})))});return g};
const lyVis=()=>{const on=warOn&&!$('#warP').hidden;for(const k in LY)if(LY[k].g)LY[k].g.visible=on&&LY[k].on};
/* source line per layer: the wording stays in the source's own English (licence terms), with its terms link, the image date and per-item links where given */
const lyLk=(u,t)=>/^https?:\/\//.test(u||'')?`<a href="${esc(u)}" target="_blank" rel="noopener noreferrer">${esc(t)}</a>`:esc(t);
const lyAttr=()=>{const el=$('#lyrA'),L=Object.keys(LY).filter(k=>LY[k].on&&LY[k].d);el.hidden=!L.length;
 el.innerHTML=L.map(k=>{const d=LY[k].d,a=d.attr||{};const src=a.url?lyLk(a.url,a.text||'Source'):esc(a.text||'');
  return`<div>${esc(LYN[k])}${d.when?`, ${esc(d.when)}`:''}${d.points?`, <span class="num">${d.count}</span> shown`:''}${d.stale?', update delayed':''}. ${src}${a.terms?` · ${lyLk(a.terms,'Terms')}`:''}${d.links&&d.links.length?`<details><summary>Each bulletin</summary>${d.links.map(x=>lyLk(x.url,x.label)).join(', ')}</details>`:''}</div>`}).join('')};
new MutationObserver(lyVis).observe($('#warP'),{attributes:true,attributeFilter:['hidden']});
$('#lyrRow').addEventListener('click',async e=>{const b=e.target.closest('[data-ly]');if(!b)return;const id=b.dataset.ly,L=LY[id]||(LY[id]={on:false});
 if(L.on){L.on=false;b.setAttribute('aria-pressed','false');lyVis();lyAttr();return}
 if(b.hasAttribute('data-pro')&&!AU.plan){shake(b);toast(AU.user?'Fires and internet outages are part of Pro.':'Fires and internet outages are part of Pro. Log in first.',{ic:'lock',link:AU.user?['See plans','#plans']:['Log in','#login']});return}
 const a=API();if(!a||!a.layer){toast('Layer data comes from the live site. This prototype has none.',{ic:'info'});return}
 if(L.busy)return;L.busy=1;b.setAttribute('aria-busy','true');const r=await a.layer(id);L.busy=0;b.removeAttribute('aria-busy');
 if(!r.ok){toast(r.code==='notfound'?`${LYN[id]} is not available yet.`:r.code==='auth'?'Fires and internet outages are part of Pro.':`Could not load ${LYN[id]}. ${aErr(r)}`,{ic:'info'});return}
 if(!L.g)L.g=lyBuild(id,r.data);L.d=r.data;L.on=true;b.setAttribute('aria-pressed','true');lyVis();lyAttr()});

/* size and loop */
const size=()=>{rd.setSize(innerWidth,innerHeight,false);css.setSize(innerWidth,innerHeight);cam.aspect=innerWidth/innerHeight;earthG.position.z=ecZ();measure();unsettle();layout();tkW=0;
 if(mode==='cabin'){setView(view);showAccess();snap(viewPose(view==='access'?under:view));settle()}onScroll();coPlace()};
addEventListener('resize',size);
const clk3=new T.Clock();
rd.setAnimationLoop(()=>{const dt=Math.min(clk3.getDelta(),.05),t=clk3.elapsedTime;tNow=t;idle+=dt;
 if(mode==='home'&&act===3&&t-tourT>2.8)nextTour();
 const free=mode==='cabin'||act===0||act===6;if(!drag&&idle>3&&free)ty+=dt*.035;
 const rr=drag?9:mode==='home'?3.2:6;ry+=(ty-ry)*Math.min(1,dt*rr);rx+=(tx-rx)*Math.min(1,dt*rr);
 spin.rotation.y=ry;earthG.rotation.x=.38+rx;clouds.rotation.y=ry+t*.004;
 if(tw){tw.t=Math.min(1,tw.t+dt/(tw.to.dur||.3));const e=(tw.to.e||EZ.o)(tw.t);cam.position.lerpVectors(tw.f.p,tw.to.p,e);cam.quaternion.copy(tw.f.q).slerp(tw.to.q,e);vo.x=lerp(tw.f.ox,tw.to.ox,e);vo.y=lerp(tw.f.oy,tw.to.oy,e);camFov=lerp(tw.f.fov,tw.to.fov,e);if(tw.t>=1)nx()}
 else if(mode==='home'){const st=homeTarget(innerWidth,innerHeight),P=homePose(st),a=1-Math.exp(-dt*9);cam.position.lerp(P.p,a);cam.quaternion.slerp(P.q,a);vo.x=lerp(vo.x,P.ox,a);vo.y=lerp(vo.y,P.oy,a);camFov=lerp(camFov,40,a)}
 if(mode==='cabin'&&view==='window'&&!tw){wz+=(wzT-wz)*Math.min(1,dt*10);camFov=Math.atan(Math.tan(cabFov()*Math.PI/360)/wz)*360/Math.PI}
 U.dim.value=lerp(U.dim.value,mode==='home'?homeTarget(innerWidth,innerHeight).dim:1,1-Math.exp(-dt*6));
 applyCam();earthG.updateMatrixWorld(true);
 U.sun.value.copy(SUNW);
 updStates(t);
 if(mode==='home'&&act===2)$$('#homeRcp .rw').forEach((r,j)=>{if(!r.classList.contains('in')&&t-rcpT0>.35+j*.32){r.classList.add('in');if(j<4)ripple(KY)}});
 const ef=1-Math.exp(-dt*6);
 pins.forEach(P=>{P.em+=(emT(P.i)-P.em)*ef;tmp.copy(P.p).applyMatrix4(spin.matrixWorld);const nw=tmp.clone().sub(earthG.position).normalize();P.fa=smooth(clamp((nw.dot(tmp.negate().add(cam.position).normalize())-.04)/.3));if(!P.g.visible)return;const a=P.em*P.fa;P.mS.opacity=a;P.g.children.forEach(c=>{if(c!==P.hb)c.visible=a>.02&&(c===P.rd?!P.v:c===P.st||c===P.hd||c===P.rs?P.v:true)});const q=(t*.55+P.ph)%1,m=P.v?P.rs:P.rd;m.scale.setScalar(1+q*(P.v?.7+.5*SEV[P.i].l:.6));m.material.opacity=(P.v?.85:.6)*(1-q*.85)*a});
 FX.forEach(F=>{const P=pins[F.i],a=(P.c>0?1:0)*P.em*Math.max(.35,P.fa||0)*U.dim.value;F.g.visible=a>.02&&!warOn;if(F.g.visible)F.upd(t,a,dt)});
 const w4=mode==='home'?(steps[4]._o||0):0;glows.forEach(G=>{G.m.opacity=fol.includes(G.cc)?w4*.75*(.8+.2*Math.sin(t*1.6)):0});
 rip.forEach(R=>{if(!R.g.visible)return;const q=(t-R.t0)/R.dur;if(q>=1){R.g.visible=false;return}R.m.scale.setScalar(.02+q*R.max);R.m.material.opacity=Math.pow(1-q,1.6)*.9});
 drawLabels();drawWF();placeCard();warUpd(t,dt);placeEv();drawRing();if(mode==='cabin')LEGS.upd(t);rd.render(sc,cam);if(mode==='cabin'){wallVis();css.render(sc,cam);amb(t)}});
HK.cabin=true;HK.mode=()=>mode;HK.still=()=>!tw&&view==='access';
cam.aspect=innerWidth/innerHeight;size();route();ovRoute();onScroll();measure();
/* text boxes change height once the web fonts arrive; measure again so labels keep clear of them */
const refit=()=>{onScroll();measure();tkW=0;if(mode==='cabin'&&flatK&&!tw){unsettle();snap(viewPose(view));settle()}};
if(document.fonts)document.fonts.ready.then(refit);addEventListener('load',refit);
}
/* the cabin lamp stays put and you move: laminate, glass and vinyl catch it where you point; at rest the glint drifts slowly across the wall.
   --lx/--ly are registered as non-inherited, so only the glossy element itself restyles */
{const WL=['wBoard','wCons','wShelf'].map(id=>document.getElementById(id)).filter(Boolean),GL='.pn,.tkr,.rdo>b',RM=matchMedia('(prefers-reduced-motion: reduce)');
 let px=0,py=0,pt=-1e9,cx=null,cy=null,last=0;const els=new Map();WL.forEach(w=>els.set(w,[...w.querySelectorAll(GL)]));
 addEventListener('pointermove',e=>{if(e.pointerType==='mouse'){px=e.clientX;py=e.clientY;pt=performance.now()}},{passive:true});
 const tick=t=>{requestAnimationFrame(tick);if(t-last<70||document.hidden)return;last=t;
  for(const w of WL){const r=w.getBoundingClientRect();if(!r.width||r.bottom<0||r.top>innerHeight||r.right<0||r.left>innerWidth||!w.classList.contains('on'))continue;
   let tx,ty;if(t-pt<2500&&px>=r.left&&px<=r.right&&py>=r.top&&py<=r.bottom){tx=px;ty=py}
   else{const k=RM.matches?0:t/1000;tx=r.left+r.width*(.32+.2*Math.sin(k*.19));ty=r.top+Math.min(r.height,innerHeight)*(.16+.1*Math.sin(k*.13+1))}
   if(cx===null){cx=tx;cy=ty}cx+=(tx-cx)*.3;cy+=(ty-cy)*.3;
   for(const el of els.get(w)){const b=el.getBoundingClientRect();if(!b.width||b.bottom<0||b.top>innerHeight)continue;el.style.setProperty('--lx',((cx-b.left)/b.width).toFixed(3));el.style.setProperty('--ly',((cy-b.top)/b.height).toFixed(3))}}};
 requestAnimationFrame(tick)}
}

};
