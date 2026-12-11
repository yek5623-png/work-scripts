"""v1.13 근태 이슈: 긴조에서는 메뉴 숨김, 인앱에서 사유 칸·식사 초과 (이름은 모두 가짜)"""
from lib import *

def run():
    with Page('gj') as p:
        assert not p.pg.is_visible('#nav-emp [data-view="att"]')
        assert p.pg.evaluate("getComputedStyle(document.querySelector('[data-view=att]')).display")=='none'
        assert not p.errors,p.errors
    with Page('ia') as p:
        pg=p.pg;pg.wait_for_timeout(2500)
        pg.evaluate("document.querySelector('#side button[data-app=inapp][data-view=att]').click()");pg.wait_for_timeout(800)
        assert pg.is_visible('#side button[data-app=inapp][data-view=att]')
        f=pg.frame_locator('iframe[title="인앱 화면"]')
        f.locator('#at-id').fill('cssp-test01');f.locator('#at-name').fill('가상일');f.locator('#at-kind').select_option('식사 초과')
        f.locator('#at-time').fill('10분');f.locator('#at-reason').fill('통화가 길어짐');f.locator('#at-add').click();pg.wait_for_timeout(500)
        row=f.locator('#at-rows').inner_text();assert '식사 초과' in row and '10분' in row and f.locator('#at-rows input.at-why-in').input_value()=='통화가 길어짐',row
        cards=f.locator('#at-cards').inner_text();assert '식사 초과' in cards,cards
        assert not p.errors,p.errors
    return 'ok'
if __name__=='__main__':print(run())
