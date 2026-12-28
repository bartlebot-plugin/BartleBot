#!/usr/bin/env python3
"""Apply the self-numbering discovery styles to a converted set of written discovery.

Usage: python3 discovery_styles.py input.docx [output.docx] [--no-responses]

For each body paragraph that opens with a typed label ("REQUEST FOR PRODUCTION NO. 7:",
"SPECIAL INTERROGATORY NO. 3:", "INTERROGATORY NO. 3:", "REQUEST FOR ADMISSION NO. 12:",
or "REQUEST NO. 4:" / "REQUEST No. 4:"), the script removes the typed label and sets the
paragraph to the RFP, Rog, or RFA style, which prints the label and number itself. Requests
are therefore numbered consecutively in document order, whatever numbers the draft carried.
Level-2 headings in the body become the Title style (centered, unnumbered).
Each request is then followed by one empty paragraph in the matching Response style
(Response - RFP, Response - Rog, Response - RFA), which prints "RESPONSE:" by itself;
a request that already has one is left alone, so the script can be run again on a
document that is already styled. Pass --no-responses to leave the response lines out.
In a document built on an earlier California template, the second list level is
changed from "RESPONSE TO ... NO. 1:" or "Response:" to "RESPONSE:" (Word cuts a longer label off).
It prints what it changed and lists every typed cross-reference left in the text
("Interrogatory No. 11"), because those numbers must be checked by hand.
"""
import re, sys, zipfile, shutil
from lxml import etree
W='http://schemas.openxmlformats.org/wordprocessingml/2006/main'
def q(t): return '{%s}%s'%(W,t)
LABEL=re.compile(r'^\s*(REQUEST FOR PRODUCTION(?: OF DOCUMENTS)?|SPECIAL INTERROGATORY|INTERROGATORY|REQUEST FOR ADMISSION|REQUEST)\s+N[Oo]\.?\s*\d+\s*[:.]\s*')
XREF=re.compile(r'(?:Special )?(?:Interrogatory|Request for Production|Request for Admission|Request)\s+No\.\s*\d+')
def style_for(label, default):
    l=label.upper()
    if 'INTERROGATORY' in l: return 'Rog'
    if 'ADMISSION' in l: return 'RFA'
    if 'PRODUCTION' in l: return 'RFP'
    return default
def ptext(p): return ''.join(t.text or '' for t in p.iter(q('t')))
def strip_prefix(p,n):
    for t in p.iter(q('t')):
        if n<=0: break
        s=t.text or ''
        if len(s)<=n: n-=len(s); t.text=''
        else: t.text=s[n:]; t.set('{http://www.w3.org/XML/1998/namespace}space','preserve'); n=0
    for r in list(p.findall(q('r'))):
        if not ''.join(t.text or '' for t in r.findall(q('t'))) and not [c for c in r if c.tag not in (q('rPr'),q('t'))]:
            p.remove(r)
def set_style(p,sid):
    ppr=p.find(q('pPr'))
    if ppr is None:
        ppr=etree.Element(q('pPr')); p.insert(0,ppr)
    for tag in ('pStyle','numPr','ind','jc','spacing','keepNext'):
        for e in ppr.findall(q(tag)): ppr.remove(e)
    ps=etree.Element(q('pStyle')); ps.set(q('val'),sid); ppr.insert(0,ps)
RESP={'RFP':'Response-RFP','Rog':'Response-Rog','RFA':'Response-RFA'}
def pstyle(p):
    ppr=p.find(q('pPr'))
    if ppr is None or ppr.find(q('pStyle')) is None: return None
    return ppr.find(q('pStyle')).get(q('val'))
def add_responses(body, styles):
    """One empty Response paragraph after each request that lacks one."""
    n=0
    for p in list(body.findall(q('p'))):
        sid=pstyle(p)
        if sid not in RESP or ('w:styleId="%s"'%RESP[sid]) not in styles: continue
        nxt=p.getnext()
        if nxt is not None and nxt.tag==q('p') and pstyle(nxt)==RESP[sid]: continue
        r=etree.Element(q('p')); ppr=etree.SubElement(r,q('pPr')); ps=etree.SubElement(ppr,q('pStyle')); ps.set(q('val'),RESP[sid])
        p.addnext(r); n+=1
    return n
def short_response_labels(numbering):
    """Second list level of the request lists prints "RESPONSE:" only."""
    return re.subn(r'(<w:lvl w:ilvl="1"[^>]*>(?:(?!</w:lvl>).)*?<w:lvlText w:val=")(?:RESPONSE TO [^"]*|Response:)(")', r'\1RESPONSE:\2', numbering, flags=re.S)
def main(src,dst,responses=True):
    zin=zipfile.ZipFile(src); root=etree.fromstring(zin.read('word/document.xml'))
    styles=zin.read('word/styles.xml').decode('utf-8','ignore')
    have={s for s in ('RFP','Rog','RFA') if 'w:styleId="%s"'%s in styles}
    if not have: sys.exit('This document has no RFP, Rog, or RFA style. Convert on a Written Discovery template first.')
    body=root.find(q('body')); counts={}; heads=0
    labels=[LABEL.match(ptext(p)) for p in body.findall(q('p'))]
    kinds=[style_for(m.group(1),None) for m in labels if m]
    default=next((k for k in kinds if k),'RFP')
    for p in body.findall(q('p')):
        tx=ptext(p); m=LABEL.match(tx)
        ppr=p.find(q('pPr')); sid=None
        if ppr is not None and ppr.find(q('pStyle')) is not None: sid=ppr.find(q('pStyle')).get(q('val'))
        if m:
            st=style_for(m.group(1),default)
            if st not in have: sys.exit('Style %s is missing from this document.'%st)
            strip_prefix(p,m.end()); set_style(p,st)
            for r in p.findall(q('r')):
                rp=r.find(q('rPr'))
                if rp is not None:
                    for b in rp.findall(q('b'))+rp.findall(q('bCs')): rp.remove(b)
            counts[st]=counts.get(st,0)+1
        elif sid=='Heading2' and tx.strip():
            set_style(p,'Title'); heads+=1
    added=add_responses(body,styles) if responses else 0
    numbering=zin.read('word/numbering.xml').decode('utf-8') if 'word/numbering.xml' in zin.namelist() else None
    relabeled=0
    if numbering is not None: numbering,relabeled=short_response_labels(numbering)
    xrefs=sorted(set(XREF.findall(''.join(ptext(p)+'\n' for p in body.iter(q('p'))))))
    zout=zipfile.ZipFile(dst+'.tmp','w',zipfile.ZIP_DEFLATED)
    for it in zin.infolist():
        d=zin.read(it.filename)
        if it.filename=='word/document.xml': d=etree.tostring(root,xml_declaration=True,encoding='UTF-8',standalone=True)
        if it.filename=='word/numbering.xml' and relabeled: d=numbering.encode('utf-8')
        zout.writestr(it,d)
    zout.close(); zin.close(); shutil.move(dst+'.tmp',dst)
    print('Styled:',', '.join('%s x%d'%(k,v) for k,v in counts.items()) or 'nothing','| headings to Title:',heads,'| response lines added:',added,'| response labels shortened:',relabeled)
    if xrefs: print('Typed cross-references to check by hand:', '; '.join(xrefs))
if __name__=='__main__':
    args=[a for a in sys.argv[1:] if not a.startswith('--')]
    if not args: sys.exit(__doc__)
    main(args[0], args[1] if len(args)>1 else args[0], responses='--no-responses' not in sys.argv)
