#!/usr/bin/env python3
"""Validate an ArchiMate Open Exchange file with the ITB EIRA validator (SOAP web service).

    python3 itb_validate.py SAT_exchange.xml [type ...]

Default types: sat_completeness_basic.latest and sat_completeness_complete.latest.
Use '.latest': on 12 Dec 2026 the '.7_0_0' option had no rules configured and passed anything.
"""
import base64, html, re, sys, urllib.request

URL = 'https://www.itb.ec.europa.eu/eira/api/validation'


def validate(path, typ):
    b = base64.b64encode(open(path, 'rb').read()).decode()
    body = ('<soapenv:Envelope xmlns:soapenv="http://schemas.xmlsoap.org/soap/envelope/" xmlns:v1="http://www.gitb.com/vs/v1/" '
            'xmlns:v11="http://www.gitb.com/core/v1/"><soapenv:Header/><soapenv:Body><v1:ValidateRequest><sessionId>t</sessionId>'
            f'<input name="xml" embeddingMethod="BASE64"><v11:value>{b}</v11:value></input>'
            f'<input name="type" embeddingMethod="STRING"><v11:value>{typ}</v11:value></input>'
            '</v1:ValidateRequest></soapenv:Body></soapenv:Envelope>')
    req = urllib.request.Request(URL, body.encode(), {'Content-Type': 'text/xml;charset=UTF-8'})
    s = urllib.request.urlopen(req, timeout=290).read().decode()
    result = (re.search(r'<ns\d:result>([A-Z]+)<', s) or [None, '?'])[1]
    counters = {k: int(v) for k, v in re.findall(r'<ns\d:nr(Of\w+)>(\d+)<', s)}
    items = re.findall(r'<ns\d:(error|warning|info)\b[^>]*>.*?<ns\d:description>(.*?)</ns\d:description>', s, re.S)
    return result, counters, [(k, html.unescape(d)) for k, d in items]


if __name__ == '__main__':
    path = sys.argv[1]
    types = sys.argv[2:] or ['sat_completeness_basic.latest', 'sat_completeness_complete.latest']
    bad = 0
    for t in types:
        result, counters, items = validate(path, t)
        print(f'== {t}: {result} {counters}')
        for k, d in items:
            print(f'   {k}: {d[:220]}')
        bad += result != 'SUCCESS'
    sys.exit(1 if bad else 0)
