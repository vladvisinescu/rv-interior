from pathlib import Path
import hashlib,subprocess,urllib.request,zipfile
source=Path(__file__).resolve().parent
root=source.parents[1]/'.local/bridge-prototype'
root.mkdir(parents=True,exist_ok=True)
contents=Path('/Users/visinescu/Applications/PZ Testing/Game/PZ Testing.app/Contents')
java=contents/'PlugIns/jre-aarch64/Contents/Home/bin/java'
game=contents/'Java/projectzomboid.jar'
assert hashlib.sha256(game.read_bytes()).hexdigest()=='e1a69eb743ede60b213a0fe7f8b83d4fcab773036d256cc4543a336f3b058a33'
compiler=root/'ecj-3.44.0.jar'
expected='14c46ddc2e511c46c998da728f6a80f13a689c920f3832402f7ad150f6a6188d'
if not compiler.exists():
 compiler.write_bytes(urllib.request.urlopen('https://repo.maven.apache.org/maven2/org/eclipse/jdt/ecj/3.44.0/ecj-3.44.0.jar',timeout=30).read())
assert hashlib.sha256(compiler.read_bytes()).hexdigest()==expected
with zipfile.ZipFile(game) as z: digest=hashlib.sha256(z.read('zombie/Lua/LuaManager.class')).hexdigest()
assert digest=='dcaad0082ca27a15550c7d0a6e14b3aeb71f634a14f32123dec620df180c646d'
classes=root/'classes';classes.mkdir(exist_ok=True)
sources=sorted((source/'src').rglob('*.java'))
subprocess.run([str(java),'-jar',str(compiler),'-25','-cp',str(game),'-d',str(classes),*[str(p) for p in sources]],check=True)
subprocess.run([str(java),'-cp',f'{classes}:{game}','rvinterior.prototype.Agent',str(game)],check=True)
with zipfile.ZipFile(root/'rv-teleport-prototype.jar','w',compression=zipfile.ZIP_DEFLATED) as out:
 out.writestr('META-INF/MANIFEST.MF','Manifest-Version: 1.0\nPremain-Class: rvinterior.prototype.Agent\n\n')
 for p in sorted(classes.rglob('*.class')):out.write(p,p.relative_to(classes).as_posix())
print('Sandbox agent:',root/'rv-teleport-prototype.jar')
