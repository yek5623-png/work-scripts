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
