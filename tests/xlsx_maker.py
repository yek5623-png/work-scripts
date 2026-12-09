"""시험용 최소 .xlsx 만들기 (이름 가린 가짜 자료만). make(sheets, ...) -> bytes
sheets: [(시트이름, {"A1": 값 또는 (값, 종류)})]  종류: 's'(공유 문자열) 'inline' 'rich' 'n'(숫자) 'date'(날짜 서식 숫자) 'f'(수식 캐시) 'err' 'b'
"""
import io,zipfile
from xml.sax.saxutils import escape

def _cell(ref,v,kind,ss):
    if kind=='s':
        if v not in ss:ss.append(v)
        return f'<c r="{ref}" t="s"><v>{ss.index(v)}</v></c>'
    if kind=='inline':return f'<c r="{ref}" t="inlineStr"><is><t>{escape(v)}</t></is></c>'
    if kind=='rich':
        a,b=v;ss.append(('rich',a,b));return f'<c r="{ref}" t="s"><v>{len(ss)-1}</v></c>'
    if kind=='n':return f'<c r="{ref}"><v>{v}</v></c>'
    if kind=='date':return f'<c r="{ref}" s="1"><v>{v}</v></c>'
    if kind=='f':return f'<c r="{ref}"><f>A1+1</f><v>{v}</v></c>'
    if kind=='fnocache':return f'<c r="{ref}"><f>A1+1</f></c>'
    if kind=='err':return f'<c r="{ref}" t="e"><v>#DIV/0!</v></c>'
    if kind=='b':return f'<c r="{ref}" t="b"><v>{1 if v else 0}</v></c>'
    raise ValueError(kind)

def _split(ref):
    i=0
    while ref[i].isalpha():i+=1
    return ref[:i],int(ref[i:])

def make(sheets,date1904=False,merges=None,shared=True,stored=False,rows_limit=None):
    ss=[];sheet_xml=[]
    for name,cells in sheets:
        byrow={}
        for ref,val in cells.items():
            v,k=(val if isinstance(val,tuple) else (val,'s' if shared else 'inline'))
            byrow.setdefault(_split(ref)[1],[]).append(_cell(ref,v,k,ss))
        rows=''.join(f'<row r="{r}">{"".join(c)}</row>' for r,c in sorted(byrow.items()))
        mg=''
        if merges and name in merges:mg='<mergeCells>'+''.join(f'<mergeCell ref="{m}"/>' for m in merges[name])+'</mergeCells>'
        sheet_xml.append(f'<?xml version="1.0" encoding="UTF-8"?><worksheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main"><sheetData>{rows}</sheetData>{mg}</worksheet>')
    def si(x):
        if isinstance(x,tuple):return f'<si><r><t>{escape(x[1])}</t></r><r><rPr><b/></rPr><t>{escape(x[2])}</t></r></si>'
        return f'<si><t xml:space="preserve">{escape(x)}</t></si>'
    sst=f'<?xml version="1.0" encoding="UTF-8"?><sst xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main">{"".join(si(x) for x in ss)}</sst>'
    wb='<?xml version="1.0" encoding="UTF-8"?><workbook xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main" xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships">'+(f'<workbookPr date1904="1"/>' if date1904 else '')+'<sheets>'+''.join(f'<sheet name="{escape(n)}" sheetId="{i+1}" r:id="rId{i+1}"/>' for i,(n,_) in enumerate(sheets))+'</sheets></workbook>'
    rels='<?xml version="1.0" encoding="UTF-8"?><Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'+''.join(f'<Relationship Id="rId{i+1}" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/worksheet" Target="worksheets/sheet{i+1}.xml"/>' for i in range(len(sheets)))+'</Relationships>'
    styles='<?xml version="1.0" encoding="UTF-8"?><styleSheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main"><cellXfs count="2"><xf numFmtId="0"/><xf numFmtId="14" applyNumberFormat="1"/></cellXfs></styleSheet>'
    buf=io.BytesIO();comp=zipfile.ZIP_STORED if stored else zipfile.ZIP_DEFLATED
    with zipfile.ZipFile(buf,'w',comp) as z:
        z.writestr('[Content_Types].xml','<?xml version="1.0" encoding="UTF-8"?><Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types"/>')
        z.writestr('xl/workbook.xml',wb);z.writestr('xl/_rels/workbook.xml.rels',rels);z.writestr('xl/styles.xml',styles)
        if shared or ss:z.writestr('xl/sharedStrings.xml',sst)
        for i,x in enumerate(sheet_xml):z.writestr(f'xl/worksheets/sheet{i+1}.xml',x)
    return buf.getvalue()

def roster_cells(H,P,c0='C',r0=6):
    """제목 줄을 r0행, c0열부터 놓은 셀 사전"""
    from string import ascii_uppercase as U
    def col(i):
        s='';i+=1
        while i:i,rem=divmod(i-1,26);s=U[rem]+s
        return s
    base=U.index(c0);out={}
    for ri,row in enumerate([H]+P):
        for ci,v in enumerate(row):
            if v!='':out[f'{col(base+ci)}{r0+ri}']=v
    return out

def make_xlsb(sheets,date1904=False):
    """시험용 최소 .xlsb (엑셀 바이너리). 값 종류: 문자열→공유 문자열, int→RK, float→실수, ('날짜일련번호','date'), ('x','inl') 셀 안 문자열, ('', 'err')"""
    import struct
    def vi(n):
        b=bytearray()
        while True:
            x=n&0x7f;n>>=7
            if n:b.append(x|0x80)
            else:b.append(x);break
        return bytes(b)
    def rec(t,d=b''):return vi(t)+vi(len(d))+d
    def ws(s):return struct.pack('<I',len(s))+s.encode('utf-16le')
    ss=[];bins=[]
    for name,cells in sheets:
        byrow={}
        for ref,val in cells.items():
            c,r=_split(ref);ci=0
            for ch in c:ci=ci*26+ord(ch)-64
            byrow.setdefault(r-1,[]).append((ci-1,val))
        out=b''
        for r in sorted(byrow):
            out+=rec(0,struct.pack('<I',r)+b'\0'*13)
            for ci,val in sorted(byrow[r],key=lambda x:x[0]):
                v,k=val if isinstance(val,tuple) else (val,None)
                if k=='date':out+=rec(5,struct.pack('<IId',ci,1,v))
                elif k=='inl':out+=rec(6,struct.pack('<II',ci,0)+ws(v))
                elif k=='err':out+=rec(3,struct.pack('<IIB',ci,0,7))
                elif isinstance(v,bool):out+=rec(4,struct.pack('<IIB',ci,0,int(v)))
                elif isinstance(v,int):out+=rec(2,struct.pack('<III',ci,0,((v<<2)|2)&0xffffffff))
                elif isinstance(v,float):out+=rec(5,struct.pack('<IId',ci,0,v))
                else:
                    if v not in ss:ss.append(v)
                    out+=rec(7,struct.pack('<III',ci,0,ss.index(v)))
        bins.append(rec(129)+rec(145)+out+rec(146)+rec(130))
    wb=rec(131)+rec(153,struct.pack('<I',1 if date1904 else 0)+b'\0'*8)+rec(143)+b''.join(rec(156,struct.pack('<II',0,i+1)+ws(f'rId{i+1}')+ws(n)) for i,(n,_) in enumerate(sheets))+rec(144)+rec(132)
    rels='<?xml version="1.0" encoding="UTF-8"?><Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'+''.join(f'<Relationship Id="rId{i+1}" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/worksheet" Target="worksheets/sheet{i+1}.bin"/>' for i in range(len(sheets)))+'</Relationships>'
    sst=rec(159,struct.pack('<II',len(ss),len(ss)))+b''.join(rec(19,b'\0'+ws(s)) for s in ss)+rec(160)
    sty=rec(278)+rec(615,struct.pack('<I',1))+rec(44,struct.pack('<H',164)+ws('yyyy"년"m"월"d"일"'))+rec(616)+rec(617,struct.pack('<I',2))+rec(47,struct.pack('<HH',0,0)+b'\0'*12)+rec(47,struct.pack('<HH',0,164)+b'\0'*12)+rec(618)+rec(279)
    buf=io.BytesIO()
    with zipfile.ZipFile(buf,'w',zipfile.ZIP_DEFLATED) as z:
        z.writestr('[Content_Types].xml','<?xml version="1.0" encoding="UTF-8"?><Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types"/>')
        z.writestr('xl/workbook.bin',wb);z.writestr('xl/_rels/workbook.bin.rels',rels);z.writestr('xl/styles.bin',sty);z.writestr('xl/sharedStrings.bin',sst)
        for i,x in enumerate(bins):z.writestr(f'xl/worksheets/sheet{i+1}.bin',x)
    return buf.getvalue()
