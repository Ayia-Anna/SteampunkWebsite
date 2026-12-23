"""Sconce assembly and cooked plant adapters, loaded from interior.py."""
plants=np.load(D/'plants.npz')
def botanical():
    global world
    if n not in ('Leaflet','Stem','Foliage'):return False
    key=p.split('/')[-2]
    if key.startswith('Planter'):
        key='Herbarium' if '/Entry/' in p else 'WindowB' if key=='Planter2' else 'WindowA'
    if key+'0' not in plants:return False
    if p.endswith('/Leaflet' if key in ('Maidenhair','Understory') else '/Foliage'):
        world=Matrix.Identity(4)
        for j,finish in enumerate(['Leaf','Stem']):
            raw=plants[key+str(j)]
            if not len(raw):continue
            objmesh(raw[:,:3],finish,key+finish,raw[:,3:6])
    return True

def sconce():
    global world
    if p.rsplit('/',1)[0]!='WhiteBox/Entry' or n not in ('Bracket','Cage','CageBand','Cap','Opal'):return False
    world=xf(wt)@xf(tr).inverted()@Matrix.Translation((-1.12,1.85,.265))
    if n=='Bracket':
        disk=profile_mm([(0,0),(98,0),(100,6),(98,13),(91,15),(89,19),(79,21),(70,24),(56,29),(36,32),(25,42),(18,48),(0,48)])
        objmesh(aligned(disk,[0,0,1],[0,.096,-.265]),'Bronze','Escutcheon')
        for j in range(4):
            a=pi*.5*j
            objmesh(sphere(.005,.005,.003,(.083*cos(a),.096+.083*sin(a),-.244)),'Brass','Screw')
        curve=bezier([0,.096,-.225],[0,.096,-.127],[0,.252,0],[0,.154,0])
        objmesh(pipe(curve,.0095,24),'Brass','Gooseneck')
        for z,y in [(-.207,.097),(0,.164)]:objmesh(sphere(.018,.018,.018,(0,y,z),N=32),'Bronze','Knop')
        for j in range(4):
            a=j*pi/2+.47
            profile=[(.030,-.112),(.05,-.096),(.068,-.07),(.079,-.04),(.084,-.009),(.084,.022),(.077,.054),(.065,.076),(.059,.082)]
            objmesh(pipe([(r*cos(a),y,r*sin(a)) for r,y in profile],.0026,12),'Bronze','Guard')
        objmesh(tor(.0845,.0024,(0,-.002,0),80),'Brass','Belt')
    if n=='Opal':
        objmesh(profile_mm([(0,-111),(26,-111),(39,-100),(52,-86),(62,-69),(71,-47),(76,-25),(78,-2),(77,18),(73,39),(67,55),(55,74),(48,83),(0,83)],80),'Bulb','Opaline')
    if n=='Cap' and p.endswith('Cap'):
        objmesh(profile_mm([(0,-153),(5,-151),(8,-145),(7,-140),(6,-137),(15,-134),(22,-128),(25,-121),(32,-119),(33,-114),(33,-110),(27,-107),(0,-107)]),'Brass','Drop')
        objmesh(profile_mm([(0,77),(87,77),(89,79),(88,82),(74,86),(63,92),(49,99),(40,101),(37,104),(36,115),(29,119),(28,127),(24,133),(16,137),(12,142),(12,158),(0,158)],80),'Bronze','Canopy')
        for y,r in [(.08,.088),(.102,.038),(.117,.03),(.14,.014),(-.113,.032)]:objmesh(tor(r,.002,(0,y,0),64),'Brass','Hem')
    return True
