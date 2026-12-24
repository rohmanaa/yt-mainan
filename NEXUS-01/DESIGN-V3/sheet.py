from PIL import Image
sh=Image.new('RGB',(1600,1900),(14,20,28))
sh.paste(Image.open('/home/claude/r_hero.png').resize((1600,900)),(0,0))
for i,n in enumerate(['rear','side','front','back']): sh.paste(Image.open('/home/claude/r_%s.png'%n),((i%2)*800,900+(i//2)*500))
sh.save('NEXUS01_V3_Hypercar.png')
