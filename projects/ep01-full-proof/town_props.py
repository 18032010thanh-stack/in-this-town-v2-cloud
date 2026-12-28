"""Original diegetic page textures (not images of the stage)."""
from PIL import Image,ImageDraw,ImageFont
from pathlib import Path
P=Path(__file__).parent;D=P/'town-pages';D.mkdir(exist_ok=True);font='/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf'
def page(id,head,lines,kind='plain'):
 im=Image.new('RGB',(640,820),'#f2dfb5');g=ImageDraw.Draw(im);g.rectangle((12,12,628,132),fill='#7b3d39')
 def t(s,y,size,col):g.text((320,y),s,font=ImageFont.truetype(font,size),anchor='mm',fill=col)
 t(head,77,54 if len(head)<15 else 37,'#fff6df')
 for i,l in enumerate(lines):t(l,235+i*85,76 if len(l)<9 else 58,'#332c32')
 if kind=='rain':
  for x,y in [(230,540),(320,508),(400,535)]:g.ellipse((x-96,y-65,x+95,y+65),fill='#7b95b1')
  for i in range(6):g.line((130+70*i,610,100+i*70,685),fill='#4788be',width=16)
 elif kind=='flood':
  g.rectangle((245,494,395,590),fill='#793633');g.rectangle((268,417,372,495),fill='#e2b07c');g.rectangle((96,590,544,730),fill='#6bacc8')
  for i in range(5):g.line((105+i*86,610+i%2*16,166+i*86,610+i%2*16),fill='#d5e8e8',width=8)
 for i in range(4):g.rectangle((80,761+i*11,510-i*16,765+i*11),fill='#a68b71')
 im.save(D/(id+'.png'))
page('rain','TIN NGÀY MAI',['NGÀY MAI','CÓ MƯA'],'rain');page('lottery','THÔNG BÁO',['CẤM','XỔ SỐ']);page('closed','BAKERY',['ĐÓNG','CỬA']);page('flood','TIN NGÀY MAI',['CẬU BÉ','GÂY NGẬP'],'flood');page('editor','TÒA SOẠN',['ĐỔI TIN?']);page('clock','ĐỒNG HỒ',['05:00']);page('archive','LƯU TRỮ',['50 NĂM']);page('ticket','VÉ XE',['SA MẠC']);page('exit','RỜI THỊ TRẤN',['TẠM BIỆT']);page('festival','LỄ HỘI',['KHÔNG','PHẬN SỰ'])
