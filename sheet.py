"""sheet.py FOLDER first|second : contact sheets (8 x 5 pictures, numbered as in answers.csv) for ONE viewer. The first viewer gets only 'first', the second only 'second'."""
import sys,csv
from PIL import Image,ImageDraw
V=sys.argv[1].rstrip('/')+'/'; n=[(i+1,r['image']) for i,r in enumerate(csv.DictReader(open(V+'answers.csv'))) if r['image'].startswith(sys.argv[2]+'/')]
for k in range(0,len(n),40):
    S=Image.new('L',(8*190,5*190),0); D=ImageDraw.Draw(S)
    for i,(j,x) in enumerate(n[k:k+40]): S.paste(Image.open(V+x+'.png').resize((183,183),0),(i%8*190,i//8*190)); D.text((i%8*190+3,i//8*190+2),str(j),fill=255)
    S.save(V+f'{sys.argv[2]}_sheet_{k//40+1}.png')
