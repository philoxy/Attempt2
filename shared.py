import pygame

WIDTH = 1024
HEIGHT = 768
CAM_WIDTH = 640
CAM_HEIGHT = 480

#debug/unused settings
SHOWHITBOXES = 0
PLAYERCOLLISION = 0 #broken
CLEARMUS = 0
GROUNDPOUND_BOUNCE = 0 #does not work
GROUNDPOUND_PREVENTCROUCH = 0 #does not work

TILESIZE = 40 #do NOT change
OPAQUE = 255 #opaque
TRANSPARENT = 0 #transparent
PLAYERS = 2
MAXPLAYERS = 2
CAM_SMOOTH = 0.2
BGCOL = (160, 160, 160)

FPS = 60
SECOND = 60
MINUTE = 3600

class states:
    PLAYING = 0
    PAUSED = 1
    MENU = 2
    EDITOR = 3

class align:
    TOPLEFT = 1
    BOTTOMLEFT = 2
    TOPRIGHT = 3
    BOTTOMRIGHT = 4
    MIDTOP = 5
    MIDLEFT = 6
    MIDBOTTOM = 7
    MIDRIGHT = 8
    CENTER = 9


GAMESTATE = states.EDITOR

pygame.mixer.init()
pygame.font.init()
screen = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
display = pygame.display.set_mode((WIDTH, HEIGHT), vsync=1)
icon = pygame.image.load("assets/icon.png").convert_alpha()
pygame.display.set_caption("Attempt 2")
pygame.display.set_icon(icon)
clock = pygame.time.Clock()

with open('settings.txt', 'r') as settingsFile:
    settingsLines = settingsFile.read().split('\n')
class settings:
    fullscreen = bool(int(settingsLines[0]))
    brightness = int(settingsLines[1])
    volume = int(settingsLines[2])
    mus_volume = int(settingsLines[3])
    sfx_volume = int(settingsLines[4])

def loadimg(img):
    return pygame.image.load(img).convert_alpha()

class snd:
    spring = pygame.mixer.Sound('assets/sfx/spring.mp3')
    spike = pygame.mixer.Sound('assets/sfx/death.mp3')
    fall = pygame.mixer.Sound('assets/sfx/fall.mp3')
    win = pygame.mixer.Sound('assets/sfx/tada.mp3')
    tally = pygame.mixer.Sound('assets/sfx/scoreadd.mp3')
    register = pygame.mixer.Sound('assets/sfx/scoretotal.mp3')
    button = pygame.mixer.Sound('assets/sfx/button.mp3')
    twinkle = pygame.mixer.Sound('assets/sfx/twinkle.mp3')
    fail = pygame.mixer.Sound('assets/sfx/fail.mp3')
    respawn = pygame.mixer.Sound('assets/sfx/respawn.mp3')
    menuSelect = pygame.mixer.Sound('assets/sfx/select2.mp3')
    menuEnter = pygame.mixer.Sound('assets/sfx/select.mp3')
    menuBack = pygame.mixer.Sound('assets/sfx/back.mp3')
    tabSelect = pygame.mixer.Sound('assets/sfx/selecttab.mp3')

    twinkle.set_volume(0.8)
    spike.set_volume(0.8)
    register.set_volume(0.8)

class mus:
    editor = pygame.mixer.Sound('assets/mus/villa.mp3')

if CLEARMUS:
    mus.clear = pygame.mixer.Sound('assets/mus/clear.mp3')

font_s = pygame.font.Font('assets/font/95.otf')
font = pygame.font.Font('assets/font/95.otf', size=24)
font_m = pygame.font.Font('assets/font/95.otf', size=32)
font_l = pygame.font.Font('assets/font/95.otf', size=36)

font2_s = pygame.font.Font('assets/font/s1.otf')
font2 = pygame.font.Font('assets/font/s1.otf', size=26)
font2_l = pygame.font.Font('assets/font/s1.otf', size=40)
font2_xl = pygame.font.Font('assets/font/s1.otf', size=70)

def setVolume():
    for sound in vars(snd).values():
        if isinstance(sound, pygame.mixer.Sound):
            sound.set_volume(settings.sfx_volume/100*settings.volume/100)

    snd.twinkle.set_volume(0.8*settings.sfx_volume/100*settings.volume/100)
    snd.spike.set_volume(0.8*settings.sfx_volume/100*settings.volume/100)
    snd.register.set_volume(0.8*settings.sfx_volume/100*settings.volume/100)

    for music in vars(mus).values():
        if isinstance(music, pygame.mixer.Sound):
            music.set_volume(settings.mus_volume/100*settings.volume/100)

def drawText(textStr, font=font, color=(255,255,255), bold=False, italic=False, antialias=False, rectAlign=False, rectPos=(0, 0), surf=None):
    tempFont = font
    tempFont.bold = bold
    tempFont.italic = italic
    text = tempFont.render(textStr, antialias, color)
    text_rect = text.get_rect()
    if not rectAlign:
        return text, text_rect
    else:
        if rectAlign == align.CENTER:
            text_rect.center = rectPos
        elif rectAlign == align.TOPLEFT:
            text_rect.topleft = rectPos
        elif rectAlign == align.BOTTOMLEFT:
            text_rect.bottomleft = rectPos
        elif rectAlign == align.TOPRIGHT:
            text_rect.topright = rectPos
        elif rectAlign == align.BOTTOMRIGHT:
            text_rect.bottomright = rectPos
        elif rectAlign == align.MIDTOP:
            text_rect.midtop = rectPos
        elif rectAlign == align.MIDLEFT:
            text_rect.midleft = rectPos
        elif rectAlign == align.MIDBOTTOM:
            text_rect.midbottom = rectPos
        elif rectAlign == align.MIDRIGHT:
            text_rect.midright = rectPos
        surf.blit(text, text_rect)

prevKeys = pygame.key.get_pressed()