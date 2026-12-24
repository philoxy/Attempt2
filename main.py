# by Philooxy | https://philoxy.github.io/

import os
os.environ['PYGAME_HIDE_SUPPORT_PROMPT'] = '1'
import pygame, xml.etree.ElementTree as ET, math, sys, time, json
import editor
from shared import *

prevKeys = [False for _ in range(len(pygame.key.get_pressed()))]

class optTypes:
    ENTER = 0
    INCREMENT = 1
    BACK = 2
    QUIT = 3
    TOGGLE = 4
    FUNCTION = 5

class skins:
    SODA = 'soday'
    DONNIE = 'donnie'
    EVILSODA = 'evilsoday'
    PIN = 'yellowpin'
    TESTY = 'mt2guy'

class coinTypes:
    CD = 0
    SHERBET = 1

buttonColors = [(255,0,0), (0,255,0), (0,0,255)]

img_obj = loadimg('assets/objects.png')
img_flag = loadimg('assets/flags.png')
img_rock = loadimg('assets/tilesets/rock.png')
img_grass = loadimg('assets/tilesets/grass.png')
img_coin = loadimg('assets/collectables.png')
img_extra = loadimg('assets/tilesets/objects.png')
img_enemy = loadimg('assets/tilesets/enemies.png')

img_cursor = loadimg('assets/cursor.png')
img_pinsor = loadimg('assets/cursor2.png')
img_note = loadimg('assets/note.png')

editor.getTilesets([img_rock, img_grass, img_extra, img_enemy])

def ease(t):
    return 1 - ((1 - t) ** 3)

def collide(object, rect, direction):
    global currentMap
    collided = False
    doCollide = True
    if isinstance(object, Player):
        if object.deathType != '':
            doCollide = False
    if doCollide:
        if direction == 'x':
            if 0 < int(object.rect[1]+object.rect[3]-rect[1]) <= 10 and object.yVel == 0:
                direction = 'y'
                return
            colliding = rect.colliderect(object.rect)
            if (object.rect[0]-object.prevPos[0]) <= 0:
                changeX = 0.1
            elif (object.rect[0]-object.prevPos[0]) > 0:
                changeX = -0.1

            if colliding:
                object.prevPos = object.rect
                collided = True

            while colliding:
                object.rect = changePos(object.rect, changeX, 0)
                object.xVel = 0
                colliding = rect.colliderect(object.rect)

        if direction == 'y':
            colliding = rect.colliderect(object.rect)
            if (object.rect[1]-object.prevPos[1]) < 0:
                changeY = 0.1
            elif (object.rect[1]-object.prevPos[1]) >= 0:
                changeY = -0.1

            while colliding:
                if isinstance(object, Player):
                    if changeY == -0.1:
                        object.jumps[1] = object.jumps[0]
                        object.coyoteTime = 8
                if object.yVel > 0:
                    object.onGround = True
                object.rect = changePos(object.rect, 0, changeY)
                object.yVel = 0
                colliding = rect.colliderect(object.rect)
                collided = True
            if int(object.rect[1]+object.rect[3]-rect[1]) <= 10 and object.yVel == 0 and isinstance(object, Player) and collided:
                if object.cameraPos[1] <= 0 or object.cameraPos[1] >= -(len(currentMap.map))*TILESIZE+HEIGHT:
                    object.cameraPos = (object.cameraPos[0], object.cameraPos[1]-(object.rect[1]-object.prevPos[1]))
                    object.offsetY += (object.rect[1]-object.prevPos[1])
    return collided


def sideCollide(object, rect, side, offset=0):
    collided = False
    try:
        tempPrevPos = object.prevPos
    except AttributeError:
        tempPrevPos = object.rect
    if object.rect.colliderect(rect):
        match side:
            case 0: #top
                rect1PrevSide, rect1Side, rect2Side = tempPrevPos.bottom, object.rect.bottom, rect.top
            case 1: #left
                rect1PrevSide, rect1Side, rect2Side = tempPrevPos.right, object.rect.right, rect.left
            case 2: #bottom
                rect1PrevSide, rect1Side, rect2Side = tempPrevPos.top, object.rect.top, rect.bottom
            case 3: #right
                rect1PrevSide, rect1Side, rect2Side = tempPrevPos.left, object.rect.left, rect.right
        collided = (rect1PrevSide <= rect2Side+offset and rect1Side >= rect2Side+offset) or (rect1PrevSide >= rect2Side+offset and rect1Side <= rect2Side+offset)
    return collided

class fadelayer:
    def __init__(self):
        self.timer = 0
        self.add = 0
        self.start = 0
        self.end = 0
        self.done = True
        self.color = pygame.Color(255,255,255)
        self.surf = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)

    def fade(self, start, end, add, color):
        self.start, self.end, self.add, self.color = start, end, add, pygame.Color(color)
        self.done = False
        self.timer = 0
        self.surf.fill(self.color)
        if self.add <= 0:
            self.add = 1

    def draw(self, surface):
        alpha = pygame.math.clamp(int(pygame.math.lerp(self.start, self.end, ease(self.timer))), 0, 255)
        self.timer += self.add
        self.done = self.timer >= 1
        if alpha == 255:
            surface.fill(self.color)
        elif alpha > 0:
            self.surf.set_alpha(alpha)
            surface.blit(self.surf)

fadeLayer = fadelayer()
brightness = fadelayer()
brightness.fade(0, 0, 1, (10,0,0))

def isOn(bool):
    if bool:
        text = 'On'
    else:
        text = 'Off'
    return text

#objects
class Spring:
    def __init__(self, x, y, rotation):
        self.pos = (x, y)
        self.activateTimer = 0
        self.boingness = 15
        self.rotation = rotation
        match rotation:
            case 0:
                x, y, w, h = 0, TILESIZE-25, TILESIZE, 15
            case 1:
                x, y, w, h = 10, 0, 15, TILESIZE
            case 2:
                x, y, w, h = 0, 10, TILESIZE, 15
            case 3:
                x, y, w, h = TILESIZE-25, 0, 15, TILESIZE
        self.rect = pygame.Rect(self.pos[0]+x, self.pos[1]+y, w, h)

        self.image_unboing = pygame.Surface((TILESIZE, TILESIZE), pygame.SRCALPHA)
        self.image_unboing.blit(img_obj, area=(0, 0, TILESIZE, TILESIZE))
        self.image_unboing = pygame.transform.rotate(self.image_unboing, -rotation*90)

        self.image_boing = pygame.Surface((TILESIZE, TILESIZE), pygame.SRCALPHA)
        self.image_boing.blit(img_obj, area=(TILESIZE, 0, TILESIZE, TILESIZE))
        self.image_boing = pygame.transform.rotate(self.image_boing, -rotation*90)

        self.image = self.image_unboing
        self.collided = False

    def collide(self, object):
        if self.rect.colliderect(object.rect):
            match self.rotation:
                case 0:
                    if isinstance(object, Player):
                        if object.currentAbility[0] == "gp":
                            object.yVel = -self.boingness*1.2
                        else:
                            object.yVel = -self.boingness
                    else:
                        object.yVel = -self.boingness
                case 1:
                    object.xVel = self.boingness
                    object.facing = 1
                case 2:
                    object.yVel = self.boingness
                case 3:
                    object.xVel = -self.boingness
                    object.facing = -1
            if isinstance(object, Player) and self.rotation == 0:
                object.jumps[1] = 1
            self.activateTimer = 30

            playSound = False

            for player in playerList:
                if self in getNearbyObjects(player):
                    playSound = True
                    break

            if playSound and self.collided != object:
                snd.spring.stop()
                snd.spring.play()
            self.collided = object
        else:
            self.collided = False


    def update(self, player):
        if self.activateTimer > 0:
            self.activateTimer -= 1
            self.image = self.image_boing
        else:
            self.image = self.image_unboing

    def draw(self, player=None):
        global playerList

        if player != None:
            player.camera.blit(self.image, dest=(int(player.cameraPos[0])+self.pos[0], int(player.cameraPos[1])+self.pos[1]))
            self.collide(player)
        if SHOWHITBOXES:
            pygame.draw.rect(player.camera, (255, 0, 0), (int(player.cameraPos[0])+self.rect[0], int(player.cameraPos[1])+self.rect[1], self.rect[2], self.rect[3]))
        
class Goal:
    def __init__(self, x, y, type):
        self.type = type
        self.pos = (x, y-TILESIZE/2)
        self.rect = pygame.Rect(self.pos[0], self.pos[1], TILESIZE, TILESIZE*1.5)
        if type == 'normal':
            self.sprite = (0, 0, TILESIZE, TILESIZE*1.5)
        elif type == 'secret':
            self.sprite = (TILESIZE, 0, TILESIZE, TILESIZE*1.5)
        self.frame = 0
        self.anim = 0

    def collide(self, player):
        if (self.rect.colliderect(player.rect) or player.won == self.type) and player.deathType == '':
            player.win(self.type)

    def draw(self, player):
        player.camera.blit(img_flag, dest=(int(player.cameraPos[0])+self.pos[0], int(player.cameraPos[1])+self.pos[1]), area=(self.sprite[0], self.frame*(TILESIZE*1.5), self.sprite[2], self.sprite[3]))
        self.collide(player)
        self.anim += 1
        if self.anim > 59:
            self.anim = 0
        self.frame = math.floor(self.anim/20)
        if SHOWHITBOXES:
            pygame.draw.rect(player.camera, (0, 0, 255), (int(player.cameraPos[0])+self.rect[0], int(player.cameraPos[1])+self.rect[1], self.rect[2], self.rect[3]))

class Spike:
    def __init__(self, x, y, rotation):
        self.pos = (x, y)
        self.sprite = (80, 0, 40, 40)
        match rotation:
            case 0:
                x, y, w, h = 16, 10, 8, 20 #less random values
            case 1:
                x, y, w, h = 10+8, 16, 20, 8
            case 2:
                x, y, w, h = 16, 10, 8, 20
            case 3:
                x, y, w, h = 10+8, 16, 20, 8
        self.rect = pygame.Rect(self.pos[0]+x, self.pos[1]+y, w, h)
        self.image = pygame.Surface((40, 40), pygame.SRCALPHA)
        self.image.blit(img_obj, area=self.sprite)
        self.image = pygame.transform.rotate(self.image, -rotation*90)

    def collide(self, object):
        if self.rect.colliderect(object.rect):
            if isinstance(object, Player):
                if object.deathType == '' and (object.deathType == '' or not object.won):
                    object.hurt(self)

    def draw(self, player):
        player.camera.blit(self.image, dest=(int(player.cameraPos[0])+self.pos[0], int(player.cameraPos[1])+self.pos[1]))
        if SHOWHITBOXES:
            pygame.draw.rect(player.camera, (255, 255, 0), (int(player.cameraPos[0])+self.rect[0], int(player.cameraPos[1])+self.rect[1], self.rect[2], self.rect[3]))

class Text:
    def __init__(self, x, y, text, fontsize):
        tempFont = pygame.font.Font('assets/font/95.otf', int(fontsize))
        self.text, self.rect = drawText(text, tempFont)
        self.rect.topleft = (float(x), float(y)+TILESIZE)

    def draw(self, player):
        global playerList
        if len(playerList) == 1:
            player.camera.blit(self.text, dest=(int(player.cameraPos[0])+self.rect[0], int(player.cameraPos[1])+self.rect[1] ))

class Checkpoint:
    def __init__(self, x, y):
        self.rect = pygame.Rect(x, y, TILESIZE, TILESIZE)
        self.sprite = (120, 0, 40, 40)

    def update(self, player):
        if self.rect.colliderect(player.rect) and player.checkpoint != self and (player.deathType == '' and not player.won):
            player.checkpoint = self
            player.lastCheckpoint = (self.rect[0], self.rect[1])
            player.health = currentMap.maxHP

    def draw(self, player):
        if player.checkpoint == self:
            self.sprite = (160, 0, 40, 40)
        else:
            self.sprite = (120, 0, 40, 40)
        player.camera.blit(img_obj, dest=(int(player.cameraPos[0]+self.rect[0]), int(player.cameraPos[1]+self.rect[1]+math.sin(player.timer/20)*4-4)), area=self.sprite)
        if SHOWHITBOXES:
            pygame.draw.rect(player.camera, (0, 255, 0), (int(player.cameraPos[0])+self.rect[0], int(player.cameraPos[1])+self.rect[1], self.rect[2], self.rect[3]))

class Door:
    def __init__(self, x, y, color):
        self.rect = pygame.Rect(x, y, TILESIZE, TILESIZE)
        self.unlocked = False
        self.defaultUnlocked = False
        self.unlockable = False
        self.color = buttonColors[color]
        self.image = pygame.Surface((TILESIZE, TILESIZE), pygame.SRCALPHA)

    def objectCollide(self):
        global playerList, currentMap
        collided = False
        rects = []
        tempRect = pygame.FRect(self.rect[0]+1, self.rect[1]+1, self.rect[2]-2, self.rect[3]-2)
        for player in playerList:
            if player.canMove:
                rects.append(player.rect)
        for objects in getNearbyObjects(self.rect):
            if isinstance(objects, Enemy) and not objects.dead:
                rects.append(objects.rect)
        for rect in rects:
            if rect.colliderect(tempRect):
                collided = True
                break
        return collided

    def draw(self, player):
        if not self.unlocked:
            self.image.fill(self.color)
            self.sprite = (TILESIZE*2, TILESIZE, TILESIZE, TILESIZE)
        else:
            self.image.fill((0,0,0,0))
            self.sprite = (TILESIZE*3, TILESIZE, TILESIZE, TILESIZE)
        self.image.blit(img_obj, area=self.sprite)
        self.image.fill(self.color, special_flags=pygame.BLEND_RGB_MULT)
        player.camera.blit(self.image, dest=(int(player.cameraPos[0])+self.rect[0], int(player.cameraPos[1])+self.rect[1]))

class Button:
    def __init__(self, x, y, rotation, color):
        self.color = buttonColors[color]
        y += TILESIZE
        self.pos = (x, y)
        self.imagePos = (x, y)
        self.rotation = rotation
        self.pressed = False
        self.pressing = False
        match self.rotation:
            case 0:
                x, y, w, h = 0, TILESIZE-5, TILESIZE, 5
                x2, y2, w2, h2 = 6, TILESIZE-13, 28, 8
                x3, y3, w3, h3 = x2, y2+4, w2, h2-4
                self.imagePos = (self.pos[0], self.pos[1]-5)
                self.pos = (self.pos[0], self.pos[1]-TILESIZE)
            case 1:
                x, y, w, h = 0, 0, 5, TILESIZE
                x2, y2, w2, h2 = 5, 6, 8, 28
                x3, y3, w3, h3 = x2, y2, w2-4, h2
                self.imagePos = (self.pos[0], self.pos[1]+TILESIZE-5)
            case 2:
                x, y, w, h = 0, 0, TILESIZE, 5
                x2, y2, w2, h2 = 6, 5, 28, 8
                x3, y3, w3, h3 = x2, y2, w2, h2-4
                self.imagePos = (self.pos[0]-TILESIZE, self.pos[1]+TILESIZE-5)
                self.pos = (self.pos[0]-TILESIZE, self.pos[1])
            case 3:
                x, y, w, h = TILESIZE-5, 0, 5, TILESIZE
                x2, y2, w2, h2 = TILESIZE-13, 6, 8, 28
                x3, y3, w3, h3 = x2+4, y2, w2-4, h2
                self.imagePos = (self.pos[0]-TILESIZE, self.pos[1]-5)
                self.pos = (self.pos[0]-TILESIZE, self.pos[1]-TILESIZE)

        self.image = pygame.Surface((TILESIZE, TILESIZE), pygame.SRCALPHA)

        self.rect = pygame.Rect(self.pos[0]+x, self.pos[1]+y, w, h)
        self.buttonrect = pygame.Rect(self.pos[0]+x2, self.pos[1]+y2, w2, h2)
        self.buttonrect_pressed = pygame.Rect(self.pos[0]+x3, self.pos[1]+y3, w3, h3)

        self.rect_button = self.buttonrect_pressed
        self.sprite_buttonrect = pygame.Rect(self.buttonrect[0]-self.pos[0], self.buttonrect[1]-self.pos[1], self.buttonrect[2], self.buttonrect[3])
        self.sprite_buttonrect_pressed = pygame.Rect(self.buttonrect_pressed[0]-self.pos[0], self.buttonrect_pressed[1]-self.pos[1], self.buttonrect_pressed[2], self.buttonrect_pressed[3])
        self.sprite_rect_button = self.sprite_buttonrect

        x, y, w, h = 0, 0, 0, 0

        match self.rotation:
            case 0:
                y, h = -1, 1
            case 1:
                x, w, = 0, 1
            case 2:
                y, h = 0, 1
            case 3:
                x, w, = -1, 1
        self.press_buttonrect = pygame.Rect(self.buttonrect[0]+x, self.buttonrect[1]+y, self.buttonrect[2]+w, self.buttonrect[3]+h)

        self.pressing = False

    def update(self, player):
        global currentMap, playerList

        collided = False
        for p in playerList:
            if p.rect.colliderect(self.press_buttonrect):
                collided = True
                break
        for e in currentMap.enemies:
            if collided:
                break
            if e.rect.colliderect(self.press_buttonrect):
                collided = True
                break
        if collided:
            if not self.pressing:

                unlock = True
                for door in currentMap.doors:
                    if door.color == self.color:
                        if door.objectCollide():
                            unlock = False
                            break
                self.pressed = True
                if unlock:
                    self.pressing = True
                    snd.button.stop()
                    snd.button.play()


                    for door in currentMap.doors:
                        if door.color == self.color:
                            door.unlocked = not door.unlocked

        if not collided:
            self.pressing = False
            self.pressed = False

    def draw(self, player):

        if not self.pressed:
            self.sprite = (0, TILESIZE, TILESIZE, TILESIZE)
            #self.rect_button = self.buttonrect
            self.sprite_rect_button = self.sprite_buttonrect
        else:
            self.sprite = (TILESIZE, TILESIZE, TILESIZE, TILESIZE)
            self.rect_button = self.buttonrect_pressed
            self.sprite_rect_button = self.sprite_buttonrect_pressed

        self.image.fill((0,0,0,0))
        self.image.blit(img_obj, area=self.sprite)
        self.image.fill(self.color, special_flags=pygame.BLEND_RGB_MULT)
        self.image.blit(img_obj, area=(TILESIZE*4, TILESIZE, TILESIZE, TILESIZE))
        self.image = pygame.transform.rotate(self.image, -self.rotation*90)

        player.camera.blit(self.image, dest=(int(player.cameraPos[0])+self.imagePos[0], int(player.cameraPos[1])+self.imagePos[1]-TILESIZE+5))
        if SHOWHITBOXES:
            pygame.draw.rect(player.camera, (0, 0, 255), (int(player.cameraPos[0])+self.rect[0], int(player.cameraPos[1])+self.rect[1], self.rect[2], self.rect[3]))
            pygame.draw.rect(player.camera, (0, 255, 255), (int(player.cameraPos[0])+self.buttonrect[0], int(player.cameraPos[1])+self.buttonrect[1], self.buttonrect[2], self.buttonrect[3]))
            pygame.draw.rect(player.camera, (255, 0, 255), (int(player.cameraPos[0])+self.press_buttonrect[0], int(player.cameraPos[1])+self.press_buttonrect[1], self.press_buttonrect[2], self.press_buttonrect[3]))

class Collectable:
    def __init__(self, x, y, type=coinTypes.CD):
        if type == coinTypes.CD:
            self.rect = pygame.Rect(x+5, y+5, 30, 30)
        elif type == coinTypes.SHERBET:
            self.rect = pygame.Rect(x+5, y, 20, 30)
        self.got = False
        self.gotTimer = -1
        self.anim = 0
        self.frame = 0
        self.image = pygame.Surface((30, 30), pygame.SRCALPHA)
        self.type = type

    def draw(self, player):
        if self.gotTimer == -1:
            self.sprite = (-(self.frame%4*30), 0, 30, 30)
        elif self.gotTimer > 0:
            self.gotTimer -= 1
            self.sprite = (-130, 0, 30, 30)
            if self.gotTimer == 0:
                self.got = True

        self.image.fill((0,0,0,0))

        if self.type == coinTypes.CD:
            frameMax = 8
        elif self.type == coinTypes.SHERBET:
            frameMax = 3

        self.frame = int(pygame.time.get_ticks()%(500*frameMax)/500)

        self.sprite = (self.sprite[0], self.sprite[1]-self.type*30, self.sprite[2], self.sprite[3])

        self.image.blit(img_coin, self.sprite)

        if self.type == coinTypes.CD:

            if 4 <= self.frame <= 7 and self.gotTimer == -1:
                self.image = pygame.transform.flip(self.image, True, False)
                
        if not(self.gotTimer == 0):
            player.camera.blit(self.image, dest=(int(player.cameraPos[0])+self.rect[0], int(player.cameraPos[1])+self.rect[1]))
            if SHOWHITBOXES:
                pygame.draw.rect(player.camera, (200, 200, 255), (int(player.cameraPos[0])+self.rect[0], int(player.cameraPos[1])+self.rect[1], self.rect[2], self.rect[3]))

    def collide(self, player):
        global playerList, currentMap

        if self.rect.colliderect(pygame.Rect(player.rect)) and self.gotTimer == -1 and (player.deathType == '' and not player.won):
            if self.type == coinTypes.CD:
                snd.twinkle.play()
                for players in playerList:
                    players.coins += 1
                self.gotTimer = 7
            elif self.type == coinTypes.SHERBET:
                self.gotTimer = 0
                if player.health < currentMap.maxHP:
                    player.health += 1
            
class Bridge:
    def __init__(self, x, y):
        self.rect = pygame.Rect(x, y, TILESIZE, 5)

    def collide(self, player):
        if isinstance(player, Player):
            if self.rect.colliderect(pygame.Rect(player.rect)) and not keyPress(player.controls[1]) and not keyPress(player.controls[3]):
                player.crouchTimer += 1
            collision = True
            if player.crouchTimer > 30:
                collision = False
                if player.yVel == 0 or not player.crouching:
                    player.crouchTimer = 0
        else:
            collision = True
        if player.prevPos[1]+player.prevPos[3] <= self.rect[1]+1 and player.rect[1]+player.rect[3] >= self.rect[1] and collision:
            collide(player, self.rect, 'y')

    def draw(self, player):
        player.camera.blit(img_obj, dest=(int(player.cameraPos[0])+self.rect[0], int(player.cameraPos[1])+self.rect[1]), area=(160, 80, 40, 40))
        if SHOWHITBOXES:
            pygame.draw.rect(player.camera, (200, 200, 255), (int(player.cameraPos[0])+self.rect[0], int(player.cameraPos[1])+self.rect[1], self.rect[2], self.rect[3]))

def enemymove_normal(enemy):
    global currentMap, playerList
    enemy.rect = changePos(enemy.rect, enemy.xVel, 0)
    collided = False

    if not enemy.dead:
        if abs(enemy.xVel) <= 1:
            enemy.xVel = enemy.facing*enemy.speed
        else:
            enemy.xVel *= 0.9

    enemy.rect = changePos(enemy.rect, enemy.xVel, 0)

    if not enemy.dead:

        for button in currentMap.buttons:
            if button.rotation != 0:
                collide(enemy, button.rect, 'x')
                collide(enemy, button.rect_button, 'x')
            else:
                collide(enemy, button.rect_button, 'x')
                collide(enemy, button.rect, 'x')
        for door in currentMap.doors:
            if not door.unlocked:
                collide(enemy, door.rect, 'x')
        for tile in getNearbyTiles(enemy):
            collide(enemy, tile.rect, 'x')
        for player in playerList:
            if not enemy.dead and enemy.rect.colliderect(player.rect) and not sideCollide(player, enemy.rect, 0):
                player.hurt(enemy)
        for obj in currentMap.objects:
            if isinstance(obj, Spring):
                obj.collide(enemy)

        if enemy.xVel == 0:
            enemy.facing *= -1
            enemy.turned = True
            enemy.xVel = enemy.facing*enemy.speed
        else:
            enemy.turned = False

        if enemy.rect[0] < 0:
            enemy.rect = setPos(enemy.rect, 0, enemy.rect[1])
            enemy.facing = 1

        if enemy.rect[0]+enemy.rect[2] > len(currentMap.map[0])*TILESIZE:
            enemy.rect = setPos(enemy.rect, len(currentMap.map[0])*TILESIZE-enemy.rect[2], enemy.rect[1])
            enemy.facing = 0

    enemy.yVel += currentMap.grav/2

    enemy.rect = changePos(enemy.rect, 0, enemy.yVel)

    if not enemy.dead:
        for button in currentMap.buttons:
            if button.rotation != 0:
                collide(enemy, button.rect, 'y')
                collide(enemy, button.rect_button, 'y')
            else:
                collide(enemy, button.rect_button, 'y')
                collide(enemy, button.rect, 'y')
        for door in currentMap.doors:
            if not door.unlocked:
                collide(enemy, door.rect, 'y')
        for obj in currentMap.objects:
            if isinstance(obj, Bridge):
                obj.collide(enemy)
            if isinstance(obj, Spike):
                if enemy.rect.colliderect(obj.rect):
                    enemy.dead = True
                    enemy.yVel = -currentMap.grav*8
        for player in playerList:
            if sideCollide(player, enemy.rect, 0) and player.invuln != -1 and not player.deathType:
                enemy.dead = True
                enemy.yVel = -currentMap.grav*8
                player.yVel = -player.yVel*0.8
                player.jumps[1] = 1
        for obj in currentMap.objects:
            if isinstance(obj, Spring):
                obj.collide(enemy)

    if not enemy.dead:
        for tile in getNearbyTiles(enemy):
            collide(enemy, tile.rect, 'y')

        enemy.anim += 1
        if enemy.anim > 119:
            enemy.anim = 0

        enemy.frame = int(enemy.anim/30)

    if enemy.dead:
        enemy.frame = 4

    enemy.image.fill((0,0,0,0))
    enemy.image.blit(enemy.spritesheet, area=(enemy.frame*40, 0, 40, 30))
    
    if enemy.facing == -1 and not enemy.turned:
        enemy.image = pygame.transform.flip(enemy.image, True, False)

class Enemy:
    def __init__(self, x, y, type):
        self.type = type
        self.spritesheet = loadimg(f'assets/enemies/{type}.png')
        self.originalPos = (x, y)
        self.reset()
        if self.type == "evilbrick":
            self.image = pygame.Surface((40, 30), pygame.SRCALPHA)

    def reset(self):
        self.anim = 0
        self.frame = 0
        self.xVel, self.yVel = 0, 0
        self.dead, self.deathTimer = 0, 0
        if self.type == "evilbrick":
            self.turned = True
            self.facing = 1
            self.speed = 0.5
            self.rect = pygame.Rect(self.originalPos[0], self.originalPos[1]-30, 40, 30)
        self.prevPos = self.rect

    def draw(self, player):
        player.camera.blit(self.image, dest=(int(player.cameraPos[0])+self.rect[0], int(player.cameraPos[1])+self.rect[1]))
        if SHOWHITBOXES:
            pygame.draw.rect(player.camera, (200, 200, 255), (int(player.cameraPos[0])+self.rect[0], int(player.cameraPos[1])+self.rect[1], self.rect[2], self.rect[3]))
        
    def update(self):
        if not(self.rect[1] > (len(currentMap.map)+2)*TILESIZE and self.dead):
            match self.type:
                case "evilbrick":
                    enemymove_normal(self)

            self.prevPos = self.rect

#not objects
class Tile:
    def __init__(self, x, y, collide):
        self.rect = pygame.Rect(x*TILESIZE, y*TILESIZE, TILESIZE, TILESIZE)
        self.bg = not collide

class Map:
    def __init__(self):
        self.path = None

    def changeMap(self, folder):
        self.path = folder
        self.grav = 1
        self.maxHP = 3
        self.bg = loadimg(f'{folder}/bg.png')
        mus.map = pygame.mixer.Sound(f'{folder}/mus.mp3')
        self.musPopupTimer = 0
        self.musPopupPos = 0

        self.parseJson(folder)

    def loadObjects(self, objects):
        self.objects, self.doors, self.buttons, self.coins = [], [], [], []
        exit, secretexit, spawn = False, False, False
        tilesetOffset = 55
        for y, column in enumerate(objects):
            for x, row in enumerate(column):
                if row != 0:
                    x *= TILESIZE
                    y *= TILESIZE
                    if type(row) == list:
                        data = row[1]
                        objectType = row[0]-tilesetOffset
                    else:
                        objectType = row-tilesetOffset
                    match objectType:
                        case 1: #normal exit
                            if not exit:
                                self.objects.append(Goal(x, y, 'normal'))
                                exit = True
                        case 2: #secret exit
                            if not secretexit:
                                self.objects.append(Goal(x, y, 'secret'))
                                secretexit = True
                        case 3: #spawn
                            if not spawn:
                                self.spawnPos = pygame.Vector2(x, y-1)
                                spawn = True
                        case 4: #spring
                            self.objects.append(Spring(x, y, int(data["Rotation"])))
                        case 5: #spike
                            self.objects.append(Spike(x, y, int(data["Rotation"])))
                        case 6: #checkpoint
                            self.objects.append(Checkpoint(x, y))
                        case 7 | 10 | 13: #button
                            self.buttons.append(Button(x, y, data["Rotation"], int(data["Color"])))
                        case 8 | 11 | 14: #locked door
                            self.doors.append(Door(x, y, int(data["Color"])))
                        case 9 | 12 | 15: #unlocked door
                            tempDoor = Door(x, y, int(data["Color"]))
                            tempDoor.unlocked = True
                            tempDoor.defaultUnlocked = True
                            self.doors.append(tempDoor)
                        case 16: #collectable
                            self.coins.append(Collectable(x, y))
                        case 17: #bridge
                            self.objects.append(Bridge(x, y))
                        case 18: #ice cream yay
                            self.coins.append(Collectable(x, y, type=coinTypes.SHERBET))
                    x /= TILESIZE
                    y /= TILESIZE
        if not spawn:
            self.spawnPos = pygame.Vector2(0, 0)

    def loadEnemies(self, enemies):
        self.enemies = []
        tilesetOffset = 80
        for y, column in enumerate(enemies):
            for x, row in enumerate(column):
                if row != 0:
                    x *= TILESIZE
                    y *= TILESIZE
                    enemy = row - tilesetOffset
                    match enemy:
                        case 1:
                            self.enemies.append(Enemy(x, y, "evilbrick"))
            
    def parseJson(self, folder):
        self.map, self.bgmap = [], []
        filePath = f'{folder}/level.map'
        with open(filePath, 'r') as file:
            data = json.load(file)
            self.map = data["data"]["tiles"]
            self.bgmap = data["data"]["background"]

            self.map, self.tiles, self.mapsurf = self.draw(self.map)
            self.bgmap, a, self.bgmapsurf = self.draw(self.bgmap, False)
            self.bgmapsurf.fill(BGCOL, special_flags=pygame.BLEND_RGB_MULT)

            self.loadObjects(data["data"]["objects"])
            self.loadEnemies(data["data"]["enemies"])
            
            mus_info = f'{data["info"]["mus_title"]} - {data["info"]["mus_artist"]}'
        mus_info, mus_info_rect = drawText(f'{mus_info}', font=font_s)
        self.musPopup = pygame.Surface((22+mus_info_rect[2]+2,mus_info_rect[3]), pygame.SRCALPHA)
        self.musPopup.fill((0,0,0,50))
        self.musPopup.blit(img_note, dest=(1, 1))
        self.musPopup.blit(mus_info, dest=(22, 1))

    def draw(self, map, collision=True):
        mapsurf = pygame.Surface(( TILESIZE*len(map[0]), TILESIZE*len(map) ), pygame.SRCALPHA)
        mapsurf.convert_alpha()
        tiles = map
        x, y = -1, -1
        for row in map:
            y += 1
            x = -1
            for tile in row:
                tile = int(tile)
                x += 1
                if 1 <= tile <= 25:
                    img = img_rock
                elif 52 <= tile <= 77:
                    img = img_grass 
                    tile -= 51

                if tile == 0:
                    tiles[y][x] = None
                else:
                    mapsurf.blit(img, dest=(x*TILESIZE, y*TILESIZE), area=(((tile-1)%5)*TILESIZE, math.floor((tile-1)/5)*TILESIZE, TILESIZE, TILESIZE))
                    tiles[y][x] = Tile(x, y, collide=collision)

        return map, tiles, mapsurf.convert_alpha()

    def reset(self):
        global playerList
        for coin in self.coins:
            coin.got, coin.gotTimer = False, -1
        playerList[0].coins = 0
        for enemy in self.enemies:
            enemy.reset()
        for door in self.doors:
            door.unlocked = door.defaultUnlocked

    def drawBG(self, player):
        tempBg = pygame.transform.scale(self.bg, (CAM_WIDTH, CAM_HEIGHT))
        player.camera.blit(self.bg, dest=((player.cameraPos[0]/4)%CAM_WIDTH-CAM_WIDTH, 0))
        player.camera.blit(self.bg, dest=((player.cameraPos[0]/4)%CAM_WIDTH, 0))
                    
    def drawObjects(self, player):
        global popupX
        self.drawBG(player)
        player.camera.blit(self.bgmapsurf, dest=player.cameraPos)
        player.camera.blit(self.mapsurf, dest=player.cameraPos)
        for object in getNearbyObjects(player):
            object.draw(player)
        if self.musPopupTimer < 210 and PLAYERS == 1:
            self.musPopupTimer += 1
            if self.musPopupTimer <= 30:
                popupX = (self.musPopupTimer/30-1)*self.musPopup.get_width()
            elif self.musPopupTimer >= 180:
                popupX = ((self.musPopupTimer-150)/30-1)*-self.musPopup.get_width()
            popupX
            player.camera.blit(self.musPopup, (popupX, CAM_HEIGHT-40))

    def update(self):
        for player in playerList:
            for object in getNearbyObjects(player):
                if isinstance(object, Checkpoint) or isinstance(object, Button) or isinstance(object, Spring):
                    object.update(player)
                elif isinstance(object, Collectable):
                    object.collide(player)
                elif isinstance(object, Enemy):
                    object.update()

class Player:
    def __init__(self, controls, char):
        self.lastCheckpoint = (0, 0)
        self.spawnPoint = self.lastCheckpoint
        self.checkpoint = None
        self.fadeLayer = fadelayer()
        self.reset()
        self.camera = pygame.Surface((CAM_WIDTH, CAM_HEIGHT), pygame.SCALED)
        self.controls = []
        self.keysDown = []
        for button in controls:
            self.controls.append(button)
            self.keysDown.append(False)
        self.timer = 0
        self.score = 0
        self.anim = 0
        self.frame = 0
        self.skin = char
        self.spritesheet = loadimg(f'assets/players/{char}.png')
        self.coins = 0
        self.onGround = False
        self.canMove = True

    def reset(self):
        global currentMap, playerList
        self.size = 40
        self.playerSprite = pygame.Surface((int(self.size*3/4), self.size), pygame.SRCALPHA)
        self.jumps = [2, 1]
        self.crouching = False
        self.crouchTimer = 0
        self.currentAbility = [None, None]
        self.deathTimer, self.winTimer = 0, -1
        self.offsetX = 0
        self.offsetY = 0
        self.spawnPoint = self.lastCheckpoint
        self.rect = pygame.Rect(self.lastCheckpoint[0], self.lastCheckpoint[1], int(self.size*0.6), int(self.size*0.75))
        self.prevPos = self.rect
        self.cameraPos = (-self.rect[0]+(CAM_WIDTH/2-20), -self.rect[1]-TILESIZE+(CAM_HEIGHT/2-20))
        self.xVel = 0
        self.yVel = 0
        self.grav = 1
        self.speed = 8
        self.coyoteTime = 0
        self.won = False
        self.facing = 1
        self.dead = False
        self.deathType = ''
        self.scoreBonuses = [0, 0, 0, 0] #time, collectables, secret exit, perfect
        self.canMove = True
        self.health = 3
        self.invuln = 0
        self.fadeLayer.fade(255, 0, 1/FPS, (0,0,0))

    def debug_drawRect(self):
        global playerList
        tempRect = getPlayerRect(self, (self.offsetX, self.offsetY))
        pygame.draw.rect(self.camera, (255, 0, 0), tempRect)

        for player in playerList:
            if player != self:
                tempRect = getPlayerRect(player, (self.offsetX, self.offsetY))
                pygame.draw.rect(self.camera, (255, 0, 0), tempRect)

    def win(self, exitType):
        global playerList, currentMap, menu, GAMESTATE
        if not self.won:
            if self.crouching:
                self.prevPos = pygame.FRect(self.prevPos[0], self.prevPos[1]-self.size/4, self.prevPos[2], self.prevPos[3]+self.size/4)
                self.rect = pygame.FRect(self.rect[0], self.rect[1]-self.size/4, self.rect[2], self.rect[3]+self.size/4)
                self.crouching = False
            self.fadeLayer.fade(100, 100, 0, (0,0,0))
            self.score = int(self.score)
            if self.timer < MINUTE/2:
                self.scoreBonuses[0] = 5000
            elif self.timer < 1*MINUTE:
                self.scoreBonuses[0] = 3000
            elif self.timer < 2*MINUTE:
                self.scoreBonuses[0] = 1000
            elif self.timer < 3*MINUTE:
                self.scoreBonuses[0] = 500
            elif self.timer < 5*MINUTE:
                self.scoreBonuses[0] = 100
            self.scoreBonuses[2] = self.coins*100
            if self.coins == len(currentMap.coins):
                self.scoreBonuses[3] = 5000
            self.won = exitType
            if self.won == 'secret':
                self.scoreBonuses[1] = 1000
            self.canMove = False

        if self.won and menu.type != None and len(playerList) == 1:
            menu.type = None
            
        allWon = True
        for player in playerList:
            if player.won == False:
                allWon = False
        if allWon and self.winTimer == -1:
            self.winTimer = 1
            mus.map.stop()
            if CLEARMUS:
                mus.clear.play()
            else:
                snd.win.play()
                mus.win.play()
        if self.winTimer > 0:
            self.winTimer += 1
        if self.winTimer > 120 and not any(self.scoreBonuses) and self.fadeLayer.timer > 2:
            restart = False

            for player in playerList:
                player.lastCheckpoint = (currentMap.spawnPos[0], currentMap.spawnPos[1]-TILESIZE)
                player.score = 0
                player.timer = 0
                player.checkpoint = None
                player.reset()
                player.coins = 0
                
            if restart:
                mus.map.play()
                currentMap.reset()

            if currentMap.path.split("/")[-1] in nextLevels:
                loadLevel(f'assets/levels/{nextLevels[currentMap.path.split("/")[-1]]}')
            else:
                menu.type = menus.PLAY
                GAMESTATE = states.MENU
                fadeLayer.fade(255, 0, 1/FPS, (0,0,0))

    def die(self, deathType):
        global playerList
        if len(playerList) == 1:
            mus.map.stop()
        if self.deathTimer == 0:
            if deathType == 'normal':
                snd.spike.stop()
                snd.spike.play()
                self.yVel = -10
                self.deathTimer = FPS*2
            elif deathType == 'fell':
                snd.fall.stop()
                snd.fall.play()
                self.deathTimer = FPS
            elif deathType == 'reset':
                self.deathTimer = FPS
            self.deathType = deathType
        if self.deathTimer == FPS:
            self.fadeLayer.fade(0, 255, 1/FPS, (0,0,0))
            if self.deathType == 'reset':
                self.deathTimer = 30
        self.deathTimer -= 1

        if self.deathTimer == 0:
            if len(playerList) == 1:
                mus.map.play()
                currentMap.reset()
            self.reset()

    def hurt(self, object):
        if self.invuln == 0:
            if self.health > 0:
                self.health -= 1

            if isinstance(object, Spike):
                snd.spike.play()

            if self.health != 0:
                self.invuln  = -1
                if sideCollide(object, self.rect, 1):
                    self.xVel = 2
                elif sideCollide(object, self.rect, 3):
                    self.xVel = -2
                else:
                    self.xVel = -self.facing*2
                self.yVel = -8
        if self.health == 0:
            if isinstance(object, Spike) or isinstance(object, Enemy):
                self.die('normal')
            else:
                self.die('normal')

    def jump(self):
        if self.yVel < 0:
            jumpMultiplier = (1+abs(self.yVel)/20)
        else:
            jumpMultiplier = 1
        if self.crouching and self.onGround:
            jumpMultiplier = jumpMultiplier*1.5
        self.yVel = -self.grav*10*jumpMultiplier
        if self.currentAbility == ["gp", 1]:
            self.currentAbility = [None, None]
        if self.currentAbility == ["wj", 0]:
            self.currentAbility = ["wj", 1]
            self.facing *= -1

    def playerCollide(self, player, axis):
        if axis == 'x':
            colliding = pygame.Rect(self.rect).colliderect(player.rect)
            if self.xVel < 0:
                changeX = 0.5
            else:
                changeX = -0.5
            if colliding:
                if self.xVel > 0 and not keyPress(player.controls[3]):
                    player.xVel = 2
                elif self.xVel < 0 and not keyPress(player.controls[1]):
                    player.xVel = -2
            while colliding:
                self.rect = changePos(self.rect, changeX, 0)
                self.xVel = 0
                colliding = pygame.Rect(self.rect).colliderect(player.rect)
        elif axis == 'y':
            colliding = pygame.Rect(self.rect).colliderect(player.rect)
            if self.yVel < 0:
                changeY = 0.5
            else:
                changeY = -0.5

            while colliding:
                self.rect = changePos(self.rect, 0, changeY)
                self.coyoteTime = 5
                if self.yVel < 0:
                    tempyVel = self.yVel
                    self.yVel = player.yVel
                    player.yVel = tempyVel
                if self.yVel > 0:
                    self.jumps[1] = self.jumps[0]
                self.yVel = 0
                if abs(player.xVel) > 0.5 and not keyPress(self.controls[1]) and not keyPress(self.controls[3]):
                    self.xVel = player.xVel*1.1
                colliding = pygame.Rect(self.rect).colliderect(player.rect)

    def move(self):
        global currentMap, playerList
        if self.canMove and self.invuln != -1:

            if keyPress(self.controls[1]):
                if self.coyoteTime > 0 and not self.currentAbility[0] == "wj":
                    self.facing = -1
                move = True
                if self.currentAbility[0] == "wj":
                    if self.currentAbility[1] > 0:
                        move = False
                if move:
                    xVelAdd = -self.speed/(self.speed+1)
                else:
                    xVelAdd = 0
                if self.crouching:
                    xVelAdd = -0.2
            elif keyPress(self.controls[3]):
                if self.coyoteTime > 0 and not self.currentAbility[0] == "wj":
                    self.facing = 1
                move = True
                if self.currentAbility[0] == "wj":
                    if self.currentAbility[1] > 0:
                        move = False
                if move:
                    xVelAdd = self.speed/(self.speed+1)
                else:
                    xVelAdd = 0
                if self.crouching:
                    xVelAdd = 0.2
            else:
                xVelAdd = 0

            if self.currentAbility[0] == "wj":
                tempX = self.rect.x
                if self.currentAbility[1] == 0:
                    if self.yVel >= 3:
                        self.yVel = 3
                    if keyPress_single(self.controls[4]) and self.yVel == 3:
                        self.jumps[1] = 0
                        self.jump()
                    if self.onGround:
                        self.currentAbility = [None, None]
                elif 1 <= self.currentAbility[1] <= 10:
                    self.xVel = self.facing*10

                    self.currentAbility[1] += 1
                else:
                    self.currentAbility = [None, None]

            self.xVel += xVelAdd

        if self.rect[0] < 0:
            self.rect = setPos(self.rect, 0, self.rect[1])
            self.xVel = 0

        if self.rect[0]+self.rect[2] > len(currentMap.map[0])*TILESIZE:
            self.rect = setPos(self.rect, len(currentMap.map[0])*TILESIZE-self.rect[2], self.rect[1])
            self.xVel = 0 

        if self.deathType == '' and self.invuln != -1:

            if abs(self.xVel) < self.speed+2:     
                self.xVel *= 0.9
            else:
                if (self.xVel < 0 and xVelAdd < 0) or (self.xVel > 0 and xVelAdd > 0):
                    self.xVel -= xVelAdd
                else:
                    self.xVel *= 0.95
            
            self.anim += abs(self.xVel*1.5/6)/10
            self.frame = int(self.anim)%4

            self.xVel = round(self.xVel, 2)

        if abs(self.xVel) <= 0.05:
            self.xVel = 0
        self.rect = changePos(self.rect, self.xVel, 0)

        if self.canMove:

            if keyPress_single(self.controls[2]):
                if not self.crouching and not self.onGround and self.currentAbility == [None, None]:
                    self.currentAbility = ["gp", 0] #ground pound
                    self.yVel = 10*self.grav

        continueCrouching = False
        if self.crouching:
            tempRect = pygame.Rect(self.rect.x, self.rect.y, self.rect.width, self.rect.height-self.size/4)
            for tiles in getNearbyTiles(self):
                if continueCrouching:
                    break
                if tempRect.colliderect(tiles.rect):
                    continueCrouching = True

            for doors in currentMap.doors:
                if continueCrouching:
                    break
                if tempRect.colliderect(doors.rect) and not doors.unlocked:
                    continueCrouching = True

            for buttons in currentMap.buttons:
                if continueCrouching:
                    break
                if tempRect.colliderect(buttons.rect) or tempRect.colliderect(buttons.rect_button):
                    continueCrouching = True


        if self.yVel <= 0 and self.currentAbility[0] == "gp":
            
            if GROUNDPOUND_PREVENTCROUCH:
                if self.keysDown[2]:
                    self.currentAbility = ["gp", 1]
                else:
                        self.currentAbility = [None, None]
            else:
                self.currentAbility = [None, None]

        if ((keyPress(self.controls[2]) and self.onGround) or continueCrouching) and not self.currentAbility[0] == "gp":
            self.crouching = True
            self.rect = pygame.FRect(self.rect[0], self.rect[1]+self.size/4, self.rect[2], self.rect[3]-self.size/4)
            self.prevPos = pygame.FRect(self.prevPos[0], self.prevPos[1]+self.size/4, self.prevPos[2], self.prevPos[3]-self.size/4)
        else:
            self.crouching = False
            self.crouchTimer = 0  

            if PLAYERCOLLISION == 1:
                for player in playerList:
                    if player != self and not player.won:
                        self.playerCollide(player, 'x')


        wallCollide = False

        for object in getNearbyObjects(self.rect):

            if isinstance(object, Button):
                if (object.rotation == 1 and self.xVel < 0) or (object.rotation == 3 and self.xVel > 0):
                    collide(self, object.rect_button, 'x')
                    collide(self, object.rect, 'x')
                else:
                    collide(self, object.rect, 'x')
                    collide(self, object.rect_button, 'x')

            if isinstance(object, Door):
                if not object.unlocked:
                    if not wallCollide:
                        wallCollide = collide(self, object.rect, 'x')
                    else:
                        collide(self, object.rect, 'x')

            if isinstance(object, Spike):
                object.collide(self)

            if isinstance(object, Tile):
                collide(self, object.rect, 'x')

        for tile in getNearbyTiles(self):
            if not wallCollide:
                wallCollide = collide(self, tile.rect, 'x')
            else:
                collide(self, tile.rect, 'x')

        if wallCollide and not self.onGround and not keyPress(self.controls[5]):
            if self.currentAbility == [None, None]:
                if keyPress(self.controls[3]):
                    self.facing = 1
                elif keyPress(self.controls[1]):
                    self.facing = -1
            if self.currentAbility == [None, None] and self.yVel >= 3:         
                self.currentAbility = ["wj", 0]
        elif not(self.currentAbility[0] == "wj" and self.currentAbility[1] != 0) and self.currentAbility[0] != "gp":
            self.currentAbility = [None, None]

        self.yVel += self.grav/2

        if self.canMove and keyPress_single(self.controls[4]) and self.invuln != -1:
            if self.jumps[1] > 0:
                if not self.currentAbility[0] == "wj":
                    if self.coyoteTime > 0 or self.jumps[0]-1 == self.jumps[1]:
                        self.jumps[1] -= 1
                        self.jump()
                    else:
                        if (self.jumps[1] == self.jumps[0]) and self.yVel > 0.5:
                            self.jumps[1] = 0
                            self.jump()
        self.rect = changePos(self.rect, 0, self.yVel)

        if PLAYERCOLLISION == 1:
            for player in playerList:
                if player != self and not player.won:
                    self.playerCollide(player, 'y')

        self.onGround = False
        for object in getNearbyObjects(self.rect):

            if isinstance(object, Button):
                if object.rotation != 0:
                    collide(self, object.rect, 'y')
                    collide(self, object.rect_button, 'y')
                else:
                    collide(self, object.rect_button, 'y')
                    collide(self, object.rect, 'y')
            if isinstance(object, Door):
                if not object.unlocked:
                    collide(self, object.rect, 'y')
        
            if isinstance(object, Bridge) or isinstance(object, Spike):
                object.collide(self)

            if isinstance(object, Tile):
                collide(self, object.rect, 'y')
        for tile in getNearbyTiles(self):
            collide(self, tile.rect, 'y')

        if self.invuln > 0:
            self.invuln -= 1
        if self.invuln == -1 and self.onGround:
            self.invuln = 120

        if self.coyoteTime > 0:
            self.coyoteTime -= 1

    def cameraMove(self):
        global currentMap

        cameramove = (self.cameraPos[0]-(-self.rect[0]+(CAM_WIDTH/2-20)), self.cameraPos[1]-(-self.rect[1]-TILESIZE+(CAM_HEIGHT/2-20)))

        self.cameraPos = (self.cameraPos[0]-(cameramove[0]*CAM_SMOOTH), self.cameraPos[1]-(cameramove[1]*CAM_SMOOTH))

        if self.cameraPos[0] > 0:
            self.offsetX += self.cameraPos[0]
            self.cameraPos = (0, self.cameraPos[1])

        if self.cameraPos[0] < -(len(currentMap.map[0]))*TILESIZE+CAM_WIDTH:
            self.offsetX += self.cameraPos[0]-(-(len(currentMap.map[0]))*TILESIZE+CAM_WIDTH)
            self.cameraPos = (-(len(currentMap.map[0]))*TILESIZE+CAM_WIDTH, self.cameraPos[1])

        if self.cameraPos[1] > 0:
            self.offsetY += self.cameraPos[1]
            self.cameraPos = (self.cameraPos[0], 0)

        if self.cameraPos[1] < -(len(currentMap.map))*TILESIZE+CAM_HEIGHT:
            self.offsetY += self.cameraPos[1]-(-(len(currentMap.map))*TILESIZE+CAM_HEIGHT)
            self.cameraPos = (self.cameraPos[0], -(len(currentMap.map))*TILESIZE+CAM_HEIGHT)

    def getTime(self):
        sec = math.floor(self.timer/60)%60
        min = math.floor(math.floor(self.timer/60)/60)
        ms = int(self.timer*1000/60)%1000 #fake ms
        if abs(sec) < 10:
            sec = f'0{sec}'
        if abs(min) < 10:
            min = f'0{min}'
        if abs(int(ms)) < 10:
            ms = f'0{ms}'
        if abs(int(ms)) < 100:
            ms = f'0{ms}'
        timer = f'{min}:{sec}"{ms}'
        return timer

    def drawUI(self):
        global playerList
        if not self.won:
            timer, timer_rect = drawText(f'Time: {self.getTime()}', font=font2, antialias=True)
            score, score_rect = drawText(f'Score: {self.score}', font=font2, antialias=True)
            coins, coins_rect = drawText(f'CDs: {self.coins}', font=font2, antialias=True)
            helth, helth_rect = drawText(f'HP: {self.health}/{currentMap.maxHP}', font=font2, antialias=True)

            timer_rect.topleft = (10, 10)
            score_rect.topright = (CAM_WIDTH-10, 10)
            coins_rect.topleft = (10, 40)
            helth_rect.topleft = (10, 70)

            self.camera.blit(timer, timer_rect)
            self.camera.blit(score, score_rect)
            self.camera.blit(coins, coins_rect)
            self.camera.blit(helth, helth_rect)
        else:
            self.fadeLayer.draw(self.camera)
            allWon = True
            winners = len(playerList)
            for player in playerList:
                if player.won == False:
                    allWon = False
                    winners -= 1
            if not allWon:
                waiting, waiting_rect = drawText(f'Waiting for players...', font=font_l)
                playersWon, playersWon_rect = drawText(f'{winners}/{len(playerList)}')

                waiting_rect.center = (CAM_WIDTH/2, CAM_HEIGHT/3)
                playersWon_rect.center = (CAM_WIDTH/2, CAM_HEIGHT/7*3)

                self.camera.blit(waiting, waiting_rect)
                self.camera.blit(playersWon, playersWon_rect)

            else:
                if CLEARMUS:
                    delay1, delay2, delay3 = 55, 110, 270
                else:
                    delay1, delay2, delay3 = 40, 50, 120
                youwin, youwin_rect = drawText('You Won!', font=font_l)
                youwin_rect.center = (CAM_WIDTH/2, pygame.math.lerp(-200, CAM_HEIGHT/8, ease(self.winTimer/30)))
                self.camera.blit(youwin, youwin_rect)

                finalTime, finalTime_rect = drawText(f'Final Time: {self.getTime()}', font_m)
                finalTime_rect.center = (pygame.math.lerp(-200, CAM_WIDTH/2, (self.winTimer-delay1)/30), CAM_HEIGHT*2/8)
                self.camera.blit(finalTime, finalTime_rect)

                score, score_rect = drawText(f'Score: {self.score}', font_m)
                score_rect.center = (pygame.math.lerp(-200, CAM_WIDTH/2, (self.winTimer-delay2)/30), CAM_HEIGHT*3/8)
                self.camera.blit(score, score_rect)  

                timeBonus, timeBonus_rect = drawText(f'Time Bonus: {self.scoreBonuses[0]}', font_s)
                timeBonus_rect.center = (CAM_WIDTH/2, CAM_HEIGHT/14*9)
                self.camera.blit(timeBonus, timeBonus_rect)

                secretExit, secretExit_rect = drawText(f'Secret Exit Bonus: {self.scoreBonuses[1]}', font_s)
                secretExit_rect.center = (CAM_WIDTH/2, CAM_HEIGHT/14*10-10)
                self.camera.blit(secretExit, secretExit_rect)

                coinBonus, coinBonus_rect = drawText(f'CD Bonus: {self.scoreBonuses[2]}', font_s)   
                coinBonus_rect.center = (CAM_WIDTH/2, CAM_HEIGHT/14*11-20)
                self.camera.blit(coinBonus, coinBonus_rect)

                perfectBonus, perfectBonus_rect = drawText(f'Perfect Bonus: {self.scoreBonuses[3]}', font_s)
                perfectBonus_rect.center = (CAM_WIDTH/2, CAM_HEIGHT/14*12-30)
                self.camera.blit(perfectBonus, perfectBonus_rect)

                if keyPress(pygame.K_RETURN) and any(self.scoreBonuses) and self.winTimer > delay3:
                    for bonuses in range(len(self.scoreBonuses)):
                        self.score += self.scoreBonuses[bonuses]
                        self.scoreBonuses[bonuses] = 0
                    snd.register.play()
                    self.winTimer = delay3
                    self.fadeLayer.fade(100, 255, 1/FPS, (0,0,0))
                    self.fadeLayer.timer = -4

                if self.winTimer > delay3:
                    if any(self.scoreBonuses):
                        for bonus in range(len(self.scoreBonuses)):
                            if self.scoreBonuses[bonus]:
                                self.scoreBonuses[bonus] -= self.scoreBonuses[bonus] - (self.scoreBonuses[bonus]-50)
                                self.score += self.scoreBonuses[bonus] - (self.scoreBonuses[bonus]-50)

                        if not snd.tally.get_num_channels():
                            snd.tally.play()
                        if not any(self.scoreBonuses):
                            snd.register.play()
                            self.fadeLayer.fade(100, 255, 1/FPS, (0,0,0))
                            self.fadeLayer.timer = -4
                if self.winTimer > delay3 and not any(self.scoreBonuses) and self.fadeLayer.timer > 0:
                    pass

    def drawPlayer(self):
        global playerList

        for player in playerList:

            player.playerSprite.fill((0,0,0,0))

            if abs(player.xVel) > 1:
                sprite = (player.frame*30, 0, 30, 40)
            else:
                sprite = (0, 40, 30, 40)
            if player.yVel < 0:
                sprite = (30, 40, 30, 40)
            elif player.yVel > 0:
                sprite = (60, 40, 30, 40)

            if player.crouching:
                sprite = ((player.frame%2)*30, 80, 30, 40)
            elif keyPress(player.controls[0]) and self.onGround and not keyPress(player.controls[1]) and not keyPress(player.controls[3]):
                sprite = ((30,120,30,40))

            if player.currentAbility == ["gp", 0]:
                sprite = (60, 80, 30, 40)

            if player.currentAbility == ["wj", 0]:
                sprite = (90, 120, 30, 40)

            if player.invuln == -1:
                sprite = (0, 120, 30, 40)

            if player.deathType != '' and player.deathType != 'reset':
                sprite = (90, 40, 30, 40)

            if player.won:
                sprite = (90, 80, 30, 40)

            if not(int(player.invuln/10)%2):
                player.playerSprite.blit(player.spritesheet, area=sprite)

            if player.facing == -1:
                player.playerSprite = pygame.transform.flip(player.playerSprite, True, False)

            offset = (self.cameraPos[0]-(-self.rect[0]+(CAM_WIDTH/2-20)), self.cameraPos[1]-(-self.rect[1]-TILESIZE+(CAM_HEIGHT/2-20)))

            if player == self:
                tempRect = (offset[0]+(CAM_WIDTH/2-20), offset[1]-TILESIZE+(CAM_HEIGHT/2-20), 1, 1)
            else:
                tempRect = getPlayerRect(player, (self.rect[0]-offset[0], self.rect[1]-offset[1]+TILESIZE))
            tempRect = (tempRect[0]-2.5, tempRect[1]-10, tempRect[2], tempRect[3])
            self.camera.blit(player.playerSprite, dest=tempRect)

    def update(self):
        global playerList
        if GAMESTATE == states.PLAYING and self.deathType != 'reset':
            self.move()
            if keyPress_single(pygame.K_r):
                self.die('reset')
        if self.deathType == '' and GAMESTATE == states.PLAYING:
            self.cameraMove()
        if self.deathType != '' and not self.won:
            self.die(self.deathType)
        if self.rect[1] > (len(currentMap.map)+2)*TILESIZE and self.deathType == '' and not self.won:
            self.deathType = 'fell'
        if self.deathType != '' or self.won:
            self.canMove = False

        self.camera.fill((9, 9, 9))
        currentMap.drawObjects(self)

        if self.crouching and GAMESTATE == states.PLAYING:
            self.prevPos = pygame.FRect(self.prevPos[0], self.prevPos[1]-self.size/4, self.prevPos[2], self.prevPos[3]+self.size/4)
            self.rect = pygame.FRect(self.rect[0], self.rect[1]-self.size/4, self.rect[2], self.rect[3]+self.size/4)

        if SHOWHITBOXES:
            self.debug_drawRect()
        self.drawPlayer()

        if not self.won and self.deathType == '' and GAMESTATE == states.PLAYING:
            self.timer += 1

        if self.won and not pygame.math.lerp(self.fadeLayer.start, self.fadeLayer.end, ease(self.fadeLayer.timer)) > 100:
            self.fadeLayer.draw(self.camera)
            self.drawUI()
        else:
            self.drawUI()
            self.fadeLayer.draw(self.camera)

with open('assets/title.map', 'r') as f:
    tempData = json.load(f)
    a, a, img_titlemap = Map.draw(Map, tempData["data"]["tiles"])

class Menu:
    def __init__(self):
        self.bg = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        self.bg.fill((0,0,0,100))
        self.prevType = None
        self.prevOption = menus.TITLE
        self.type = menus.TITLE
        self.cursor = 0
        self.menuDelay = 0
        self.nextOption = None

    def changeMenu(self, option, delay=False):
        global menus
        if delay:
            self.menuDelay = SECOND/3
            self.nextOption = option
            self.prevOption = self.type
            if option != None:
                menus.prevMenus[self.nextOption] = self.type
        else:
            if option != None:
                menus.prevMenus[option] = self.type
            self.prevOption = self.type
            self.type = option

    def goBack(self):
        if self.type != None and self.type != menus.PAUSE:
            self.type, self.prevOption = menus.prevMenus[self.type], self.type

    def draw(self):
        global run, GAMESTATE, editorworldoffset
        if self.type != None:
            screen.blit(self.bg)
        textList, options, images = [], [], []

        if transitions.title_timer == 60 and GAMESTATE == states.MENU:
            temp_logo = img_logo_reveal
            screen.blit(pygame.transform.scale(img_titlebg, (WIDTH, HEIGHT)), dest=(-(pygame.time.get_ticks()/6%WIDTH), 0))
            screen.blit(pygame.transform.scale(img_titlebg, (WIDTH, HEIGHT)), dest=(-(pygame.time.get_ticks()/6%WIDTH-WIDTH), 0))
            screen.blit(img_titlemap, dest=(-(pygame.time.get_ticks()/3%img_titlemap.get_width()), HEIGHT-img_titlemap.get_height()))
            screen.blit(img_titlemap, dest=(-(pygame.time.get_ticks()/3%img_titlemap.get_width()-img_titlemap.get_width()), HEIGHT-img_titlemap.get_height()))

        if self.type == menus.PAUSE:

            text, rect = drawText('Paused', font2_xl, italic=True)
            rect.midtop = (WIDTH/2, 20)
            textList.append([text, rect])

            text, rect = drawText('Resume', font2_l)
            rect.midtop = (WIDTH/2, 120)
            options.append([text, rect, optTypes.FUNCTION])

            text, rect = drawText('Retry', font2_l)
            rect.midtop = (WIDTH/2, 190)
            options.append([text, rect, optTypes.ENTER, menus.RETRY, False])

            text, rect = drawText('Options', font2_l)
            rect.midtop = (WIDTH/2, 260)
            options.append([text, rect, optTypes.ENTER, menus.OPTION, False])

            text, rect = drawText('Return to Main Menu', font2_l, color=(255,0,0))
            rect.midtop = (WIDTH/2, 330)
            options.append([text, rect, optTypes.FUNCTION])

            text, rect = drawText('Quit', font2_l, color=(255,0,0))
            rect.midtop = (WIDTH/2, 400)
            options.append([text, rect, optTypes.QUIT])

        elif self.type == menus.OPTION:
            
            text, rect = drawText('Options', font2_xl, italic=True)
            rect.midtop = (WIDTH/2, 20)
            textList.append([text, rect])

            text, rect = drawText(f'Fullscreen - {isOn(settings.fullscreen)}', font2_l)
            rect.midtop = (WIDTH/2, 120)
            options.append([text, rect, optTypes.TOGGLE, 0])

            text, rect = drawText(f'Volume...', font2_l)
            rect.midtop = (WIDTH/2, 190)
            options.append([text, rect, optTypes.ENTER, menus.VOLUME, False])
            
            text, rect = drawText(f'Controls...', font2_l)
            rect.midtop = (WIDTH/2, 260)
            options.append([text, rect, optTypes.ENTER, menus.CONTROL, False])

            text, rect = drawText(f'Brightness - %{int(settings.brightness)}', font2_l)
            rect.midtop = (WIDTH/2, 330)
            options.append([text, rect, optTypes.INCREMENT, 1])

            text, rect = drawText('Back', font2_l, color=(255,0,0))
            rect.midtop = (WIDTH/2, 400)
            options.append([text, rect, optTypes.BACK])

        elif self.type == menus.VOLUME:

            text, rect = drawText('Volume', font2_xl, italic=True)
            rect.midtop = (WIDTH/2, 20)
            textList.append([text, rect])

            text, rect = drawText(f'Master Volume: %{int(settings.volume)}', font2_l)
            rect.midtop = (WIDTH/2, 190)
            options.append([text, rect, optTypes.INCREMENT, 2])

            text, rect = drawText(f'Music Volume: %{int(settings.mus_volume)}', font2_l)
            rect.midtop = (WIDTH/2, 260)
            options.append([text, rect, optTypes.INCREMENT, 3])

            text, rect = drawText(f'SFX Volume: %{int(settings.sfx_volume)}', font2_l)
            rect.midtop = (WIDTH/2, 330)
            options.append([text, rect, optTypes.INCREMENT, 4])

            text, rect = drawText('Back', font2_l, color=(255,0,0))
            rect.midtop = (WIDTH/2, 400)
            options.append([text, rect, optTypes.BACK])

        elif self.type == menus.RETRY:

            text, rect = drawText('Paused', font2_xl, italic=True)
            rect.midtop = (WIDTH/2, 20)
            textList.append([text, rect])

            text, rect = drawText('Retry from', font2_l)
            rect.midtop = (WIDTH/2, 120)
            options.append([text, rect, optTypes.FUNCTION])

            text, rect = drawText('last checkpoint', font2_l)
            rect.midtop = (WIDTH/2, 160)
            textList.append([text, rect])

            text, rect = drawText('Restart whole', font2_l)
            rect.midtop = (WIDTH/2, 240)
            options.append([text, rect, optTypes.FUNCTION])

            text, rect = drawText('level', font2_l)
            rect.midtop = (WIDTH/2, 280)
            textList.append([text, rect])

            text, rect = drawText('Nevermind', font2_l, color=(255,0,0))
            rect.midtop = (WIDTH/2, 400)
            options.append([text, rect, optTypes.BACK])

        elif self.type == menus.TITLE:
            
            if transitions.title_timer < 60:
                transitions.title_timer += 1
                temp_logo = img_logo
            else:
                temp_logo = img_logo_reveal
            if transitions.title_timer == 59:
                snd.release.play()
                fadeLayer.fade(1000, 0, 1/FPS*2, (255,255,255))

            rect = img_logo.get_rect()
            transition = math.sin(transitions.title_timer/20)*300
            rect.midtop = (WIDTH/2, transition)
            screen.blit(temp_logo, rect)

            if transitions.title_timer == 60:

                splashText, rect = drawText(splashtext, font=font2_l, color=(255,255,0))
                splashText = pygame.transform.rotozoom(splashText, 20, 1+math.sin(pygame.time.get_ticks()/200)/8)
                rect = splashText.get_rect()
                rect.center = (WIDTH/2+200, 290)
                screen.blit(splashText, dest=rect)

                text, rect = drawText('Play!', font=font2_l)
                rect.topleft = (100, 400)
                options.append([text, rect, optTypes.ENTER, menus.PLAY, True])

                text, rect = drawText('Level Editor', font=font2_l)
                rect.topleft = (100, 450)
                options.append([text, rect, optTypes.ENTER, menus.EDITOR_WORLD, True])

                text, rect = drawText('Options', font=font2_l)
                rect.topleft = (100, 500)
                options.append([text, rect, optTypes.ENTER, menus.OPTION, True])

                text, rect = drawText('bye', font=font2_l, color=(255,0,0))
                rect.topleft = (100, 600)
                options.append([text, rect, optTypes.QUIT])

        elif self.type == menus.PLAY:

            text, rect = drawText('Play the Game!', font2_xl)
            rect.midtop = (WIDTH/2, 20)
            textList.append([text, rect])

            text, rect = drawText('Tutorial (Unfinished!)', font=font2_l)
            rect.topleft = (100, 400)
            options.append([text, rect, optTypes.FUNCTION])

            text, rect = drawText('Main Game', font=font2_l)
            rect.topleft = (100, 450)
            options.append([text, rect])

            text, rect = drawText('Back', font=font2_l, color=(255,0,0))
            rect.topleft = (100, 500)
            options.append([text, rect, optTypes.BACK])

        elif self.type == menus.EDITOR_WORLD:

            if self.prevType != self.type:
                editorworldoffset = 0
                self.cursor = 1
            worldList = os.listdir('assets/editor')
            
            #editorworldoffset = pygame.math.clamp(editorworldoffset, 0, len(worldList)-1)

            for world in range(editorworldoffset, editorworldoffset+5):
                if world > len(worldList)-1:
                    break
                text, rect = drawText(worldList[world], font=font2_l)
                rect.topleft = (100, WIDTH/7*(world-editorworldoffset+1))
                options.append([text, rect])

            print(self.cursor - editorworldoffset)

        maxOptions = len(options)

        if self.prevType != self.type:
            self.cursor = 0
            self.prevType = self.type

        if maxOptions > 0:
            if self.menuDelay == 0 and self.type != None:
                if keyPress_single(pygame.K_UP):
                    self.cursor -= 1
                    snd.menuSelect.play()
                elif keyPress_single(pygame.K_DOWN):
                    self.cursor += 1
                    snd.menuSelect.play()

            if self.cursor < 0:
                self.cursor = maxOptions-1
            if self.cursor > maxOptions-1:
                self.cursor = 0

        try:
            optionType = options[self.cursor][2]
        except IndexError:
            optionType = None

        selected = False

        if optionType == optTypes.INCREMENT:
            selected = keyPress_single(pygame.K_LEFT) or keyPress_single(pygame.K_RIGHT) or keyPress_single(pygame.K_RETURN) or keyPress_single(pygame.K_z)
            if selected:
                snd.button.play()
        else:
            selected = keyPress_single(pygame.K_RETURN) or keyPress_single(pygame.K_z)
            if selected:
                if optionType != None:
                    snd.menuEnter.play()
                else:
                    selected = False
                    if self.type != None:
                        snd.fail.stop()
                        snd.fail.play()

        if selected and self.menuDelay == 0:
            option = options[self.cursor]
            match optionType:

                case optTypes.ENTER:

                    self.changeMenu(option[3], delay=option[4])

                case optTypes.INCREMENT:

                    if keyPress_single(pygame.K_LEFT):
                        inc = -10
                    elif keyPress_single(pygame.K_RIGHT) or keyPress_single(pygame.K_RETURN) or keyPress_single(pygame.K_z):
                        inc = 10

                    if option[3] == 1:
                        tempVal = settings.brightness
                    elif option[3] == 2:
                        tempVal = settings.volume
                    elif option[3] == 3:
                        tempVal = settings.mus_volume
                    elif option[3] == 4:
                        tempVal = settings.sfx_volume

                    tempVal += inc

                    if tempVal < 0:
                        tempVal = 100
                    elif tempVal > 100:
                        tempVal = 0

                    if option[3] == 1:
                        settings.brightness = tempVal
                        brightness.surf.set_alpha(204-(settings.brightness/100*255*0.8))
                    elif option[3] == 2:
                        settings.volume = tempVal
                    elif option[3] == 3:
                        settings.mus_volume = tempVal
                    elif option[3] == 4:
                        settings.sfx_volume = tempVal

                    setVolume()

                case optTypes.BACK:

                    self.goBack()

                case optTypes.QUIT:

                    run = False

                case optTypes.TOGGLE:

                    if option[3] == 0:
                        if settings.fullscreen:
                            settings.fullscreen = False
                        else:
                            settings.fullscreen = True
                        pygame.display.toggle_fullscreen()

                case optTypes.FUNCTION:

                    c, m = self.cursor, self.type

                    match c, m:
                        case 0, menus.RETRY:

                            for player in playerList:
                                player.die('reset')
                                player.won = False
                            self.changeMenu(None)
                            GAMESTATE = states.PLAYING

                        case 1, menus.RETRY:

                            for player in playerList:
                                player.lastCheckpoint = currentMap.spawnPos
                                player.timer = 0
                                player.coins = 0
                                player.die('reset')
                                player.won = False
                            self.changeMenu(None)
                            GAMESTATE = states.PLAYING

                        case 0, menus.PAUSE:

                            GAMESTATE = states.PLAYING
                            self.changeMenu(None)

                        case 3, menus.PAUSE:
                            GAMESTATE = states.MENU
                            mus.map.stop()
                            transitions.title_done = False
                            transitions.title_timer = -30
                            self.changeMenu(menus.TITLE)

                        case 0, menus.PLAY:
                            GAMESTATE = states.PLAYING
                            loadLevel('assets/levels/tutorial')
                            self.type = None
                            

        if keyPress_single(pygame.K_ESCAPE) or keyPress_single(pygame.K_x):
            self.goBack()
            if not(self.type == None or self.type == menus.PAUSE) and menus.prevMenus[self.type] != self.type:
                snd.menuBack.play()

        if self.type != None and len(options) > 0 and not(int(self.menuDelay/6)%2):
            cursor_rect = pygame.Rect(0,0,50,40)
            cursor_rect.centery = options[self.cursor][1].centery
            cursor_rect.right = options[self.cursor][1].left - 10 - math.sin(pygame.time.get_ticks()/200)*4
            if optionType == optTypes.INCREMENT:
                pinsor_rect = pygame.Rect(0,0,50,40)
                pinsor_rect.centery = options[self.cursor][1].centery
                pinsor_rect.left = options[self.cursor][1].right + 10 + math.sin(pygame.time.get_ticks()/200)*4
                screen.blit(img_pinsor, cursor_rect)
                screen.blit(pygame.transform.flip(img_pinsor, True, False), pinsor_rect)
            else:
                screen.blit(img_cursor, cursor_rect)

        for text in textList + options:
            screen.blit(text[0], text[1])

        if self.menuDelay > 0:
            self.menuDelay -= 1
        if self.menuDelay == 0 and self.nextOption != None:
            self.type = self.nextOption
            self.nextOption = None

menu = Menu()

def setPos(rect, x, y):
    return pygame.FRect(x, y, rect[2], rect[3])

def changePos(rect, x, y):
    return pygame.FRect(round(rect[0] + x, 2), round(rect[1] + y, 2), rect[2], rect[3])

def getNearbyTiles(object):
    global currentMap
    nearbyTiles = []
    xMin, xMax, yMin, yMax =  math.floor(object.rect[0]/TILESIZE-1), math.ceil((object.rect[0]+object.rect[2])/TILESIZE+1), math.floor(object.rect[1]/TILESIZE-1), math.ceil((object.rect[1]+object.rect[3])/TILESIZE+1)

    for row in range(yMin, yMax):
        for tile in range(xMin, xMax):
            try:
                if currentMap.tiles[row][tile] != None and not currentMap.tiles[row][tile].bg:
                    nearbyTiles.append(currentMap.tiles[row][tile])
            except IndexError:
                pass

    return nearbyTiles

def getNearbyObjects(object):
    global currentMap
    nearbyObjects = []
    objects = currentMap.objects + currentMap.doors + currentMap.buttons + currentMap.coins + currentMap.enemies
    if isinstance(object, Player):
        xMin, xMax, yMin, yMax = -object.cameraPos[0], CAM_WIDTH-object.cameraPos[0], -object.cameraPos[1], CAM_HEIGHT-object.cameraPos[1]
    elif isinstance(object, pygame.Rect) or isinstance(object, pygame.FRect):
        xMin, xMax, yMin, yMax =  math.floor(object.left-TILESIZE), math.ceil(object.right+TILESIZE), math.floor(object.top-TILESIZE), math.ceil(object.bottom+TILESIZE)
    else:
        xMin, xMax, yMin, yMax =  math.floor(object.rect.left-TILESIZE), math.ceil(object.rect.right+TILESIZE), math.floor(object.rect.top-TILESIZE), math.ceil(object.rect.bottom+TILESIZE)

    for obj in objects:
        if xMin <= obj.rect.right and xMax >= obj.rect.left and yMin <= obj.rect.bottom and yMax >= obj.rect.top:
            nearbyObjects.append(obj)

    return nearbyObjects

def getPlayerRect(player, offsets=(0,0)):
    global currentMap
    return (round(player.rect[0]-offsets[0]+(CAM_WIDTH/2-20), 2), round(player.rect[1]-offsets[1]+(CAM_HEIGHT/2-20), 2), player.rect[2], player.rect[3])

def drawCamera():
    global playerList
    players = len(playerList)
    if players == 1:
        screen.blit(pygame.transform.scale(playerList[0].camera, (WIDTH, HEIGHT)))
    elif players == 2:
        for player in range(len(playerList)):
            screen.blit(pygame.transform.scale(playerList[player].camera, (WIDTH, HEIGHT*0.5)), dest=(0, HEIGHT/2*player))
    elif players == 3:
        for player in range(len(playerList)):
            screen.blit(pygame.transform.scale(playerList[player].camera, (WIDTH*0.5, HEIGHT*0.5)), dest=(WIDTH/4*player, HEIGHT/2*(player%2)))
    elif players == 4:
        for player in range(len(playerList)):
            screen.blit(pygame.transform.scale(playerList[player].camera, (WIDTH*0.5, HEIGHT*0.5)), dest=(WIDTH/2*(player%2), HEIGHT/2*math.floor(player/2)))

def keyPress(key):
    keys = pygame.key.get_pressed()
    return keys[key]

def keyPress_single(key):
    global prevKeys
    keys = pygame.key.get_pressed()
    press = keys[key] and not prevKeys[key]
    return press

def update():
    global playerList, currentMap, prevKeys, GAMESTATE, screen, fadeLayer, run, scroll, mouseLift, textbox_recentkey, textbox_recentletter
    
    clock.tick(FPS)

    screen.fill((0, 0, 0))

    if (GAMESTATE == states.PLAYING or GAMESTATE == states.PAUSED) and currentMap.path != None:

        for player in playerList:
            player.update()

        if GAMESTATE == states.PLAYING:
            currentMap.update()

        canPause = True

        for player in playerList:
            player.prevPos = player.rect
            if (player.won or player.deathType):
                canPause = False

        if len(playerList) > 1:
            canPause = True

        if keyPress_single(pygame.K_ESCAPE) and canPause and (menu.type == None or menu.type == menus.PAUSE):
            if GAMESTATE == states.PLAYING:
                GAMESTATE = states.PAUSED
                menu.changeMenu(menus.PAUSE)
            elif GAMESTATE == states.PAUSED:
                GAMESTATE = states.PLAYING
                menu.changeMenu(None)

        if not canPause and menu.type != None:
            menu.changeMenu(None)

        drawCamera()

    elif GAMESTATE == states.EDITOR:
        editing = editor.update(screen, scroll, mouseLift, textbox_recentkey, textbox_recentletter)
        if not editing:
            GAMESTATE = states.MENU
            menu.type = menus.TITLE

    menu.draw()

    fadeLayer.draw(screen)

    prevKeys = pygame.key.get_pressed()

    brightness.draw(screen)

    screen2 = pygame.transform.scale(screen, display.get_size())

    display.blit(screen2)

    pygame.display.flip()

playerList = []
#controls: up, left, down, right, select, cancel, ability
P1 = Player([pygame.K_UP, pygame.K_LEFT, pygame.K_DOWN, pygame.K_RIGHT, pygame.K_z, pygame.K_x, pygame.K_c], skins.SODA)
P2 = Player([pygame.K_t, pygame.K_f, pygame.K_g, pygame.K_h, pygame.K_a, pygame.K_s, pygame.K_d], skins.DONNIE)
P3 = Player([pygame.K_p, pygame.K_l, pygame.K_SEMICOLON, pygame.K_QUOTEDBL, pygame.K_y, pygame.K_u, pygame.K_i], skins.SODA)
P4 = Player([pygame.K_i, pygame.K_j, pygame.K_k, pygame.K_l], skins.SODA)

def setPlayerList(players):
    global playerList
    if 1 <= players <= 4:
        PLAYERS = players
    else:
        print(f'invalid player amount: {players}')
        return
    playerList = []
    if PLAYERS >= 1 and MAXPLAYERS >= 1:
        playerList.append(P1)
    if PLAYERS >= 2 and MAXPLAYERS >= 2:
        playerList.append(P2)
    if PLAYERS >= 3 and MAXPLAYERS >= 3:
        playerList.append(P3)
    if PLAYERS >= 4 and MAXPLAYERS >= 4:
        playerList.append(P4)

setPlayerList(PLAYERS)

def loadLevel(path):
    global playerList, currentMap
    currentMap.changeMap(path)
    for player in playerList:
        player.lastCheckpoint = (currentMap.spawnPos[0], currentMap.spawnPos[1]-TILESIZE)
        player.health = currentMap.maxHP
        player.spawnPoint = player.lastCheckpoint
        player.reset()
        mus.map.stop()
        mus.map.play()

currentMap = Map()

setVolume()
run = True

scroll = -1
mouseLift = 0
textbox_recentkey = False
textbox_recentletter = ""

while run:
    mouseLift = -1
    scroll = 0
    textbox_recentkey = False
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            run = False
        if event.type == pygame.MOUSEWHEEL:
            scroll = event.y
        if event.type == pygame.MOUSEBUTTONUP:
            mouseLift = event.button
        if event.type == pygame.KEYDOWN:
            textbox_recentkey = event.key
            textbox_recentletter = event.unicode
    update()