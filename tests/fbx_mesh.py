"""Small independent binary-FBX decoder for installed geometry regression checks."""
import struct,zlib

def nodes(blob):
 version=struct.unpack_from('<I',blob,23)[0];wide=version>=7500
 header='<QQQB' if wide else '<IIIB';size=25 if wide else 13
 def node(pos):
  end,count,prop_len,nlen=struct.unpack_from(header,blob,pos)
  if end==0:return None,pos+size
  pos+=size;name=blob[pos:pos+nlen].decode();pos+=nlen;props=[]
  for _ in range(count):
   typ=chr(blob[pos]);pos+=1
   if typ in 'fdilb':
    n,encoding,length=struct.unpack_from('<III',blob,pos);pos+=12
    raw=blob[pos:pos+length];pos+=length
    if encoding==1:raw=zlib.decompress(raw)
    props.append(struct.unpack('<'+str(n)+('q' if typ=='l' else typ),raw))
   elif typ in 'SR':
    n=struct.unpack_from('<I',blob,pos)[0];pos+=4;props.append(blob[pos:pos+n]);pos+=n
   else:
    fmt={'Y':'h','C':'?','I':'i','F':'f','D':'d','L':'q'}[typ];props.append(struct.unpack_from('<'+fmt,blob,pos)[0]);pos+=struct.calcsize(fmt)
  children=[]
  while pos<end-size:
   child,pos=node(pos)
   if child:children.append(child)
  return (name,props,children),end
 result=[];pos=27
 while pos<len(blob)-size:
  n,pos=node(pos)
  if not n:break
  result.append(n)
 return result

def walk(ns):
 for n in ns:
  yield n
  yield from walk(n[2])
