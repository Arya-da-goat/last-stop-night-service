"""Check the installed package's launcher resources against the actual source artwork."""
import io,re,sys,zipfile,subprocess
from PIL import Image,ImageStat,ImageChops
apk, aapt=sys.argv[1:]
badging=subprocess.check_output([aapt,'dump','badging',apk],text=True)
with zipfile.ZipFile(apk) as z:
    xml=subprocess.check_output([aapt,'dump','xmltree',apk,'AndroidManifest.xml'],text=True)
    ref=re.search(r'android:icon\([^)]*\)=@(0x[0-9a-f]+)',xml)
    assert ref,'application icon missing from manifest'
    resources=subprocess.check_output([aapt,'dump','resources',apk],text=True)
    names=re.findall(re.escape(ref[1])+r'\s+[^:\s]+:(?:mipmap|drawable)/([\w]+)',resources)
    assert names,'unresolved launcher resource'
    name=names[0]
    def verify(layer,source):
        paths=[p for p in z.namelist() if re.match(r'res/(mipmap|drawable)[^/]*/'+re.escape(layer)+r'\.png$',p)]
        assert paths,layer+' PNG missing'
        def composite(im):
            im=im.convert('RGBA').resize((32,32),Image.Resampling.LANCZOS)
            bg=Image.new('RGB',im.size,'#102128');bg.paste(im,mask=im.getchannel('A'));return bg
        target=composite(Image.open(source))
        errors=[max(ImageStat.Stat(ImageChops.difference(target,composite(Image.open(io.BytesIO(z.read(p)))))).mean) for p in paths]
        assert max(errors)<15,(layer,errors)
        print('Verified launcher artwork',layer,len(paths),'densities')
    verify(name,'brand/launcher.png')
    adaptive=next(p for p in z.namelist() if p.startswith('res/') and 'v26' in p and p.endswith('/'+name+'.xml'))
    layers=subprocess.check_output([aapt,'dump','xmltree',apk,adaptive],text=True)
    fg=re.search(r'E: foreground[^\n]*\n\s*A: android:drawable\([^)]*\)=@(0x[0-9a-f]+)',layers)
    assert fg,'adaptive foreground missing'
    layer=re.search(re.escape(fg[1])+r'\s+[^:\s]+:(?:mipmap|drawable)/([\w]+)',resources)
    assert layer,'adaptive foreground unresolved'
    verify(layer[1],'brand/foreground.png')
print('Verified version 2.0:',"versionName='2.0'" in badging)
