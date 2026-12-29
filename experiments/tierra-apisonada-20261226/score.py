"""Original score for Tierra apisonada. Twelve subdivisions per measure.
All phrase cells, tempo, orchestration and pitches are composed here.
"""
# Entries (subdivision, amplitude, pitch in MIDI where relevant).
SKIN=[[(0,.87),(4,.28),(6,.68),(9,.48)],[(0,.79),(3,.29),(6,.76),(10,.38)],[(0,.89),(4,.34),(7,.68),(9,.44)],[(0,.78),(3,.40),(6,.59),(8,.29),(11,.37)]]
WOOD=[[(2,.56),(5,.38),(8,.60),(11,.37)],[(2,.47),(4,.34),(8,.68),(10,.30)],[(1,.36),(5,.52),(8,.62),(11,.40)],[(2,.51),(5,.35),(7,.60),(10,.46)]]
METAL=[[(1,.55,62),(5,.38,69),(9,.61,65)],[(1,.49,62),(4,.40,67),(8,.60,65),(11,.28,60)],[(1,.59,62),(5,.37,69),(9,.62,64)],[(2,.49,60),(6,.41,67),(10,.52,62)]]
# Central episode: longer melody, rhythm no longer a simple loop.
CENTRE=[[(0,.63,57),(7,.40,65)],[(2,.55,60),(10,.33,64)],[(4,.62,62)],[(1,.43,65),(8,.52,60)],[(0,.64,57),(5,.35,69)],[(3,.54,67),(9,.38,64)],[(0,.55,65),(7,.45,62)],[(5,.40,60)]]
RETURN=[[(0,.61,62),(5,.41,65),(8,.51,69)],[(1,.51,60),(4,.44,64),(9,.57,67)],[(0,.65,62),(5,.44,65),(9,.48,69)],[(2,.49,60),(6,.38,64),(10,.56,62)]]

def score():
    events=[]; bars=[]; t=0
    for b in range(48):
        # Gradual change of breath, not a metronomic splice.
        step=.253 + .010*max(0,1-abs(b-24)/12) -.009*max(0,1-abs(b-38)/9)
        bars.append(t)
        k=b%4
        def put(kind, pattern, scale=1.,shift=0.,octave=0):
            for i,e in enumerate(pattern):
                s,a,*p=e
                if 0<=s+shift<12:
                    # Repeatable microtiming, preserving score's accent relationships.
                    d=0 if s==0 else .005*((b*7+i*3+len(kind))%5-2)
                    events.append((round(t+(s+shift)*step+d,6),kind,round(a*scale,4),p[0]+octave if p else 0))
        if b<4:
            put('skin',SKIN[k],.75+.065*b)
            if b>=2: put('wood',WOOD[k][:2],.60)
        elif b<12:
            put('skin',SKIN[k]);put('wood',WOOD[k],.83)
            put('metal',METAL[k],.83 if b<8 else 1.)
            if b in (7,11): put('low',[(11,.53,45)])
        elif b<20:
            # Wood stays anchored while the skin starts to answer across the beat.
            put('skin',[(0,.72),(5,.39),(8,.70),(10,.35)] if k%2==0 else [(1,.58),(4,.38),(7,.79),(11,.35)])
            put('wood',WOOD[k]);put('metal',METAL[k],.93)
            put('low',[(0,.57,45),(6,.40,48)] if k in (0,2) else [(3,.54,43)])
            if k==3: put('brush',[(10,.55)])
        elif b<28:
            # The pitched line emerges from the decay of the percussive phrase.
            put('metal',CENTRE[b-20],.96)
            if b in (20,22,24,27): put('skin',[(0,.48)])
            if b in (21,23,26): put('wood',[(8,.30)])
            put('low',[(0,.43,[45,43,41,45,45,48,41,43][b-20])])
            if b in (20,23,25): put('brush',[(6,.44)])
        elif b<36:
            put('wood',WOOD[(k+1)%4],.87)
            put('skin',[(0,.83),(3,.31),(7,.65),(10,.44)] if k!=3 else [(0,.77),(5,.60),(9,.49)])
            put('metal',RETURN[k]);put('low',[(0,.57,45 if k!=2 else 41),(8,.37,48)])
            if k in (1,3): put('metal',[(11,.23,74)])
        elif b<44:
            # Fullest texture, then the top of the texture drops away.
            put('wood',WOOD[k],.87 if b<40 else .65);put('skin',SKIN[k],1.)
            put('low',[(0,.61,[45,43,41,43][k]),(6,.32,45)])
            if b<40:
                put('metal',RETURN[k],1.07);put('metal',[(3,.27,74),(11,.34,72 if k%2 else 76)])
            elif b<42: put('metal',RETURN[k][:2],.68)
            if b==39: put('brush',[(8,.60)])
        else:
            endings=[[(0,.71),(4,.25),(6,.48)],[(0,.57),(6,.38)],[(0,.41),(7,.23)],[(0,.36)]]
            put('skin',endings[b-44]);
            if b==44: put('wood',[(2,.35),(8,.30)])
            if b==45: put('metal',[(5,.40,65)])
            if b==46: put('low',[(0,.43,45)])
            if b==47: put('metal',[(3,.36,62)])
        t+=12*step
    return sorted(events),bars,t+2.6
