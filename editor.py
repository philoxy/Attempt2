import pygame, json, math, copy
pygame.init()
from shared import *

img_eye = loadimg('assets/ui/visible.png')
img_eye_shut = loadimg('assets/ui/invisible.png')

img_eye = pygame.transform.scale_by(img_eye, 2)
img_eye_shut = pygame.transform.scale_by(img_eye_shut, 2)

img_tools = loadimg('assets/ui/brushes.png')
img_tools = pygame.transform.scale_by(img_tools, 2)

img_xbutton = loadimg('assets/ui/xbutton.png')

def keyPress(key):
    keys = pygame.key.get_pressed()
    return keys[key]

def keyPress_single(key):
    global prevKeys
    keys = pygame.key.get_pressed()
    press = keys[key] and not prevKeys[key]
    return press

class tabs:
    ROCK = 0
    GRASS = 1
    OBJ = 2
    ENEMY = 3

visibleLayers = [False, True, False, False]

singleTilesOnly = [56, 57, 58]

editorDir = 'assets/editor/'
world = '../levels'
mapname = 'tutorial'
dir = f'{editorDir}{world}/{mapname}/level.map'

#title map
#dir = 'assets/title.map'

asset_dir = f'{editorDir}{world}/{mapname}/'

ui = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)

class popups:
    INFO = 1
    OPEN = 2
    SAVEAS = 3
    EXIT = 4

cameraPos = pygame.Vector2(0,0)
zoom = 1
mouseScroll = 0
mouseLift = 0
placable = False
drawing = False
popup = None
recentKey = None
recentLetter = ""
saved = True
canDraw = True
rotation = 0

class tools:
    SPACER = -1
    BRUSH = 0
    ERASER = 1
    SAVE = 2
    INFO = 3
    LOAD = 4
    PLAYTEST = 5

tooltips = ["Brush (B)", "Eraser (E)", "Save (Ctrl+S)", "Level Info (I)", "Load File (Ctrl+O)"]

tool = tools.BRUSH

toolFunctions = [tools.SAVE, tools.SPACER, tools.LOAD, tools.INFO]

undoStates = [[], []]
MAX_UNDO_STATES = 20

selectedTile = 1

class info:
    mus_artist = None
    mus_title = None
    lvl_name = None
    lvl_author = None

class mapdata:
    bg = None
    tiles = None
    obj = None
    enemy = None

class lvlassets:
    bg = None
    mus = None

selectedLayer = 1
selectedTextbox = None

tilesets = []

TILES_MAX_WIDTH = 18

class tileTab:
    def __init__(self):
        self.selectedTileset = 0
        self.page = 0
        self.bg = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        self.bg.fill((0,0,0,0))
        self.selected = pygame.Surface((50, 50))
        self.selected.fill((140,140,140))
        self.tab = pygame.Surface((140, 35), pygame.SRCALPHA)
        pygame.draw.rect(self.tab, (50,50,50), (0,0,self.tab.get_width(),35), border_radius=10)
        pygame.draw.rect(self.tab, (50,50,50), (0, 25, self.tab.get_width(), 10))
        self.tabTexts = ["Rock", "Grass", "Objects", "Enemies"]

    def select(self, pos, tile):
        global selectedTile
        if pygame.Rect(pos, (40, 40)).collidepoint(pygame.mouse.get_pos()) and pygame.mouse.get_just_pressed()[0]:
            selectedTile = tile

    def getNumTiles(self):
        currentTileset = tilesets[self.selectedTileset]
        tiles = int(currentTileset.get_width()/40*currentTileset.get_height()/40)
        return tiles

    def draw(self, surface):
        global tilesets, selectedTile, selectedLayer
        self.bg.fill((0,0,0,0))

        newTab = False
        
        prevTileset = self.selectedTileset

        if selectedLayer == 0 or selectedLayer == 1:
            tempTilesets = [0, 1]
            if self.selectedTileset > 1:
                self.selectedTileset = 0
        elif selectedLayer == 2:
            tempTilesets = [2]
            self.selectedTileset = 2
        elif selectedLayer == 3:
            tempTilesets = [3]
            self.selectedTileset = 3
        if prevTileset != self.selectedTileset:
            selectedTile = getTilesetTile(self.selectedTileset, 1)

        tabCount = 0
        for tab in tempTilesets:
            yOffset = 0
            if tab == self.selectedTileset:
                yOffset = -5
            pos = (20+(self.tab.get_width()+10)*tabCount, HEIGHT-120-30+yOffset)
            tempTab = copy.copy(self.tab)
            if tab == self.selectedTileset:
                tempTab.fill((50,50,50,150), special_flags=pygame.BLEND_RGBA_MULT)
            text, rect = drawText(self.tabTexts[tab], font=font)
            rect.topleft = (5, 5)
            tempTab.blit(text, rect)
            tempTab.blit(tilesets[tab], area=(0,0,40,40), dest=(tempTab.get_width()-40-5, 5))
            self.bg.blit(tempTab, dest=pos)
            if touchingSprite(self.bg) and pygame.mouse.get_just_pressed()[0] and not newTab:
                self.selectedTileset = tab
                newTab = True
                snd.tabSelect.play()
            tabCount += 1

        pygame.draw.rect(self.bg, (100,100,100), (0, HEIGHT-120, WIDTH, 120))

        offset = 0
        for tileset in tilesets:
            if tileset == tilesets[self.selectedTileset]:
                break
            offset += getTilesetLength(tileset)

        tiles = self.getNumTiles()
        tiles += offset

        for tile in range(tiles):
            tile += 1
            if tile > TILES_MAX_WIDTH*2*self.page+offset:
                pos = pygame.Vector2(((getTrueTile(tile)-1)%TILES_MAX_WIDTH)*55+25, int((getTrueTile(tile)-1-TILES_MAX_WIDTH*2*self.page)/TILES_MAX_WIDTH)*60+10 + HEIGHT-120)
                if selectedTile == tile:
                    self.bg.blit(self.selected, dest=(pos.x-5, pos.y-5))
                self.bg.blit(getTile(tile), dest=pos)
                self.select(pos, tile)

        surface.blit(self.bg)

tab = tileTab()

class visibilityToggle:
    def __init__(self, pos, text, layer):
        self.toggled = False
        self.pos = pygame.Vector2(pos)
        self.text = text
        self.surf = pygame.Surface((160, 30), pygame.SRCALPHA)
        self.text, self.textRect = drawText(self.text)
        self.textRect.topright = (160, 0) 
        self.layer = layer
        self.toggleRect = pygame.Rect(self.pos, (20, 20))
        self.textClickRect = pygame.Rect(self.pos.x+160-self.textRect.width, self.pos.y, self.textRect.width, 20)

    def update(self, surf):
        global selectedLayer, selectedTile
        self.surf.fill((0,0,0,0))
        if self.toggleRect.collidepoint(pygame.mouse.get_pos()) and pygame.mouse.get_just_pressed()[0]:
            self.toggled = not self.toggled

        if self.toggled:
            img = img_eye_shut
        else:
            img = img_eye

        if self.textClickRect.collidepoint(pygame.mouse.get_pos()) and pygame.mouse.get_just_pressed()[0]:
            selectedLayer = self.layer
            
            snd.menuBack.play()

        if self.layer == selectedLayer:
            tempRect = (160-self.textClickRect.width, 0, self.textClickRect.width, 20)
            pygame.draw.rect(self.surf, (170, 170, 255), tempRect)

        self.surf.blit(self.text, self.textRect)
        self.surf.blit(img, dest=(0,0))
        surf.blit(self.surf, dest=self.pos)

class Toolbar:
    def __init__(self, toolList, pos):
        self.tools = toolList
        self.pos = pygame.Vector2(pos)
        null, rect = drawText("Tools", font=font)
        self.surf = pygame.Surface((rect.width+20+10+50*len(self.tools), 60), pygame.SRCALPHA)
        self.surf.fill((0,0,0))

    def draw(self, surface):
        global tool, toolFunctions, toolbar, popup
        self.surf.fill((0,0,0))
        text, rect = drawText("Tools", font=font)
        rect.midleft = (10, 30)
        hover = False
        textWidth = rect.width+20
        self.surf.blit(text, rect)
        for index, tooly in enumerate(self.tools):
            tempRect = pygame.Rect(textWidth+10+50*index, 10, 40, 40)
            if tool == tooly:
                pygame.draw.rect(self.surf, (140, 140, 140), (textWidth+10+50*index-2, 8, 44, 44))
            self.surf.blit(img_tools, dest=(textWidth+10+50*index, 10), area=(40*tooly, 0, 40, 40))
            if tempRect.collidepoint(pygame.mouse.get_pos()) and popup == None:
                if not pygame.mouse.get_pressed()[0] and tool != tooly and tooly != tools.SPACER:
                    hover = True
                    text, rect = drawText(f'{tooltips[tooly]}', font=font2_s, italic=True)
                    textBG = pygame.Surface((text.get_width()+5, text.get_height()), pygame.SRCALPHA)
                    pygame.draw.rect(textBG, (0,0,100), (0, 0, textBG.get_width(), textBG.get_height()), border_radius=3)
                    textBG.blit(text, dest=(5, 0))
                    rect.topleft = pygame.Vector2(pygame.mouse.get_pos())+(10, 10)
                if pygame.mouse.get_just_pressed()[0]:
                    if not tooly in toolFunctions:
                        tool = tooly
                        snd.tally.play()
                    else:
                        doFunc(tooly)
        surface.blit(self.surf, dest=self.pos)
        if hover:
            surface.blit(textBG, rect)

toolbar = Toolbar([tools.BRUSH, tools.ERASER, tools.SPACER, tools.SAVE, tools.INFO], (0,0))

def doFunc(tool):
    global tools, dir, popup
    playSnd = True
    if tool == tools.SAVE:
        save(dir)
        playSnd = False
    elif tool == tools.INFO:
        popup = popups.INFO
    else:
        playSnd = False

    if playSnd:
        snd.tally.play()

def save(path):
    global mapdata, info, saved
    data = {
            "info":{
                "mus_artist":info.mus_artist,
                "mus_title":info.mus_title,
                "lvl_name":info.lvl_name,
                "lvl_author":info.lvl_author
            },
            "data":{
                "background":mapdata.bg,
                "tiles":mapdata.tiles,
                "objects":mapdata.obj,
                "enemies":mapdata.enemy
            }
        }
    data = json.dumps(data, indent=1) #please do not ask why it saves levels with 30000 lines
    with open(path, 'w') as file:
        file.write(data)
    snd.menuEnter.play()
    saved = True

key_untypable = [pygame.K_BACKSPACE, pygame.K_RETURN, pygame.K_TAB, pygame.K_CLEAR, pygame.K_RETURN, pygame.K_PAUSE, pygame.K_ESCAPE, pygame.K_DELETE, pygame.K_BACKQUOTE, pygame.K_EURO]
key_numbers = [pygame.K_0, pygame.K_1, pygame.K_2, pygame.K_3, pygame.K_4, pygame.K_5, pygame.K_6, pygame.K_7, pygame.K_8, pygame.K_9, pygame.K_KP0, pygame.K_KP1, pygame.K_KP2, pygame.K_KP3, pygame.K_KP4, pygame.K_KP5, pygame.K_KP6, pygame.K_KP7, pygame.K_KP8, pygame.K_KP9]

class textInput:
    def __init__(self, rect, popup, var, font=font, intMax=None):
        self.font = font_l
        self.text = str(var)
        self.rect = pygame.Rect(rect)
        self.surf = pygame.Surface((self.rect.width, self.rect.height), pygame.SRCALPHA)
        self.timer = 0
        self.popup = popup
        self.selected = False
        self.max = intMax

    def input(self, var):
        global recentKey, recentLetter, key_untypable, key_numbers, saved
        if recentKey == pygame.K_BACKSPACE:
            self.text = self.text[:-1]
            self.timer = 0
        if recentKey and not recentKey in key_untypable and (not pygame.key.get_mods() & pygame.KMOD_CTRL and not pygame.key.get_mods() & pygame.KMOD_META and not pygame.key.get_mods() & pygame.KMOD_ALT):
            if self.max != None:
                if recentKey in key_numbers:
                    self.text += recentLetter
                    self.text = str(pygame.math.clamp(int(self.text), 0, self.max))
            else:
                self.text += recentLetter
            self.timer = 0
        if recentKey == pygame.K_RETURN:
            self.timer = 0
            snd.menuEnter.play()
            self.selected = False
            return self.text
            saved = False
        return var
        
    def update(self, surface, var):
        global selectedTextbox, popup
        textInput = var
        if popup == self.popup:
            if pygame.mouse.get_just_pressed()[0]:
                self.selected = self.rect.collidepoint(pygame.mouse.get_pos())
                self.timer = 0
            self.surf.fill((200,200,255))

            text, rect = drawText(self.text, font=self.font)
            if rect.width < self.surf.get_width()-20:
                rect.midleft = (10, self.surf.get_height()/2)
            else:
                rect.midright = (self.surf.get_width()-10, self.surf.get_height()/2)
            self.surf.blit(text, rect)

            if self.selected:
                textInput = self.input(var)
                if self.timer%2<1:
                    pygame.draw.line(self.surf, (255,255,255), (rect.right, 10), (rect.right, self.rect.height-10), 2)

            self.timer += 1/FPS*2
            surface.blit(self.surf, dest=self.rect)
        else:
            self.selected = False
            self.text = var
        return textInput

def getTilesets(tileset):
    global tilesets
    tilesets = tileset

def touchingSprite(surface):
    try:
        return bool(surface.get_at(pygame.mouse.get_pos()).a)
    except IndexError:
        return False

def loadMap(directory):
    global asset_dir
    with open(directory, 'r') as file:
        map = json.load(file)
    
    info.mus_artist = map["info"]["mus_artist"]
    info.mus_title = map["info"]["mus_title"]
    info.lvl_name = map["info"]["lvl_name"]
    info.lvl_author = map["info"]["lvl_author"]

    mapdata.bg = map["data"]["background"]
    mapdata.tiles = map["data"]["tiles"]
    mapdata.obj = map["data"]["objects"]
    mapdata.enemy = map["data"]["enemies"]

    lvlassets.bg = loadimg(f'{asset_dir}bg.png')
    lvlassets.bg = pygame.transform.scale(lvlassets.bg, (WIDTH, HEIGHT))
    lvlassets.mus = pygame.mixer.Sound(f'{asset_dir}mus.mp3')
    
loadMap(dir)
tileSurf = pygame.Surface((40,40), pygame.SRCALPHA)

def getTile(tile):
    global tilesets
    tileSurf.set_alpha(255)
    tileSurf.fill((0,0,0,0))

    totallength = 0
    setindex = -1
    for tileset in tilesets:
        setindex += 1
        templength = tileset.get_width()/40*tileset.get_height()/40
        totallength += templength
        if tile <= totallength:
            break

    x, y, tileset = -40, -40, 0
    offset = totallength-templength
    if tile != 0:
        x, y = (tile-1-offset)%5*40, int((tile-1-offset)/5)*40
    tileSurf.blit(tilesets[int(setindex)], area=(x, y, 40, 40))
    return tileSurf

def getTrueTile(tile):
    global tilesets
    totallength = 0
    setindex = -1
    templength = 0
    for tileset in tilesets:
        setindex += 1
        templength = tileset.get_width()/40*tileset.get_height()/40
        totallength += templength
        if tile <= totallength:
            break
    offset = totallength-templength
    return tile-offset

def getTilesetTile(tileset, tile):
    global tilesets
    setLength = 0
    setIndex = -1
    for tileSet in tilesets:
        setLength += tileSet.get_width()/40*tileSet.get_height()/40
        setIndex += 1
        if setIndex == tileset:
            setLength -= tileSet.get_width()/40*tileSet.get_height()/40
            break
    return int(setLength + tile)

def getTilesetLength(image):
    return int(image.get_width()/40*image.get_height()/40)

def getLayer():
    global selectedLayer
    if selectedLayer == 0:
        return mapdata.bg
    if selectedLayer == 1:
        return mapdata.tiles
    if selectedLayer == 2:
        return mapdata.obj
    if selectedLayer == 3:
        return mapdata.enemy
    
mapSurf = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)

def drawMap(surface):
    global mapSurf, selectedTile, nearestTile, zoom, placable, visibleLayers, bgToggles, rotation
    mapSurf.fill((0,0,0,0))

    tempTilesize = math.ceil(40*zoom)

    mapdataLayers = [mapdata.bg, mapdata.tiles, mapdata.obj, mapdata.enemy]

    draw = True

    if draw:

        xMin, xMax = pygame.math.clamp(int(-(cameraPos.x/tempTilesize)), 0, len(mapdata.tiles[0])), pygame.math.clamp(math.ceil((WIDTH-cameraPos.x)/tempTilesize), 0, len(mapdata.tiles[0]))
        yMin, yMax = pygame.math.clamp(int(-(cameraPos.y/tempTilesize)), 0, len(mapdata.tiles)), pygame.math.clamp(math.ceil((HEIGHT-cameraPos.y)/tempTilesize), 0, len(mapdata.tiles))

        layer = mapdataLayers[selectedLayer]
        for column in range(yMin, yMax):
            for row in range(xMin, xMax):
                tile = layer[column][row]
                if tile == 0 or bgToggles[selectedLayer].toggled:
                    pygame.draw.rect(mapSurf, (100, 100, 100), (row*tempTilesize+cameraPos.x, column*tempTilesize+cameraPos.y, tempTilesize, tempTilesize), 1)

        for layer in range(len(mapdataLayers)):
            if not bgToggles[layer].toggled:
                layer = mapdataLayers[layer]
                for column in range(yMin, yMax):
                    for row in range(xMin, xMax):
                        propertiesExist = False
                        tile = layer[column][row]
                        if type(tile) == list:
                            properties = tile[1]
                            tile = tile[0]
                            propertiesExist = True
                        if tile != 0:
                            tempTile = getTile(tile)
                            if propertiesExist:
                                for key, value in properties.items():
                                    match key:
                                        case "Rotation":
                                            tempTile = pygame.transform.rotate(tempTile, -value*90)
                            if layer == mapdata.bg:
                                tempTile.fill(BGCOL, special_flags=pygame.BLEND_RGB_MULT)
                            mapSurf.blit(pygame.transform.scale(tempTile, (tempTilesize, tempTilesize)), dest=(row*tempTilesize, column*tempTilesize)+cameraPos)

    nearestTile = pygame.Vector2(pygame.mouse.get_pos()-cameraPos)/zoom
    if nearestTile.x < 0:
        nearestTile.x = -40
    if nearestTile.y < 0:
        nearestTile.y = -50
    nearestTile.x = int(nearestTile.x/40)
    nearestTile.y = int(nearestTile.y/40)

    if placable:
        tempTile = getTile(selectedTile)
        tempTile.set_alpha(255/2)
        if selectedTile in rotatableTiles:
            tempTile = pygame.transform.rotate(tempTile, -rotation*90)
        mapSurf.blit(pygame.transform.scale(tempTile, (tempTilesize, tempTilesize)), dest=nearestTile*tempTilesize+cameraPos)

    surface.blit(mapSurf)

def moveMap():
    global cameraPos, popup
    if not pygame.key.get_mods() and not popup:
        if keyPress(pygame.K_w):
            cameraPos.y += 5
        if keyPress(pygame.K_a):
            cameraPos.x += 5
        if keyPress(pygame.K_s):
            cameraPos.y -= 5
        if keyPress(pygame.K_d):
            cameraPos.x -= 5

        if pygame.mouse.get_pressed()[1]:
            cameraPos += pygame.Vector2(pygame.mouse.get_rel())
        else:
            pygame.mouse.get_rel()

        if keyPress_single(pygame.K_RIGHT):
            tab.page += 1
        if keyPress_single(pygame.K_LEFT):
            tab.page -= 1
        if tab.page < 0:
            tab.page = math.ceil(tab.getNumTiles()/(TILES_MAX_WIDTH*2))-1
        if tab.page > math.ceil(tab.getNumTiles()/(TILES_MAX_WIDTH*2))-1:
            tab.page = 0

def tileExists(tile, layer, dontRemove):
    x, y = 0, 0
    for column in layer:
        for row in column:
            if row == tile and not pygame.Vector2(x, y) in dontRemove:
                return True
                break
            x += 1
        x = 0
        y += 1
    return False

def singleTile(tile, pos):
    global selectedLayer
    mapdataLayers = [mapdata.bg, mapdata.tiles, mapdata.obj, mapdata.enemy]
    while tileExists(tile, mapdataLayers[selectedLayer], [pos]):
        x, y = 0, 0
        for column in mapdataLayers[selectedLayer]:
            for row in column:
                if row == tile:
                    getLayer()[y][x] = 0
                    break
                x += 1
            x = 0
            y += 1

def placeTiles():
    global selectedTile, nearestTile, undoStates, selectedLayer, mouseLift, placable, tool, drawing, bgToggles, popup, canDraw, singleTilesOnly, rotation
    placable = True
    if nearestTile.x < 0 or nearestTile.x > len(mapdata.tiles[0])-1 or nearestTile.y < 0 or nearestTile.y > len(mapdata.tiles)-1:
        placable = False
    if placable:
        placable = not touchingSprite(ui)
    if placable:
        placable = not bgToggles[selectedLayer].toggled
    if placable:
        placable = not popup
    if placable:
        placable = canDraw
    if canDraw and touchingSprite(ui) and pygame.mouse.get_pressed()[0]:
        canDraw = False
    
    if placable:
        if pygame.mouse.get_pressed()[0]:
            if tool == tools.BRUSH:
                if getLayer()[int(nearestTile.y)][int(nearestTile.x)] != selectedTile:
                    undoStates[-1].append([nearestTile, getLayer()[int(nearestTile.y)][int(nearestTile.x)]])
                    if getLayer() == mapdata.obj or getLayer() == mapdata.enemy:
                        tempTile = selectedTile
                        match selectedTile:
                            case 59 | 60:
                                tempTile = [selectedTile, {"Rotation":rotation}]
                            case 62 | 65 | 68:
                                match selectedTile:
                                    case 62:
                                        color = 0
                                    case 65:
                                        color = 1
                                    case 68:
                                        color = 2
                                tempTile = [selectedTile, {"Rotation":rotation, "Color":color}]
                            case 63 | 64 | 66 | 67 | 69 | 70:
                                match selectedTile:
                                    case 63 | 64:
                                        color = 0
                                    case 66 | 67:
                                        color = 1
                                    case 69 | 70:
                                        color = 2
                                tempTile = [selectedTile, {"Color":color}]
                        getLayer()[int(nearestTile.y)][int(nearestTile.x)] = tempTile
                        if selectedTile in singleTilesOnly:
                            singleTile(tempTile, nearestTile)
                    else:
                        getLayer()[int(nearestTile.y)][int(nearestTile.x)] = selectedTile

            if tool == tools.ERASER:
                if getLayer()[int(nearestTile.y)][int(nearestTile.x)] != 0:
                    undoStates[-1].append([nearestTile, getLayer()[int(nearestTile.y)][int(nearestTile.x)]])
                    getLayer()[int(nearestTile.y)][int(nearestTile.x)] = 0

            if not drawing:
                drawing = True

    if mouseLift == 1:
        if drawing:
            undoStates.append([])
            drawing = False
            saved = False
        canDraw = True

    if len(undoStates) > MAX_UNDO_STATES+1:
        undoStates.pop(0)

def keybinds():
    global undoStates, tool, popup, dir, cameraPos, zoom, rotation
    mods = pygame.key.get_mods()
    if mods & pygame.KMOD_CTRL or mods & pygame.KMOD_META:
        if keyPress_single(pygame.K_z) and not pygame.mouse.get_pressed()[0]:
            for tile in undoStates[-2]:
                getLayer()[int(tile[0].y)][int(tile[0].x)] = tile[1]
            undoStates.pop(-2)
            if len(undoStates) < 2:
                undoStates.append([])
        if keyPress_single(pygame.K_s):
            save(dir)
    
    if not popup:
        if keyPress_single(pygame.K_e):
            tool = tools.ERASER
        if keyPress_single(pygame.K_b):
            tool = tools.BRUSH
        if keyPress_single(pygame.K_i):
            popup = popups.INFO
        if keyPress_single(pygame.K_h):
            cameraPos.x, cameraPos.y = 0, 0
        if keyPress_single(pygame.K_0):
            zoom = 1
        if keyPress_single(pygame.K_r):
            rotation += 1
            if rotation > 3:
                rotation = 0
    if keyPress_single(pygame.K_ESCAPE) and popup:
        popup = None

bgToggle, tileToggle, objToggle, enemyToggle = visibilityToggle((WIDTH-180+10, 10), "Background", 0), visibilityToggle((WIDTH-180+10, 50), "Tiles", 1), visibilityToggle((WIDTH-180+10, 90), "Objects", 2), visibilityToggle((WIDTH-180+10, 130), "Enemies", 3)
bgToggles = [bgToggle, tileToggle, objToggle, enemyToggle]

def drawLayerToggle(surface):
    global bgToggles, popup, selectedTextbox
    pygame.draw.rect(surface, (150,150,150), (WIDTH-180, 0, 180, 170))
    pygame.draw.rect(surface, (50,50,50), (WIDTH-180, -4, 184, 174), 4)

    for toggle in bgToggles:
        toggle.update(surface)

txt_lvlName = textInput((130,220,300,60), popups.INFO, info.lvl_name)
txt_lvlAuthor = textInput((130,340,300,60), popups.INFO, info.lvl_author)
txt_musTitle = textInput((130,460,300,60), popups.INFO, info.mus_title)
txt_musArtist = textInput((130,580,300,60), popups.INFO, info.mus_artist)
txt_lvlWidth = textInput((WIDTH-130-300, 220, 300, 60), popups.INFO, len(mapdata.tiles[0]))
txt_lvlHeight = textInput((WIDTH-130-300, 340, 300, 60), popups.INFO, len(mapdata.tiles))

uiTextBoxes = [txt_lvlName, txt_lvlAuthor, txt_musTitle, txt_musArtist, txt_lvlWidth, txt_lvlHeight]

def drawPopups(surface):
    global popup, popups, uiTextBoxes, canDraw
    if popup:
        pygame.draw.rect(surface, (170,170,170), (WIDTH/2-400, 100, 800, HEIGHT-200))
        pygame.draw.rect(surface, (120,120,120), (WIDTH/2-400, 100, 800, HEIGHT-200), 4)

        xbutton = pygame.Rect(WIDTH/2-400+10, 100+10, 40, 40)
        surface.blit(img_xbutton, dest=xbutton)

        if xbutton.collidepoint(pygame.mouse.get_pos()) and pygame.mouse.get_just_pressed()[0]:
            popup = None
            canDraw = False

    else:
        for textbox in uiTextBoxes:
            textbox.selected = False

    if popup == popups.INFO:
        drawText("Level Info", font=font2_xl, rectAlign=align.MIDTOP, rectPos=(WIDTH/2, 100), surf=surface)
        drawText("Level Name", font=font2_l, rectAlign=align.TOPLEFT, rectPos=(WIDTH/2-380, 170), surf=surface)
        drawText("Level Author", font=font2_l, rectAlign=align.TOPLEFT, rectPos=(WIDTH/2-380, 290), surf=surface)

        drawText("Song Title", font=font2_l, rectAlign=align.TOPLEFT, rectPos=(WIDTH/2-380, 410), surf=surface)
        drawText("Song Artist", font=font2_l, rectAlign=align.TOPLEFT, rectPos=(WIDTH/2-380, 530), surf=surface)

        info.lvl_name = txt_lvlName.update(ui, info.lvl_name)
        info.lvl_author = txt_lvlAuthor.update(ui, info.lvl_author)
        info.mus_title = txt_musTitle.update(ui, info.mus_title)
        info.mus_artist = txt_musArtist.update(ui, info.mus_artist)

        tempWidth, tempLength = 0, 0

        tempWidth = txt_lvlWidth.update(ui, tempWidth)
    

def drawUI(surface):
    ui.fill((0,0,0,0))
    tab.draw(ui)
    drawLayerToggle(ui)
    toolbar.draw(ui)
    drawPopups(ui)
    surface.blit(ui)

def update(surf, scroll, mouselift, recentkey, unicode):
    global prevKeys, mouseScroll, zoom, mouseLift, recentKey, recentLetter, cameraPos, popup
    surf.fill((255,255,255))
    surf.blit(lvlassets.bg, dest=((cameraPos.x/2%WIDTH), 0))
    surf.blit(lvlassets.bg, dest=((cameraPos.x/2%WIDTH-WIDTH), 0))
    editing = True
    moveMap()

    drawMap(surf)

    placeTiles()

    keybinds()

    prevKeys = pygame.key.get_pressed()

    drawUI(surf)

    if not popup:
        zoom += scroll/100
    zoom = pygame.math.clamp(zoom, 0.4, 2)

    mouseLift = mouselift
    recentKey = recentkey
    recentLetter = unicode

    return editing