"""Original fixed composition. Times are seconds, pitches MIDI, amplitudes relative.
Each list is an explicitly composed phrase, not a random generative performance.
"""
# Two instruments, with different resonances. Entries: (time, voice, pitch, strength, hardness, damping)
EVENTS=[]
def phrase(start,voice,notes):
    EVENTS.extend((start+t,voice,n,a,h,d) for t,n,a,h,d in notes)
# A recurring incomplete four-note figure. A second body joins at a different rate.
a=[(0,50,.76,.25,1),(1.55,57,.44,.19,1),(4.12,60,.53,.31,1),(7.7,54,.36,.15,1)]
b=[(0,62,.47,.20,1),(2.85,57,.51,.24,1),(5.2,64,.30,.13,.7)]
phrase(3,'a',a)
phrase(16,'a',[(t,n,g*.8,h,d) for t,n,g,h,d in a[:3]])
phrase(21.8,'b',b)
phrase(31,'a',[(0,50,.58,.26,1),(1.55,57,.39,.18,1),(4.12,60,.47,.27,1),(7.7,54,.28,.15,1)])
phrase(33.4,'b',[(0,62,.36,.22,1),(2.85,57,.38,.19,1),(5.2,64,.32,.15,1),(10.4,62,.18,.09,1)])
# A succession of increasingly close overlaps; neither voice becomes an accompaniment.
phrase(46,'a',[(0,50,.58,.21,1),(1.55,57,.40,.2,1),(4.12,60,.47,.26,1),(7.7,54,.34,.18,1),(10.8,57,.27,.14,.75)])
phrase(45,'b',[(0,62,.43,.25,1),(2.85,57,.42,.2,1),(5.2,64,.34,.19,1),(8.3,60,.41,.22,1),(12.7,62,.23,.13,1)])
phrase(60,'a',[(0,50,.56,.3,1),(1.55,57,.42,.2,.8),(4.12,60,.48,.27,1),(5.3,54,.27,.14,.7),(7.7,57,.35,.19,1),(9.2,60,.30,.14,1)])
phrase(60.14,'b',[(0,62,.42,.25,1),(2.85,57,.37,.19,1),(5.2,64,.35,.19,.9),(7.56,57,.36,.18,1),(9.1,60,.34,.19,1)])
# Middle: six near-coincident attacks on a common pitch, slowly exposing beating.
for t,n,g,dt in [(75,57,.45,.09),(79.8,60,.38,-.07),(85.7,57,.44,.035),(91.6,54,.31,-.04),(98.4,60,.39,.012),(105.5,57,.40,.0)]:
    phrase(t,'a',[(0,n,g,.15,1.25)])
    phrase(t+dt,'b',[(0,n,g*.83,.13,1.25)])
# The familiar figure returns incomplete, transferred to the other body.
phrase(121,'b',[(0,50,.32,.17,1),(1.55,57,.36,.20,1),(4.12,60,.41,.20,1)])
phrase(127.6,'a',[(0,54,.29,.13,1.1),(3.8,62,.24,.11,1.1)])
phrase(137,'b',[(0,50,.28,.12,1.1),(1.55,57,.24,.11,1.2)])
phrase(141.12,'a',[(0,60,.24,.1,1.3)])
# Two final contacts, ten seconds apart. Leave the shared resonance to disappear.
phrase(154,'a',[(0,57,.29,.09,1.55)])
phrase(164,'b',[(0,57,.24,.08,1.55)])
EVENTS.sort()
DURATION=186
