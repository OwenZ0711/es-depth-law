/ ## ofi
/ Event-level order-flow imbalance (Cont, Kukanov & Stoikov 2014; Xu, Gould & Howison 2019).
/ bp,bs,ap,az: bid price, bid size, ask price, ask size - one item per book event.
/ Items are atoms (best level) or M-vectors (levels 1..M): q arithmetic is atomic,
/ so the same three-case rule runs on nested columns without `each`.
ofi:{[bp;bs;ap;az]
 pbp:(1#bp),-1_bp; pbs:(1#bs),-1_bs; pap:(1#ap),-1_ap; paz:(1#az),-1_az;
 w:(bs*bp>pbp)+((bs-pbs)*bp=pbp)-pbs*bp<pbp;      / bid side: dW
 v:(az*ap<pap)+((az-paz)*ap=pap)-paz*ap>pap;      / ask side: dV
 w-v}

/ ## chunk
/ One half-hour of one contract, computed where the data lives (server side).
/ Returns one row per 10-second bar: M-level OFI, the same restricted to non-price-changing events, event count,
/ book state at the bar open, depth averaged over ten 1-second as-of samples, and signed trade flow.
/ Events are assigned to bars by `xbar`, so bar k holds the events with t_{k-1} <= time < t_k.
/ ofi: the function above (shipped as an argument); d: date; s: contract; M: book levels; a: chunk start
chunk:{[ofi;d;s;M;a]
 b:a+0D00:30;
 / the 30 s before a seed the previous book state for the first event and the first as-of sample
 t:select time,bp:bprice,bs:bsize,ap:aprice,az:asize from book where date=d,sym=s,time within (a-0D00:00:30;b-1);
 / a half hour with no book event at all would return no rows and shorten the day without notice, so stop
 if[0=count t;'"no book event in the chunk or in the 30 s before it"];
 / without a seed event the first as-of sample would fall back on a later event, so stop instead
 if[a<=first t`time;'"no book event in the 30 s before the chunk start"];
 if[M<10;t:update bp:M#'bp,bs:M#'bs,ap:M#'ap,az:M#'az from t];
 t:update e:ofi[bp;bs;ap;az] from t;
 t:update npc:(bp[;0]=prev bp[;0])&ap[;0]=prev ap[;0] from t;
 o:select ofi:sum e,ofinpc:sum npc*e,nev:count i by time:0D00:00:10 xbar time from t where time>=a;
 g:a+0D00:00:01*til 1800;                          / 1-second grid
 i:0|t[`time] bin g;                               / last event at or before each grid second
 st:([]time:g;bid:t[`bp][i;0];ask:t[`ap][i;0];b1:t[`bs][i;0];a1:t[`az][i;0];dM:avg each (t[`bs] i),'t[`az] i);
 x:select bid:first bid,ask:first ask,b1:first b1,a1:first a1,dep1:avg .5*b1+a1,depM:avg dM,tick1:avg .25=ask-bid by time:0D00:00:10 xbar time from st;
 tr:select ti:sum size*(side=`BUY)-side=`SELL,vol:sum size*side in`BUY`SELL,unone:sum size*side=`NONE,ntr:count i by time:0D00:00:10 xbar time from trade where date=d,sym=s,time within (a;b-1),not null price;
 r:0!(x lj o) lj tr;
 r:update ofi:{[M;x]$[count x;x;M#0f]}[M] each ofi,ofinpc:{[M;x]$[count x;x;M#0f]}[M] each ofinpc,0^nev,0f^ti,0f^vol,0f^unone,0^ntr from r;
 `date`sym xcols update date:d,sym:s from r}

/ ## day
/ One contract-day: 14 half-hour chunks from 13:00 to 20:00 UTC (08:00-15:00 Chicago).
/ The 13:00-13:30 chunk is warm-up for the lagged features; the session is 13:30-20:00.
day:{[chunk;ofi;d;s;M] raze chunk[ofi;d;s;M] each d+13:00+0D00:30*til 14}

/ ## volume
/ Session volume by contract for one date; BUY+SELL only, unsigned (NONE) volume reported separately.
volume:{[d] select vol:sum size*side in`BUY`SELL,unone:sum size*side=`NONE,ntr:count i by date,sym from trade where date=d,time>=d+13:30,time<d+20:00,not null price}

/ ## features
/ Bar features, computed locally. Every lagged feature uses `prev`, so it is known at the bar open;
/ spr and qi are read from the book state at the bar open itself.
/ spr   : spread at the bar open, in ticks (the one-tick filter of the notebook uses this and nothing later)
/ dP    : mid-price change over the bar, in ticks (target, contemporaneous with OFI)
/ ad    : ex-ante L1 depth = mean depth over the 300 s before the bar opens (30 bars)
/ adM   : same for the M-level average depth;  d10,d60: 10 s and 60 s lagged depth
/ qi    : queue imbalance at the bar open;  lofi,lti: previous-bar OFI and trade imbalance
/ rv    : realised variance of the previous 30 bars;  tod: minute of day;  win: half-hour window
/ hsp   : ex-ante half-spread in ticks = mean over the 300 s before the bar opens
features:{[t]
 t:update mid:.5*bid+ask,spr:(ask-bid)%.25,ofi1:ofi[;0] from t;
 t:update dP:(next[mid]-mid)%.25 by date,sym from t;
 t:update nlf:ofi1-ti from t;
 t:update ad:prev 30 mavg dep1,adM:prev 30 mavg depM,d10:prev dep1,d60:prev 6 mavg dep1,lofi:prev ofi1,lti:prev ti,rv:prev 30 msum dP*dP,hsp:prev 30 mavg .5*spr by date,sym from t;
 t:update qi:(b1-a1)%b1+a1,win:0D00:30 xbar time,tod:"i"$time.minute from t;
 t}

/ ## flatten
/ Expand the nested M-vector columns into flat columns so the table converts to pandas:
/ ofi -> o1..oM (all events), ofinpc -> n1..nM (events that leave both best prices unchanged).
flatten:{[t]
 M:count first t`ofi;
 f:{[t;c;p;M] flip (`$p,/:string 1+til M)!flip t c};
 (delete ofi,ofinpc from t),'f[t;`ofi;"o";M],'f[t;`ofinpc;"n";M]}

/ ## olsw
/ The first-stage regression of section 7 in q: OLS of dP on ofi1 with an intercept, one row per date, contract and half-hour window.
/ slope = cov(ofi1;dP) % var ofi1 and R2 = squared correlation (cov, var and cor are population moments, so the ratio is the OLS slope).
/ The where clause is the valid-bar filter of section 6: session from 13:30 UTC, one-tick spread at the bar open, dP and lagged depth not null.
/ n: valid bars in the window;  AD: window depth, the mean of bar depth over the same valid bars
olsw:{[t] select n:count i,beta:(ofi1 cov dP)%var ofi1,r2:{x*x} ofi1 cor dP,AD:avg dep1 by date,sym,win from t where time.minute>=13:30,spr=1f,not null dP,not null ad}
