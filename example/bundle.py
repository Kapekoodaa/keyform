from pathlib import Path as P
import base64
s='''<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>Tempo · Listening analytics</title><style>body{margin:0;display:grid;place-items:center;min-height:100vh;background:#e1e2dc}canvas{width:min(96vw,165vh,1600px);height:auto;box-shadow:0 12px 40px #20211928;border-radius:2% / 3.55%;touch-action:manipulation}'''
for family,file,w in [('Inter','Inter','100 900'),('Mono','SpaceMono','400')]:
 font=base64.b64encode(P('./fonts/'+file+'.ttf').read_bytes()).decode()
 s+=f'@font-face{{font-family:{family};font-weight:{w};src:url(data:font/ttf;base64,{font})}}'
s+='</style><canvas width="1600" height="900" aria-label="Tempo. Select a day, then a track to explore listening by city."></canvas><script>'+P('dashboard.js').read_text()+'\n'+P('player.js').read_text()+'</script>'
for f in P('.').glob('*-OFL.txt'):s+='<!--'+f.read_text()+'-->'
P('Tempo.html').write_text(s+'</html>')
