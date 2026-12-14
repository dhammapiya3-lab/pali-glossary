import re,html,unicodedata
BLK=re.compile(r'<(h[1-6]|p|li|dt|ph3)\b[^>]*>',re.I)
def units_of(s):
    s=unicodedata.normalize('NFC',s).replace('\xa0',' ');s=re.sub(r'(?is)<head.*?</head>','',s)
    ms=list(BLK.finditer(s));out=[]
    for i,m in enumerate(ms):
        end=ms[i+1].start() if i+1<len(ms) else len(s)
        t=html.unescape(re.sub(r'<[^>]+>','',re.sub(r'<br\s*/?>',' / ',s[m.end():end],flags=re.I)));t=re.sub(r'\s+',' ',t).strip(' /')
        if t: out.append((m.group(1).lower(),t))
    return out
def key(t): return re.sub(r'[^က-႟]','',t).replace('သြ','ဩ')
