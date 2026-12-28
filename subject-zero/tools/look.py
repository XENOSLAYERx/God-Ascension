"""Close look at models. usage: look.py out.png size cols name... (cast names), views from the front, the side and behind"""
import sys; from PIL import Image,ImageDraw; import cast
D=cast.build(); T='/tmp/claude-0/s/328443283230/scratchpad/_c.png'; out,z,n=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]); K=sys.argv[4:] or list(D); V=(16,) if len(K)>8 else (0,28,150); I=[]
for k in K:
    m=D[k]; m.declash(); m.pack(); m.paint(T)
    for y in V: i=m.render(z,yaw=y,pitch=-6,real=True,scale=z/42,center=(0,18.5,0),bg=(118,134,150)); ImageDraw.Draw(i).text((4,4),k,fill='white'); I.append(i)
o=Image.new('RGB',(n*z,-(-len(I)//n)*z)); [o.paste(i,((j%n)*z,(j//n)*z)) for j,i in enumerate(I)]; o.save(out)
