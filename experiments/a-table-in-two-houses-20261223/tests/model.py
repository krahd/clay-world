from pathlib import Path
import sys,xml.etree.ElementTree as ET,hashlib
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'tools'))
from draw import PRINTS,ALTS
assert len(PRINTS)==len(ALTS)==4
hashes=[]
for make,alt in zip(PRINTS,ALTS):
 a=make();assert a==make(); tree=ET.fromstring(a);assert tree.attrib['viewBox']=='0 0 960 650';assert len(alt)>20
 assert all(not any(k in e.tag.lower() for k in ['script','foreignobject','image']) for e in tree.iter())
 hashes.append(hashlib.sha256(a.encode()).hexdigest())
assert len(set(hashes))==4
print('Four distinct deterministic original SVGs, valid XML, no embedded scripts or images')
