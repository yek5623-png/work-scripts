from lib import Page
def run():
    with Page('ia') as p:
        r=p.pg.evaluate("""()=>{let out=null;return 1}""")
        # 코드 문자열 확인: 비운 팀도 파일에 실리는지
        src=p.pg.content()
        assert "(v.rows.length||v.at))x[g]" in src
    return 'ok'
