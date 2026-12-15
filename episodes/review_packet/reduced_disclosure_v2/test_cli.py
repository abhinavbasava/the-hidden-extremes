"""Synthetic real-process integration tests; never load real review files."""
import csv, datetime as dt, hashlib, io, json, os, pathlib, subprocess, tempfile
P=pathlib.Path(__file__).resolve().parent
TODAY=dt.datetime.now(dt.timezone.utc).date().isoformat()
YESTERDAY=(dt.date.fromisoformat(TODAY)-dt.timedelta(days=1)).isoformat()
def digest(p): return hashlib.sha256(p.read_bytes()).hexdigest()
def write(p, rows):
    with p.open('w',encoding='utf-8',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
def fixture(root):
    R,A,B,F,M=[],[],[],[],[]
    for i in range(1,57):
        e=f'E{i:03}';west=i<=52;decision='keep' if west else 'exclude';ground='yes' if west else 'unclear';family='R_'+e if west else ''
        r=dict(episode_id=e,region='West' if west else 'Southeast',states='Synthetic',start='2020-01-01',end='2020-01-03',family_id=f'F{i}')
        R.append(r)
        for rows,initials in [(A,'AA'),(B,'BB')]:
            x=dict(r,research_query='fixture',independent_decision=decision,reason='Synthetic, "quoted"\nreview',surface_smoke_evidence=ground,alternative_sources_checked='fixture',review_date=YESTERDAY,initials=initials,proposed_family=family,boundary_request='none' if west else '',boundary_request_details='',family_link_basis='fixture',family_uncertainty='fixture',evidence_status='supported' if west else 'scope_only',prior_outcome_exposure_disclosed='none',ai_assistance_disclosed='fixture',search_log='fixture',competing_source_assessment='fixture',measurement_quality_notes='fixture')
            for k in ['ground_start_support','ground_middle_support','ground_end_support','geographic_edge_support','transport_support']:x[k]='supported'
            for j in (1,2):
                for k,v in dict(url=f'https://example.org/fixture/{j}' if west else '',title='fixture',evidence_chain=f'chain{j}',access_date=YESTERDAY,locator='fixture',evidence_type='surface' if j==1 else 'transport',date_and_location_match='fixture',observation_scope='fixture').items():x[f'source_{j}_{k}']=v
            rows.append(x)
        F.append(dict(episode_id=e,final_decision=decision,final_family=family,resolution_reason='Fixture family resolution',resolution_date=TODAY,reviewer_A_initials='AA',reviewer_B_initials='BB',boundary_resolution='none'))
        urls='https://example.org/fixture/1 https://example.org/fixture/2' if west else ''
        M.append(dict(r,family_id=family if west else r['family_id'],decision=decision,decision_reason='fixture',reviewer_A=decision,reviewer_B=decision,agreement='yes',ground_consistent=ground,resolved_note=TODAY+' Fixture family resolution',reviewer_A_signed=YESTERDAY+' AA',reviewer_B_signed=YESTERDAY+' BB',reviewer_A_source_urls=urls,reviewer_B_source_urls=urls,source_urls=urls))
    paths={k:root/(k+'.csv') for k in 'RABFM'}
    for k,rows in zip('RABFM',[R,A,B,F,M]):write(paths[k],rows)
    paths.update(LA=root/'LA.json',LB=root/'LB.json')
    return paths

def invoke(p,mode,override=None):
    args={'lockA':['lock',p['R'],p['A'],'A',p['LA']], 'lockB':['lock',p['R'],p['B'],'B',p['LB']], 'compare':['compare',p['R'],p['A'],p['B'],p['LA'],p['LB']], 'final':['final',p['R'],p['A'],p['B'],p['LA'],p['LB'],p['F'],p['M']]}[mode]
    return subprocess.run(['node',str(P/'review_gate_cli.mjs'),*map(str,override or args)],capture_output=True,text=True,timeout=10)
def ok(r): assert r.returncode==0, r.stderr[:500]+r.stdout[:500];return r

def refuse(r): assert r.returncode!=0 and 'FINAL STRUCTURAL PASS' not in r.stdout, f'accepted: {r.stdout[:160]}';return r

def locks(p):ok(invoke(p,'lockA'));ok(invoke(p,'lockB'))
def mutate(p,k,field,value):
    with p[k].open(newline='',encoding='utf-8') as f:rows=list(csv.DictReader(f))
    rows[0][field]=value;write(p[k],rows)
def change_lock(p,k,field,value):
    z=json.loads(p[k].read_text());z[field]=value;p[k].write_text(json.dumps(z,indent=2)+"\n")

def run_suite():
    results=[]
    def case(name,fn):
        with tempfile.TemporaryDirectory(prefix='tsa-synthetic-') as tmp:
            p=fixture(pathlib.Path(tmp))
            try:fn(p);results.append(dict(name=name,passed=True))
            except Exception as e:results.append(dict(name=name,passed=False,detail=str(e)[:600]))
    def happy(p):
        locks(p);z=json.loads(p['LA'].read_text());assert z['review_sha256']==digest(p['A']) and z['roster_sha256']==digest(p['R']); c=ok(invoke(p,'compare'));assert 'COMPARE ONLY' in c.stdout and 'FINAL STRUCTURAL PASS' not in c.stdout;f=ok(invoke(p,'final'));assert digest(p['M']) in f.stdout and 'FINAL STRUCTURAL PASS' in f.stdout
    case('full lock/compare/final and independent SHA256 check',happy)
    def overwrite(p):
        locks(p);before=p['LA'].read_bytes();refuse(invoke(p,'lockA'));assert p['LA'].read_bytes()==before
    case('existing lock cannot be overwritten',overwrite)
    def post(p,k,fn,mode='compare'):
        locks(p);fn(p[k]);refuse(invoke(p,mode))
    for k in ['A','B','R']:
        case(f'{k} byte tamper after lock',lambda p,k=k:post(p,k,lambda f:f.write_bytes(f.read_bytes().replace(b'Synthetic',b'Changed!!',1))))
        case(f'{k} line-ending change after lock',lambda p,k=k:post(p,k,lambda f:f.write_bytes(f.read_bytes().replace(b'\r\n',b'\n'))))
    case('truncated review',lambda p:post(p,'A',lambda f:f.write_bytes(f.read_bytes()[:100])))
    case('missing review',lambda p:post(p,'B',lambda f:f.unlink()))
    case('missing lock',lambda p:post(p,'LA',lambda f:f.unlink()))
    case('malformed JSON lock',lambda p:post(p,'LA',lambda f:f.write_text('{bad')))
    case('null JSON lock',lambda p:post(p,'LA',lambda f:f.write_text('null')))
    for field,value in [('role','B'),('version',3),('review_sha256','0'*64),('roster_sha256','0'*64),('locked_utc','not-a-date'),('locked_utc','2099-01-01T00:00:00.000Z'),('unexpected','value')]:
        case('lock mutation '+field+' '+str(value)[:12],lambda p,f=field,v=value:(locks(p),change_lock(p,'LA',f,v),refuse(invoke(p,'compare'))))
    case('swapped reviewer locks',lambda p:(locks(p),refuse(invoke(p,'compare',['compare',p['R'],p['A'],p['B'],p['LB'],p['LA']]))))
    case('malformed review before lock',lambda p:(p['A'].write_text('a,a\n1,2'),refuse(invoke(p,'lockA')),assert_missing(p['LA'])))
    case('invalid UTF8 before lock',lambda p:(p['A'].write_bytes(p['A'].read_bytes().replace(b'fixture',b'\xfffixture',1)),refuse(invoke(p,'lockA')),assert_missing(p['LA'])))
    case('NUL in free text before lock',lambda p:(mutate(p,'A','reason','fixture\x00text'),refuse(invoke(p,'lockA')),assert_missing(p['LA'])))
    case('bad role',lambda p:refuse(invoke(p,'lockA',['lock',p['R'],p['A'],'C',p['LA']])))
    case('bad argument count',lambda p:refuse(invoke(p,'lockA',['lock',p['R']])))
    case('missing input',lambda p:(p['R'].unlink(),refuse(invoke(p,'lockA'))))
    case('directory input',lambda p:(p['A'].unlink(),p['A'].mkdir(),refuse(invoke(p,'lockA'))))
    if os.name=='posix':
        def mode(p):
            locks(p);assert p['LA'].stat().st_mode & 0o077==0,oct(p['LA'].stat().st_mode & 0o777)
        case('lock owner-only permissions on POSIX',mode)
        def symlink_output(p):
            target=p['LA'].parent/'target.json';target.write_text('untouched');p['LA'].symlink_to(target);refuse(invoke(p,'lockA'));assert target.read_text()=='untouched'
        case('output symlink cannot overwrite target',symlink_output)
        def symlink_input(p):
            original=p['A'].with_name('original.csv');p['A'].rename(original);p['A'].symlink_to(original);refuse(invoke(p,'lockA'))
        case('input symlink rejected',symlink_input)
    for k,field,val in [('M','decision','exclude'),('M','reviewer_A_signed','fake'),('M','family_id','R_E999'),('M','source_urls','https://example.org/other'),('F','reviewer_B_initials',''),('F','resolution_date','2099-01-01'),('F','boundary_resolution','pending')]:
        case(f'final mutation {k}.{field}',lambda p,k=k,f=field,v=val:(locks(p),mutate(p,k,f,v),refuse(invoke(p,'final'))))
    def duplicate_json(p):
        locks(p);z=p['LA'].read_text();p['LA'].write_text(z.replace('"version": 2','"version": 9, "version": 2'));refuse(invoke(p,'compare'))
    case('duplicate JSON key refused',duplicate_json)
    case('canonical lock predates review',lambda p:(locks(p),change_lock(p,'LA','locked_utc','2000-01-01T00:00:00.000Z'),refuse(invoke(p,'compare'))))
    case('empty review before lock',lambda p:(p['A'].write_bytes(b''),refuse(invoke(p,'lockA')),assert_missing(p['LA'])))
    case('UTF8 BOM is valid and hashed',lambda p:(p['A'].write_bytes(b'\xef\xbb\xbf'+p['A'].read_bytes()),happy(p)))
    case('oversized input rejected',lambda p:(p['A'].write_bytes(b'x'*(16*1024*1024+1)),refuse(invoke(p,'lockA')),assert_missing(p['LA'])))
    case('lock output cannot alias input',lambda p:refuse(invoke(p,'lockA',['lock',p['R'],p['A'],'A',p['A']])))
    if os.name=='posix':
        def fifo(p):
            p['A'].unlink();os.mkfifo(p['A']);refuse(invoke(p,'lockA'))
        case('FIFO input refused without blocking',fifo)
    def concurrent(p):
        args=['node',str(P/'review_gate_cli.mjs'),'lock',str(p['R']),str(p['A']),'A',str(p['LA'])]
        a=subprocess.Popen(args,stdout=subprocess.PIPE,stderr=subprocess.PIPE);b=subprocess.Popen(args,stdout=subprocess.PIPE,stderr=subprocess.PIPE)
        a.communicate(timeout=10);b.communicate(timeout=10);assert sorted([a.returncode,b.returncode])==[0,1];assert json.loads(p['LA'].read_text())['review_sha256']==digest(p['A'])
    case('concurrent lock creation has exactly one winner',concurrent)
    def regenerated(p):
        locks(p);mutate(p,'A','reason','changed after original lock');p['LA'].unlink();ok(invoke(p,'lockA'));ok(invoke(p,'compare'))
    case('documented limitation: recreated lock can accept changed review',regenerated)
    return results

def assert_missing(p):assert not p.exists()
if __name__=='__main__':
    import sys
    results=run_suite();report={'node':subprocess.check_output(['node','--version'],text=True).strip(),'tests':len(results),'passed':sum(x['passed'] for x in results),'results':results}
    print(json.dumps(report,indent=2));sys.exit(0 if all(x['passed'] for x in results) else 1)
