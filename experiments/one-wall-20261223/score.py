"""An original rhythmic score for two unpitched surfaces.
Pulse is 280 ms. Entries and departures are composed, not reactive.
"""
PULSE=.28
RATE=32000
DURATION=28.0
A=((0,.88),(2,.46),(3,.63),(6,.31))
B=((0,.74),(1,.37),(3,.60))

def events():
    e=[]
    # A's asymmetric 2+1+3+1 gesture establishes its own recurrence.
    for start in range(0,70,7):
        for offset,weight in A:
            e.append((start+offset,'near',weight*(.92 if start in (21,49) else 1)))
    # B enters between A's phrases. Five-pulse recurrence never resets A.
    for start in range(12,67,5):
        for offset,weight in B:
            e.append((start+offset,'behind',weight))
    # A long break, then A takes up B's rhythm. Not a loop or an ABA return.
    for offset,weight in B:
        e.append((77+offset,'near',weight*.85))
    for offset,weight in B[:2]:
        e.append((82+offset,'near',weight*.54))
    e.append((91,'behind',.24))
    return sorted(e)
