"""The numbers of the plan, in one place. N, the number of pairs that count, is a RULE and not a choice: always the first N of run_order.csv; goal GOAL; whatever is finished in order on the last search day, but at least BASE. N never goes above GOAL: when the goal is reached, the search stops and N is fixed. N is fixed by `later.py LIST fixn` before anybody looks at any result."""
import csv,os
GOAL,BASE=2100,600; LASTDAY=14          # days after the start of the run: no new pair starts after 24:00 UTC of this day
ALPHA=.0075          # Harvard's share of the 0.01: 0.005 + 0.0025 of Heidelberg B, which can only give a limit
MAXIMG=20000          # most pictures (true and shifted matches together) for which all 999 shifts are used; otherwise the first 599
HERE=os.path.dirname(os.path.abspath(__file__))+'/'
HOT,COOL,SLOW=104,83,50          # laptop: no ceiling of our own below the limit of the chip (99 to 100 degrees), decision of 26 December; 104 only stops a fault. The number stands HERE and not in a command line, so CODE_SHA256 and the gate cover it. All searches stop at HOT and go on below COOL; also if the clock falls under SLOW % of the nominal one, three looks in a row
def pairs():
    """the list of the plan, in search order (run_order.py)"""
    return list(csv.DictReader(open(HERE+'run_order.csv')))
def site(r): return 'NM' if 'NM' in r['site1'] else r['site1']
def mix(names):
    """share of each site among the pairs that count"""
    p=[r for r in pairs() if r['name'] in set(names)] or pairs()[:BASE]; return {k:sum(site(r)==k for r in p)/len(p) for k in('NM','Bloemfontein','Oak Ridge')}
SIXTY=(('NM',27),('Bloemfontein',26),('Oak Ridge',7))          # the 60 pairs with hidden flashes come from the first 600, which are always searched; shared out like those 600
def count(done,failed):
    """done: names with a result; failed: names given up after three tries. -> N = pairs tried in unbroken order from the start"""
    n=0
    for r in pairs():
        if r['name'] not in done and r['name'] not in failed: break
        n+=1
    return n
