from PIL import Image
n=['capt','cg','mar1','mar2','mar3','rb','off','div1','div2']; rows=[]
for k in n:
    a=Image.open(f'output/rig2/sub3d/chars/{k}.png').convert('RGB').resize((320,480)); r=Image.open(f'episodes/sub/ref/{k}.png').convert('RGB'); r=r.resize((int(r.width*480/r.height),480))
    cell=Image.new('RGB',(320+r.width,480),'white'); cell.paste(r,(0,0)); cell.paste(a,(r.width,0)); rows.append(cell)
W=max(c.width for c in rows)
for g in range(3):
    sh=Image.new('RGB',(W*3,480),'white')
    for j in range(3): sh.paste(rows[g*3+j],(j*W,0))
    sh.save(f'output/rig2/sub3d/so-nv-{g}.png')
