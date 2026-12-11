from itertools import product
from random import Random

PAIRS=(("CASTER-R42","rubber",42),("CASTER-N36","nylon",36))
TRACKS=(("TRACK-BLUE",7,4.2),("TRACK-STRICT",9,1.0))


def examples():
    rng=Random(202679)
    for pair,track in product(PAIRS,TRACKS):
        for i in range(44):
            speed=rng.randint(9,58)
            trim=round(rng.uniform(-2.5,2.5),3)
            deviation=(speed*0.118+track[1]*0.08+0.24*(pair[1]=="nylon")+0.016*pair[2]
                       -1.08*trim+0.012*speed*trim+rng.uniform(-0.42,0.42))
            yield f"RUN-{pair[0]}-{track[0]}-{i:02}",pair[0],track[0],speed,trim,round(deviation,4),i%4==0
