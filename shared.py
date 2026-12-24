import pygame, random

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
PLAYERS = 1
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

class menus:
    PAUSE = 0
    OPTION = 1
    RETRY = 2
    VOLUME = 3
    CONTROL = 4
    TITLE = 5
    PLAY = 6
    EDITOR_WORLD = 7
    EDITOR_LEVEL = 8
    prevMenus = [None, PAUSE, PAUSE, OPTION, OPTION, TITLE, TITLE, EDITOR_WORLD]

class transitions:
    title_done, title_timer = False, -30

GAMESTATE = states.MENU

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
    release = pygame.mixer.Sound('assets/sfx/release.mp3')

    twinkle.set_volume(0.8)
    spike.set_volume(0.8)
    register.set_volume(0.8)

class mus:
    editor = pygame.mixer.Sound('assets/mus/villa.mp3')
    map = pygame.mixer.Sound('assets/mus/villa.mp3')
    
    win = pygame.mixer.Sound('assets/mus/victory.wav')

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

img_logo = loadimg('assets/logo.png')
img_logo_reveal = loadimg('assets/logo_reveal.png')
img_titlebg = loadimg('assets/levels/tutorial/bg.png')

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

rotatableTiles = [59, 60, 62, 66]

splashTexts = [
    "0% AI, 100% Slop",
    "Based off the original idea of a\nsequel to a sequel!",
    "Also play Philooxy's Phishing!",
    "sog...",
    "Philooxy.Net NOW!",
    "...is also cancelled. Goodbye",
    "Maybe don't play THVI",
    "dude i love these splashtexts",
    "Merry Krismas!",
    "Also play Paper Fishing!",
    "Building Bricks in Mine Crap",
    "So Day",
    ":catstaring:",
    "Try the new 3D mode!",
    "It's time for the hour of boredom!!",
    "how 2 draw amongus tutorial",
    "stev goes to nofrils",
    "Also play Uncanny Cat Golf!",
    "Philooxy Chess coming never!",
    "ZOMBOE VILAFEE",
    "also check out tulip.philooxy.net!",
    "Attempt 2 movie in 2042!",
    "Collector's Edition!",
    "Digging a full double chest\nof dirt",
    "E-Girl Cat has spawned!\nType 'cat' to catch it!",
    "0% Optimization!",
    "i wrote this at 1 am",
    "ts pmo lk wtf r u n abt vro",
    "Goodbye Tiled!",
    "Sudo make me a sandwich",
    "import antigravity",
    "Hi donnie",
    "Go for a perfect!",
    "sfhsjdfsasgshfdjfkhdf",
    "boo",
    "GOTY 2027!",
    "i heart dof",
    "Go do your homework!",
    "You should sleep...",
    "gggggggggg",
    "beefy die",
    "Here comes the sun!\n...Hey, where'd it go?",
    "Pinnacle of humor amirite?",
    "No original music!",
    "Hey guys welcome to my\nminecraft lets play",
    "Electric Boogaloo",
    "What time is it?",
    "Who parked their car...\n...on my SANDWICH??",
    "This splashtext appears twice!",
    "Look under there!",
    "Pneumonoultramicroscopicsilicovolcanoconiosis",
    "Antidisestablishmentarianism",
    "That's all there is.\nYou can close the game now.",
    "Have you tried turning\nit off and back on again?",
    "Soday Joins the Battle!",
    "I Feel So Sigma",
    '"]  splashtext = splashTexts[random.randint(0, len(splashTexts)-1)]',
    "MazeTest3 When",
    "Garnular!",
    "No, Battery isn't in this game",
    "Bugs? What bugs?",
    "Attempt 3 coming when I give up",
    "IDFB 2 Tomorrow!",
    "Also play SRB2!",
    "Made in Python!",
    "pygame-ce ONLY!!!",
    "No more purple buttons!",
    "meow",
    "Origins",
    "Hard Mode Enabled!",
    "Technically made in C!",
    "embed fail, laugh at\nthis user",
    "No splashtext for you!",
    "I forgor",
    "Batteries not included!",
    "Also play GTTTATINT!",
    "roblox is too harddd",
    "Now with microtransactions!\nNow pay up.",
    "What if i told you...\nHour of Boredom TWO",
    "Listen to FearofDark!",
    "gyuuu",
    "Now on mobile!",
    "Runs on macOS X!",
    "Leave first, so it saves",
    "Press F1 for help!",
    "Gonna go press F25",
    "is now corporate slop!\nAlso check out our AI features!",
    "waow",
    "sudo apt update attempt2",
    "Hey Claude, make a platformer for me",
    "I bet none of you\nget these references",
    "Can it run Attempt 2?",
    "Free Download No Virus",
    "my name is mercedes benz",
    "こんにちは！\nBet you can't read that!",
    "\n\n\n\n\n\n\n\n\n\n\n\n\nOver here!",
    "shut up windows",
    "Go play Among Us!\n...What?",
    "Why are splashtexts always yellow?",
    "Go star it on GitHub!",
    "Why are they even called\nsplashtexts?",
    "Now with vectors!",
    "Super rare splashtext!\nGo buy a lottery ticket!",
    "Super rare splashtext!\nGo buy a lottery ticket!",
    "It's over 9000!\n(divided by 900)",
    "Hoping I don't give up again!!",
    "Just failed history!",
    "You can ignore that\ngame breaking bug",
    "hey its me its soday",
    "its pronounced 'so duh ii'"
]

nextLevels = {}

splashtext = splashTexts[random.randint(0, len(splashTexts)-1)]

#splashtext = splashTexts[-1]