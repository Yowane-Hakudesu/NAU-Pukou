"""Apply face-level separation to the known campus SMD exports and recompile.
Run before packaging, after the final sun bake. Original SMD files stay intact.
"""
from build_config import *
from concurrent.futures import ThreadPoolExecutor
import hashlib, re

PATCH=DEV/'sandbox_smd'
def compile_part(entry):
    name, job = entry
    raw=(SMD/(name+'.smd')).read_bytes()
    if hashlib.sha256(raw).hexdigest()!=job['sha256']:
        raise ValueError(f'{name}: geometry changed, recheck the contact faces')
    lines=raw.decode('ascii').splitlines()
    start=lines.index('triangles')+1
    for triangle,material,delta in job['faces']:
        i=start+4*triangle
        assert lines[i]==material and abs(delta)<1
        for v in range(i+1,i+4):
            fields=lines[v].split()
            fields[3]=f'{float(fields[3])+delta:.5f}'
            lines[v]=' '.join(fields)
    (PATCH/(name+'.smd')).write_bytes(('\n'.join(lines)+'\n').encode('ascii'))
    qc=PATCH/(name+'.qc')
    shutil.copy2(SMD/qc.name,qc)
    log,code,_=call('studiomdl',qc,cwd=PATCH,log='separate_'+name,timeout=180)
    assert 'completed "' in log.lower() and not code, name
    for ext in ('mdl','vvd','dx90.vtx','dx80.vtx'):
        assert (MODELS/(name+'.'+ext)).is_file()
    return len(job['faces'])

def texture_pass():
    # Trilinear transitions for the baked terrain, roofing and tileable grain.
    for vtf in TEXTURES.glob('*.vtf'):
        if not re.fullmatch(r'ground\d\d|wall\d\d|lawn|roof_dark|grain|sun_\d\d|plaza_slab',vtf.stem):
            continue
        with vtf.open('r+b') as f:
            head=f.read(80)
            assert head[:4]==b'VTF\0' and head[56]>1
            flags=struct.unpack_from('<I',head,20)[0]
            f.seek(20)
            f.write(struct.pack('<I',flags|2|16))
        vmt=vtf.with_suffix('.vmt')
        if vmt.exists():
            data=vmt.read_text(encoding='utf8')
            strength='.29' if vtf.stem.startswith('ground') else '.10'
            if not vtf.stem.startswith('sun_'):
                data=re.sub(r'("\$detailblendfactor"\s+)"[^"]+"',r'\1"'+strength+'"',data)
            vmt.write_bytes(data.encode('utf8'))

if __name__=='__main__':
    init()
    PATCH.mkdir(exist_ok=True)
    group=json.loads((SRC/'sandbox_surfaces.json').read_text('utf8'))
    with ThreadPoolExecutor(max_workers=3) as pool:
        print('Separated',sum(pool.map(compile_part,group.items())),'faces in',len(group),'models',flush=True)
    texture_pass()
