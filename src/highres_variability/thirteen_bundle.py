"""Local ZIP64 archive with per-file hashes checked after writing."""
import hashlib
from zipfile import ZipFile
from .thirteen import CACHE,OUT,RULES,save

def main():
    files=[CACHE/'site-windows.csv.gz']
    for c in ('stations','NLD','CHE'):
        files.extend([CACHE/f'{c}.h5',CACHE/f'{c}-summary.nc'])
        if c!='stations':files.extend(CACHE/f'{c}-{k}.tif' for k in RULES)
    rows=[]
    tmp=CACHE/'session-13.tmp'
    with ZipFile(tmp,'w') as archive:
        for path in files:
            digest=hashlib.sha256()
            with path.open('rb') as src,archive.open(path.name,'w',force_zip64=True) as dst:
                while data:=src.read(1024**2):
                    digest.update(data)
                    dst.write(data)
            rows.append(dict(member=path.name,bytes=path.stat().st_size,sha256=digest.hexdigest()))
        save('manifest',rows)
        for path in sorted(OUT.glob('*.csv')):archive.write(path,'results/'+path.name)
    with ZipFile(tmp) as archive:
        for row in rows:
            with archive.open(row['member']) as stream:
                assert hashlib.file_digest(stream,'sha256').hexdigest()==row['sha256']
        for path in OUT.glob('*.csv'):assert archive.read('results/'+path.name)==path.read_bytes()
        print(len(archive.namelist()),'members verified')
    tmp.replace(CACHE/'session-13.zip')
if __name__=='__main__':main()
