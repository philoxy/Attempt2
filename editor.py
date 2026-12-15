import pygame, json, math, copy
pygame.init()
from shared import *

mus_editor.play(loops=-1)

img_eye = loadimg('assets/ui/visible.png')
img_eye_shut = loadimg('assets/ui/invisible.png')

img_eye = pygame.transform.scale_by(img_eye, 2)
img_eye_shut = pygame.transform.scale_by(img_eye_shut, 2)

img_tools = loadimg('assets/ui/brushes.png')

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

editorDir = 'assets/editor/'
cameraPos = pygame.math.Vector2(0,0)
world = 'testWorld'
mapname = 'level1'
dir = f'{editorDir}{world}/{mapname}.map'

ui = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)

zoom = 1
mouseScroll = 0
mouseLift = 0
placable = False
drawing = False

class tools:
    BRUSH = 0
    ERASER = 1

tool = tools.BRUSH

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

selectedLayer = 1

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
        self.tab = pygame.Surface((120, 35), pygame.SRCALPHA)
        pygame.draw.rect(self.tab, (50,50,50), (0,0,120,35), border_radius=10)
        pygame.draw.rect(self.tab, (50,50,50), (0, 25, 120, 10))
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

        if selectedLayer == 0 or selectedLayer == 1:
            tempTilesets = [0, 1]
            if self.selectedTileset > 1:
                self.selectedTileset = 0
        elif selectedLayer == 2:
            tempTilesets = [2]
            self.selectedTileset = 2

        tabCount = 0
        for tab in tempTilesets:
            yOffset = 0
            if tab == self.selectedTileset:
                yOffset = -5
            pos = (20+140*tabCount, HEIGHT-120-30+yOffset)
            tempTab = copy.copy(self.tab)
            if tab == self.selectedTileset:
                tempTab.fill((50,50,50,150), special_flags=pygame.BLEND_RGBA_MULT)
            text, rect = drawText(self.tabTexts[tab], font=font)
            rect.topleft = (5, 5)
            tempTab.blit(text, rect)
            tempTab.blit(tilesets[tab], area=(0,0,40,40), dest=(120-40-5, 5))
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
                pos = pygame.math.Vector2(((getTrueTile(tile)-1)%TILES_MAX_WIDTH)*55+25, int((getTrueTile(tile)-1-TILES_MAX_WIDTH*2*self.page)/TILES_MAX_WIDTH)*60+10 + HEIGHT-120)
                self.bg.blit(getTile(tile), dest=pos)
                if selectedTile == tile:
                    self.bg.blit(self.selected, dest=(pos.x-5, pos.y-5))
                self.select(pos, tile)

        surface.blit(self.bg)

tab = tileTab()

class visibilityToggle:
    def __init__(self, pos, text, layer):
        self.toggled = False
        self.pos = pygame.math.Vector2(pos)
        self.text = text
        self.surf = pygame.Surface((160, 30), pygame.SRCALPHA)
        self.text, self.textRect = drawText(self.text)
        self.textRect.topright = (160, 0) 
        self.layer = layer
        self.toggleRect = pygame.Rect(self.pos, (20, 20))
        self.textClickRect = pygame.Rect(self.pos.x+160-self.textRect.width, self.pos.y, self.textRect.width, 20)

    def update(self, surf):
        global selectedLayer
        self.surf.fill((0,0,0,0))
        if self.toggleRect.collidepoint(pygame.mouse.get_pos()) and pygame.mouse.get_just_pressed()[0]:
            self.toggled = not self.toggled

        if self.toggled:
            img = img_eye_shut
        else:
            img = img_eye

        if self.textClickRect.collidepoint(pygame.mouse.get_pos()) and pygame.mouse.get_just_pressed()[0]:
            selectedLayer = self.layer

        if self.layer == selectedLayer:
            tempRect = (160-self.textClickRect.width, 0, self.textClickRect.width, 20)
            pygame.draw.rect(self.surf, (170, 170, 255), tempRect)

        self.surf.blit(self.text, self.textRect)
        self.surf.blit(img, dest=(0,0))
        surf.blit(self.surf, dest=self.pos)

class Toolbar:
    def __init__(self, toolList, pos):
        self.tools = toolList
        self.pos = pygame.math.Vector2(pos)
        self.surf = pygame.Surface((60+10+30*len(self.tools), 40), pygame.SRCALPHA)
        self.surf.fill((0,0,0))

    def draw(self, surface):
        global tool
        self.surf.fill((0,0,0))
        text, rect = drawText("Tools", font=font_s)
        rect.topleft = (10, 10)
        self.surf.blit(text, rect)
        for index, tooly in enumerate(self.tools):
            tempRect = pygame.Rect(60+10+30*index, 10, 20, 20)
            if tempRect.collidepoint(pygame.mouse.get_pos()) and pygame.mouse.get_pressed()[0]:
                tool = tooly
            if tool == tooly:
                pygame.draw.rect(self.surf, (140, 140, 140), (60+10+30*index-2, 8, 24, 24))
            self.surf.blit(img_tools, dest=(60+10+30*index, 10), area=(20*tooly, 0, 20, 20))
        surface.blit(self.surf, dest=self.pos)


toolbar = Toolbar([tools.BRUSH, tools.ERASER], (0,0))

def getTilesets(tileset):
    global tilesets
    tilesets = tileset

def touchingSprite(surface):
    try:
        return surface.get_at(pygame.mouse.get_pos()).a
    except IndexError:
        return False

def loadMap(directory):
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
    
mapSurf = pygame.Surface((len(mapdata.tiles)*40, len(mapdata.tiles[0])*40), pygame.SRCALPHA)

def drawMap(surface):
    global mapSurf, selectedTile, nearestTile, zoom, placable, visibleLayers, bgToggles
    mapSurf.fill((0,0,0,0))

    mapdataLayers = [mapdata.bg, mapdata.tiles, mapdata.obj, mapdata.enemy]

    x, y = 0, 0
    for column in mapdataLayers[selectedLayer]:
        for row in column:
            if row == 0 or bgToggles[selectedLayer].toggled:
                pygame.draw.rect(mapSurf, (100, 100, 100), (x*40+1, y*40+1, 38, 38), round(4/zoom))
            x += 1
        x = 0
        y += 1

    for layer in range(len(mapdataLayers)):
        if not bgToggles[layer].toggled:
            layer = mapdataLayers[layer]
            x, y = 0, 0
            for column in layer:
                for row in column:
                    mapSurf.blit(getTile(row), dest=(x*40, y*40))
                    x += 1
                x = 0
                y += 1

        nearestTile = pygame.math.Vector2(pygame.mouse.get_pos()-cameraPos)/zoom
        nearestTile.x = int(nearestTile.x/40)
        nearestTile.y = int(nearestTile.y/40)

    if placable:
        tempTile = getTile(selectedTile)
        tempTile.set_alpha(255/2)
        mapSurf.blit(tempTile, dest=nearestTile*40)

    tempMap = pygame.transform.scale_by(mapSurf, zoom)

    surface.blit(tempMap, dest=cameraPos)

def moveMap():
    global cameraPos
    if keyPress(pygame.K_w):
        cameraPos.y += 5
    if keyPress(pygame.K_a):
        cameraPos.x += 5
    if keyPress(pygame.K_s):
        cameraPos.y -= 5
    if keyPress(pygame.K_d):
        cameraPos.x -= 5

    if pygame.mouse.get_pressed()[1]:
        cameraPos += pygame.math.Vector2(pygame.mouse.get_rel())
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

def placeTiles():
    global selectedTile, nearestTile, undoStates, selectedLayer, mouseLift, placable, tool, drawing, bgToggles
    placable = True
    if nearestTile.x < 0 or nearestTile.x > len(mapdata.tiles[0])-1 or nearestTile.y < 0 or nearestTile.y > len(mapdata.tiles)-1:
        placable = False
    if placable:
        placable = not touchingSprite(ui)
    if placable:
        placable = not bgToggles[selectedLayer].toggled
    
    if placable:
        if pygame.mouse.get_pressed()[0]:
            if tool == tools.BRUSH:
                if getLayer()[int(nearestTile.y)][int(nearestTile.x)] != selectedTile:
                    undoStates[-1].append([nearestTile, getLayer()[int(nearestTile.y)][int(nearestTile.x)]])
                    getLayer()[int(nearestTile.y)][int(nearestTile.x)] = selectedTile

            if tool == tools.ERASER:
                if getLayer()[int(nearestTile.y)][int(nearestTile.x)] != 0:
                    undoStates[-1].append([nearestTile, getLayer()[int(nearestTile.y)][int(nearestTile.x)]])
                    getLayer()[int(nearestTile.y)][int(nearestTile.x)] = 0

            if not drawing:
                drawing = True

    if mouseLift == 1 and drawing:
        undoStates.append([])
        drawing = False

    if len(undoStates) > MAX_UNDO_STATES+1:
        undoStates.pop(0)


def keybinds():
    global undoStates, tool
    mods = pygame.key.get_mods()
    if mods & pygame.KMOD_CTRL:
        if keyPress_single(pygame.K_z) and not pygame.mouse.get_pressed()[0]:
            for tile in undoStates[-2]:
                getLayer()[int(tile[0].y)][int(tile[0].x)] = tile[1]
            undoStates.pop(-2)
            if len(undoStates) < 2:
                undoStates.append([])
    
    if keyPress_single(pygame.K_e):
        tool = tools.ERASER
    if keyPress_single(pygame.K_b):
        tool = tools.BRUSH


bgToggle, tileToggle, objToggle, enemyToggle = visibilityToggle((WIDTH-180+10, 10), "Background", 0), visibilityToggle((WIDTH-180+10, 50), "Tiles", 1), visibilityToggle((WIDTH-180+10, 90), "Objects", 2), visibilityToggle((WIDTH-180+10, 130), "Enemies", 3)
bgToggles = [bgToggle, tileToggle, objToggle, enemyToggle]

def drawLayerToggle(surface):
    global bgToggles
    pygame.draw.rect(surface, (150,150,150), (WIDTH-180, 0, 180, 170))
    pygame.draw.rect(surface, (50,50,50), (WIDTH-180, -4, 184, 174), 4)

    for toggle in bgToggles:
        toggle.update(surface)

def drawUI(surface):
    ui.fill((0,0,0,0))
    tab.draw(ui)
    drawLayerToggle(ui)
    toolbar.draw(ui)

    surface.blit(ui)

def update(surf, scroll, mouselift):
    global prevKeys, mouseScroll, zoom, mouseLift
    surf.fill((255,255,255))
    editing = True
    moveMap()

    drawMap(surf)

    placeTiles()

    keybinds()

    prevKeys = pygame.key.get_pressed()

    drawUI(surf)

    zoom += scroll/100
    zoom = pygame.math.clamp(zoom, 0.4, 2)

    mouseLift = mouselift

    return editing