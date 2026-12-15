import base64,gzip,json,glob
D='/home/claude/pali-glossary/nsy-iapt-site/data/'
def load(name):
    s=open(D+name).read()
    return json.loads(gzip.decompress(base64.b64decode(s)))
def shards():
    m=load.__globals__  # noqa
    import os
    n=json.load(open(D+'n-meta.json'))['shards']
    for k in range(n): yield k,load(f'n-s{k}.txt')
