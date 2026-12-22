import sys,pathlib,re,contextlib,io
sys.path.insert(0,'scripts')
import atlas
n=0
for g in atlas.groups:
 for k in atlas.read(g):
  sys.argv=['atlas.py','--'+g[:-1],k]
  with contextlib.redirect_stdout(io.StringIO()) as out:atlas.main()
  assert k in out.getvalue()
  n+=1
print(n,'entries checked')
for f in [pathlib.Path(p) for p in ['README.md','SKILL.md','templates/forma/README.md','studies/atlas/README.md']]+list(pathlib.Path('references/atlas').glob('*.md')):
 for u in re.findall(r'\]\(([^)]+)\)',f.read_text()):
  if '://' not in u:assert (f.parent/u.split('#')[0]).exists(),(f,u)
print('links checked')
