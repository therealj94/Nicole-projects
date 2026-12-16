import json,subprocess,sys
d=json.load(open(sys.argv[1]))
order=['tLCeeljQqX2ZJb150LbJ','GN0ODubkMAIMxTJ2sey8','W4rs5rWpJzyf8yiuOUGG','Uq0b15ltVZ3c0zuti3tp','cpWuIgCmnDbB1FgoCytW','j6mwQBeLvNxedSVMKBDb','7j7GeulJY6UXiOrmtJFc','9p6UTNtQg9cHfBKjTvMC','K1mz7KnngKDfBJKlmCsg','0uivEPzyndyiN9IoAgU8','89mjWGEN5CTGVmX6kwQh','eMxADNYr2krgAn6iueN7','AmkTUXaiXFlQjL8xJpuA','E1OBA43OALRz7uADKYCT','SgISCr2uDnJnO2NYTSL2']
print('done',d.get('all_completed'),'fail',d.get('has_failures'))
for g in d.get('generations',[]):
    if g['status']!='completed': print(g['id'],g['status'],g.get('failure_reason'))
links={l['generation_id']:l['download_url'] for l in d.get('generation_links',[])}
import os
for i,s in enumerate(order):
    f=f'clips/t{i:02d}.mp4'
    if s in links and not os.path.exists(f): subprocess.run(['curl','-s','-o',f,links[s]]); print('got',f)
