"""모든 시험을 순서대로 실행합니다.  사용: python3 tests/run_all.py   (코드 수정·빌드 뒤, 커밋 전에 실행)"""
import importlib,sys,os,traceback
sys.path.insert(0,os.path.dirname(__file__))
ok=True
for name in sorted(f[:-3] for f in os.listdir(os.path.dirname(__file__)) if f.startswith('test_') and f.endswith('.py')):
    try:
        m=importlib.import_module(name)
        r=m.run('gj') if name=='test_boot' else m.run()
        if name=='test_boot':r=r+' / '+m.run('ia')
        print('PASS',name,r)
    except Exception:
        ok=False;print('FAIL',name);traceback.print_exc(limit=3)
sys.exit(0 if ok else 1)
