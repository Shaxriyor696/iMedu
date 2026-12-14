import json,os
h=os.path.expanduser('~/iMedu/assets/tana/');p=h+'tana.json';m=json.load(open(p));M=json.load(open('mat.json'))
M[28]=["b07f64","96604b",.46,0,0,.35,.22,0,1];M[0]=['9c302a','741f1b',.36,1,.06,.12,.8,0,.75];M[1]=['ddd0b6','bfae8e',.32,.8,.03,.25,.7,0,.6];M[2]=['d8c297','a88a58',.42,0,0,.6,.35,2,.4];M[6]=['a82a22','741712',.26,0,.05,.35,.9,1,.6];M[5]=['a9695c','86463c',.34,0,.2,.4,.7,0,.9];M[7]=["35508c","223260",.32,0,.1,.5,.7,1,.6]
M[4]=['bcae96','96816a',.36,0,.04,.45,.6,0,.8];M=M[:29]+m['mat'][29:];m['mat']=M
for q in m['sys']['miya']['parts']:
    if q[0].startswith('Tarsal'):q[6]=28
for s in('suyak','azo'):
    for q in m['sys'][s]['parts']:
        if 'nasal cartilage' in q[0] or 'alar cartilage' in q[0]:q[6]=4
json.dump(m,open(p,'w'),ensure_ascii=False,separators=(',',':'))
json.dump(M,open('mat.json','w'))
