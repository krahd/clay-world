from pathlib import Path
from html import escape
import sys
root=Path(__file__).resolve().parent
paras=(root/'story.txt').read_text(encoding='utf-8').strip().split('\n\n')
# Mark paragraphs of unambiguously Spanish dialogue for speech software.
# All other paragraphs are English narration or mixed-language dialogue.
starts=('“Es así, señora,','“¿Viene de la puerta?”','“No, no. La puerta','“¿Lo escucha en todos','“No sé. Yo viajo','“¿Usted dónde está?”','“No, a la otra señora','“Acá hay una señora,','“Pase, pase,','“Aquí no,','“Acá hay otro,','“¿Es ese?”','“No.”','“¿Puede salir del ascensor','“Acá estoy,','“¿Lo está haciendo ahora?”','“Estoy esperando.”','“Ahí,','“Ahí, ahora.”','“Es que ya se fue,','“Disculpe,','“Una señora, en la computadora.”')
# Only tag Spanish quotation, not English attribution or following narration.
import re
out=[]
for p in paras:
    if p.startswith(starts):
        match=re.match(r'^(“[^”]*”)(.*)$',p,flags=re.S)
        if match:
            out.append('<p><span lang="es">'+escape(match[1])+'</span>'+escape(match[2]).replace(escape('“No se lo pude mostrar.”'), '<span lang="es">'+escape('“No se lo pude mostrar.”')+'</span>')+'</p>')
            continue
    escaped=escape(p)
    for phrase in ('“Buen día.”','“No se preocupe.”'):
        escaped=escaped.replace(escape(phrase),'<span lang="es">'+escape(phrase)+'</span>')
    out.append('<p>'+escaped+'</p>')
html=(root/'template.html').read_text(encoding='utf-8').replace('@@STORY@@','\n'.join(out))
Path(sys.argv[1]).write_text(html,encoding='utf-8')
