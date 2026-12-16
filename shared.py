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

FPS = 60

pygame.mixer.init()
pygame.font.init()
screen = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
display = pygame.display.set_mode((WIDTH, HEIGHT), vsync=1)
icon = pygame.image.load("assets/icon.png").convert_alpha()
pygame.display.set_caption("Attempt 2")
pygame.display.set_icon(icon)
clock = pygame.time.Clock()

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

if CLEARMUS:
    class mus:
        mus_clear = pygame.mixer.Sound('assets/mus/clear.mp3')

mus_editor = pygame.mixer.Sound('assets/mus/villa.mp3')

font_s = pygame.font.Font('assets/font/95.otf')
font = pygame.font.Font('assets/font/95.otf', size=24)
font_m = pygame.font.Font('assets/font/95.otf', size=32)
font_l = pygame.font.Font('assets/font/95.otf', size=36)

font2_s = pygame.font.Font('assets/font/s1.otf')
font2 = pygame.font.Font('assets/font/s1.otf', size=26)
font2_l = pygame.font.Font('assets/font/s1.otf', size=40)
font2_xl = pygame.font.Font('assets/font/s1.otf', size=70)

def drawText(textStr, font=font, color=(255,255,255), bold=False, italic=False, antialias=False):
    tempFont = font
    tempFont.bold = bold
    tempFont.italic = italic
    text = tempFont.render(textStr, antialias, color)
    text_rect = text.get_rect()
    return text, text_rect

prevKeys = pygame.key.get_pressed()