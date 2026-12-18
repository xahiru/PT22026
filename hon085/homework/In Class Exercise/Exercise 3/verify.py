"""Exercise the local PHP forms using only the Python standard library."""
from http.cookiejar import CookieJar
from urllib.error import HTTPError
from urllib.parse import urlencode
from urllib.request import build_opener, HTTPCookieProcessor
import re
import secrets
import sys


browser = build_opener(HTTPCookieProcessor(CookieJar()))
base = 'http://127.0.0.1:8083'


def request(path, fields=None, expected=200):
    data = urlencode(fields).encode() if fields is not None else None
    try:
        response = browser.open(base + path, data, timeout=10)
    except HTTPError as error:
        response = error
    with response:
        page = response.read().decode()
        assert response.status == expected, (path, response.status, page[:160])
        return page


def token(page):
    return re.search(r'name="token" value="([a-f0-9]+)"', page)[1]


def record_id(page, code):
    for row in page.split('</tr>'):
        if '>' + code + '<' in row:
            return re.search(r'action=edit&amp;id=(\d+)', row)[1]
    raise AssertionError('Student ID missing: ' + code)


def verify():
    args = sys.argv[1:]
    if not (args in [[], ['--keep']] or
            (len(args) == 2 and args[0] == '--resume' and re.fullmatch(r'QA-[A-F0-9]{10}', args[1]))):
        sys.exit('Use verify.py, verify.py --keep, or verify.py --resume QA-XXXXXXXXXX')

    code = args[1] if len(args) == 2 else 'QA-' + secrets.token_hex(5).upper()
    fields = dict(full_name='Test Student', student_code=code, email=code.lower()+'@example.org',
                  program='Design', study_year='1')
    if len(args) != 2:
        add = '/?action=new'
        fields['token'] = token(request(add))
        request(add, dict(fields, token='bad-token'), expected=403)
        request(add, dict(fields, study_year='9'), expected=422)
        student_id = record_id(request(add, fields), code)
        request(add, fields, expected=422)
        print('PASS  Add, list, CSRF protection, invalid year and duplicate checks')

        edit = '/?action=edit&id=' + student_id
        fields.update(token=token(request(edit)), full_name='Updated Test Student', study_year='3')
        request(edit, fields)
        if args == ['--keep']:
            print('After restarting the stack run: python verify.py --resume ' + code)
            return

    student_id = record_id(request('/'), code)
    page = request('/?action=edit&id=' + student_id)
    assert 'value="Updated Test Student"' in page and 'value="3" selected' in page
    assert 'value="' + fields['email'] + '"' in page
    print('PASS  Updated student read back from MySQL', code)
    delete = '/?action=delete&id=' + student_id
    page = request(delete)
    assert 'Updated Test Student (' + code + ')' in page
    request(delete, {'token': token(page)})
    assert '>' + code + '<' not in request('/')
    print('PASS  Deleted the test student')


if __name__ == '__main__':
    verify()
