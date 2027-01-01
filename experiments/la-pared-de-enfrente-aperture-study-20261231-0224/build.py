from pathlib import Path
P=Path(__file__).resolve().parent
parent=P.parent/'la-pared-de-enfrente-20261231-0206'/'preview.html'
if not parent.exists(): parent=P.parent.parent/'dependency'/'original.html'
s=parent.read_text()
# Replace only the aperture mask; keep exact original plates, path, cloud, timing and playback.
start=s.index(' // Mullions are negative space')
end=s.index(" k.globalCompositeOperation='source-over';\n q.clearRect",start)
original=s[start:end]
assert 'branches' in original and 'pane(u,v,w,h,tt)' in original
no_branch=original[:original.index(" k.globalCompositeOperation='destination-out'")]
plain=' // Unarticulated opening; same outer aperture and motion.\n pane(0,0,799,749,tt);\n'
for name,mask in [('without-branch',no_branch),('open-aperture',plain)]:
    out=s[:start]+mask+s[end:]
    out=out.replace('<title>La pared de enfrente</title>',f'<title>La pared de enfrente — {name}</title>')
    (P/(name+'.html')).write_text(out)
