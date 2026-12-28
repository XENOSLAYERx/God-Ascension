import sys,time,urllib.request,re,concurrent.futures as cf
import pyarrow.parquet as pq, pyarrow.fs as fs, pyarrow as pa, pyarrow.compute as pc
theme,typ,out=sys.argv[1:4]; B=(-74.025,40.698,-73.935,40.775); t0=time.time()
S=fs.S3FileSystem(anonymous=True,region='us-west-2'); base=f'overturemaps-us-west-2/release/2026-12-16.0/theme={theme}/type={typ}/'
F=[f.path for f in S.get_file_info(fs.FileSelector(base)) if f.path.endswith('.parquet')]; print(typ,len(F),flush=True)
def scan(p):
    f=pq.ParquetFile(p,filesystem=S); m=f.metadata; g=[]; ix={m.schema.column(i).path:i for i in range(m.num_columns)}
    for r in range(m.num_row_groups):
        R=m.row_group(r); s=lambda n:R.column(ix['bbox.'+n]).statistics
        if s('xmin').min<=B[2] and s('xmax').max>=B[0] and s('ymin').min<=B[3] and s('ymax').max>=B[1]: g.append(r)
    if not g: return None
    t=f.read_row_groups(g); b=t['bbox'].combine_chunks(); 
    k=pc.and_(pc.and_(pc.less_equal(b.field('xmin'),B[2]),pc.greater_equal(b.field('xmax'),B[0])),pc.and_(pc.less_equal(b.field('ymin'),B[3]),pc.greater_equal(b.field('ymax'),B[1])))
    return t.filter(k)
with cf.ThreadPoolExecutor(16) as ex: T=[t for t in ex.map(scan,F) if t is not None and len(t)]
t=pa.concat_tables(T); pq.write_table(t,out); print(typ,len(t),t.schema.names,round(time.time()-t0),flush=True)
