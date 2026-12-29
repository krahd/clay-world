"""Original score: times in seconds, pitch in MIDI, dynamics in [0, 1]."""
DURATION = 91
EVENTS = []
def hit(t, voice, note, velocity, length=1):
    EVENTS.append((round(t, 5), voice, note, velocity, length))

def phrase(t, voice, pulse, notes, gain=1):
    # (pulse position, pitch, attack, resonance length)
    for pos, pitch, attack, length in notes:
        hit(t + pos * pulse, voice, pitch, attack * gain, length)

# A short resonant figure; the low D and E are kept in the same register
# through the first section, while the upper interval opens from F to B.
a = [(0,62,.86,1.1),(2,65,.53,.74),(3,64,.66,.64),(5,69,.76,1.15),(6,64,.40,.55)]
a2 = [(0,62,.78,1.1),(2,67,.64,.8),(3,65,.53,.65),(5,71,.78,1.25)]
a3 = [(0,62,.78,.95),(1,64,.38,.6),(3,65,.70,.8),(5,69,.64,.8),(6,71,.46,1.2)]
for j, pattern in enumerate([a,a,a2,a,a3,a2,a,a3]):
    phrase(1.2+2.1*j,'metal',.30,pattern, [1,.83,.97,.90,1,.88,.91,.73][j])
# The second voice appears first as an interruption and then pursues a
# different five-pulse phrase across the seven-pulse bar.
for t,n,v in [(8.70,50,.72),(11.10,53,.64),(13.5,52,.80),(15.00,57,.67)]:
    hit(t,'wood',n,v,.85)
b = [(0,50,.94,.68),(1,57,.43,.58),(3,52,.79,.76),(4,55,.46,.70)]
b2 = [(0,53,.86,.70),(2,60,.55,.72),(3,52,.67,.67)]
b3 = [(0,48,.89,.92),(1,55,.55,.60),(3,57,.72,.62),(4,59,.45,.62)]
for j in range(10):
    phrase(18+2.1*j,'metal',.30,[a,a2,a3,a2,a,a3,a2,a,a3,a2][j],.84 if j<5 else .92)
for j in range(14):
    phrase(18+1.5*j,'wood',.30,[b,b,b2,b,b3,b2,b,b3,b2,b,b3,b2,b3,b][j],.84 if j<7 else 1)
# Cut across both cycles. Pitch sustains over the gap; no metronomic bed.
for t,voice,n,v,l in [
    (39.0,'metal',71,.85,2.1),(39.0,'wood',48,.86,1.5),
    (40.17,'wood',52,.5,1.1),(40.9,'metal',65,.43,1.7),
    (42.5,'wood',50,.78,1.45),(43.31,'metal',64,.58,2.0),
    (46.2,'metal',62,.54,1.8),(47.7,'wood',53,.48,1.4),
    (49.1,'wood',55,.63,1.2),(49.5,'metal',67,.47,1.65)]:
    hit(t,voice,n,v,l)
# Return: the metric identities change hands. The metal carries the short
# pattern, now with pitch pairs unlike the opening. Wood makes the seven.
c = [(0,69,.78,1.0),(1,67,.40,.6),(3,71,.7,.8)]
c2 = [(0,65,.79,.8),(2,64,.54,.65),(3,69,.69,1.1),(4,67,.33,.65)]
c3 = [(0,71,.77,.9),(1,72,.45,.7),(3,69,.71,1.0)]
d = [(0,50,.94,.68),(2,53,.54,.6),(3,52,.70,.65),(5,57,.73,.75),(6,52,.38,.6)]
d2 = [(0,48,.89,.8),(2,55,.58,.65),(3,53,.67,.6),(5,59,.79,.75)]
d3 = [(0,50,.91,.8),(1,52,.38,.6),(3,55,.70,.68),(5,57,.70,.7),(6,53,.40,.6)]
for j in range(14):
    phrase(51+1.5*j,'metal',.30,[c,c2,c,c3,c2,c3,c,c2,c3,c,c2,c,c3,c2][j],1 if j<7 else .79)
for j in range(10):
    phrase(51+2.1*j,'wood',.30,[d,d2,d,d3,d2,d3,d,d2,d3,d][j],.86 if j<5 else .94)
# The hocket is now written as one line, not two cycling voices.
end = [(0,'wood',50,.86,1),(2,'metal',65,.65,1),(3,'wood',52,.74,.75),
       (5,'metal',69,.73,1),(6,'wood',55,.62,.85),(9,'metal',71,.71,1.3),
       (10,'wood',53,.68,.7),(12,'metal',67,.56,.8),(13,'metal',64,.43,.8),
       (15,'wood',50,.81,1.2),(16,'metal',62,.62,1.1),(18,'wood',57,.50,.9),
       (21,'metal',69,.67,1.4),(22,'wood',55,.55,.9),(24,'metal',65,.46,.95),
       (27,'wood',53,.53,1.2),(29,'metal',64,.44,1.45),(30,'wood',52,.37,1.3)]
for pos,voice,n,v,l in end: hit(72+pos*.36,voice,n,v,l)
hit(85.2,'wood',50,.57,2.0)
hit(85.72,'metal',62,.57,2.35)
hit(87.1,'metal',69,.31,1.75)
EVENTS.sort()
