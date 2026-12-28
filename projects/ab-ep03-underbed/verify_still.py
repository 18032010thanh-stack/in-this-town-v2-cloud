"""Validate size and marker structure with the Python standard library (no ImageMagick)."""
import sys,struct,pathlib
p=pathlib.Path(sys.argv[1]);target=tuple(map(int,sys.argv[2:4]));b=p.read_bytes()
if b.startswith(b'\x89PNG\r\n\x1a\n'):
 assert b[12:16]==b'IHDR' and b[-8:-4]==b'IEND'; got=struct.unpack_from('>II',b,16)
elif b[:2]==b'\xff\xd8':
 assert b[-2:]==b'\xff\xd9';i=2;got=None
 while i+4<len(b):
  if b[i]!=255: raise ValueError('Bad JPEG marker')
  marker=b[i+1];length=int.from_bytes(b[i+2:i+4],'big')
  if marker in (0xc0,0xc1,0xc2):
   h,w=struct.unpack_from('>HH',b,i+5);got=(w,h);break
  assert length>=2;i+=2+length
else:raise ValueError('Unexpected header')
assert got==target,(got,target)
print(p.name,got,len(b),'bytes')
