"""Physical printed prop; original graphic for EP01; not a screenshot. Pillow only to typeset the prop."""
from PIL import Image,ImageDraw,ImageFont
from pathlib import Path
P=Path(__file__).parent; size=(512,640); pic=Image.new('RGB',size,'#fff0c5');d=ImageDraw.Draw(pic)
font='/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf'
def text(s,x,y,sz,col): d.text((x,y),s,anchor='mm',font=ImageFont.truetype(font,sz),fill=col)
d.rectangle((16,16,496,95),fill='#712b30');text('TIN NGÀY MAI',256,53,44,'#fff4db')
text('BÁNH',256,155,85,'#2d2030');text('SẼ RƠI',256,257,85,'#2d2030');d.rectangle((30,327,482,334),fill='#2d2030')
cake=Image.new('RGBA',(410,240));g=ImageDraw.Draw(cake)
for x,y,w,h in [(56,145,296,62),(95,85,218,64),(137,32,134,63)]:
 g.rectangle((x,y,x+w,y+h),fill='#a94d56');g.rectangle((x+5,y+6,x+w-5,y+23),fill='#f2ce9c')
 for j in range(x+14,x+w-8,23):g.ellipse((j-8,y+12,j+9,y+28),fill='#f2ce9c')
g.rectangle((35,207,375,219),fill='#452839');cake=cake.rotate(-10,Image.Resampling.BICUBIC);pic.paste(cake,(51,333),cake)
d.rounded_rectangle((32,584,480,589),radius=2,fill='#43383a');d.rectangle((32,598,316,602),fill='#43383a')
pic.save(P/'gazette.png')
