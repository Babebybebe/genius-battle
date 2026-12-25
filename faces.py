"""Close-up faces for the game table: same portraits and look as people.py, cropped to the head. python faces.py"""
import people as p; from PIL import Image
p.PITCH=5.2; W,H=660,760
def face(k):
    if k=='wright':
        o=Image.new('RGB',(W,H),(255,214,150)); w2=W//2-3
        for i,n in enumerate(('wright2','wright')): o.paste(p.tone(n,w2,H,.44,.44),(i*(w2+6),0))
    else: o=p.tone(k,W,H,.70,.47)
    o=o.resize((330,380),Image.LANCZOS); o.save(f'art/f_{k}.jpg',quality=86); return o
if __name__=='__main__':
    from multiprocessing import Pool
    K=[k for k in p.B if k!='wright2' and p.FIELD[k]!='art']; s=Image.new('RGB',(10*125,3*144),'white')
    with Pool(8) as q: R=q.map(face,K)
    for i,o in enumerate(R): s.paste(o.resize((122,140),Image.LANCZOS),(i%10*125,i//10*144))
    s.save('art/_faces.png')
