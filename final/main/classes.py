#import libraries
import pygame
import pygame.freetype
from pygame.sprite import Sprite
import random as r
from pathlib import Path

#define constants
BLACK=(0,0,0)
WHITE=(255,255,255)
SCREEN_HEIGHT=600

#sorting algorithm (insertion sort), highest first
#only shifts strictly smaller items so equal items keep their order (stable)
def insertion_sort(records,key_index=0):
    #copy so the original list isnt changed
    arr=records[:]
    for i in range(1,len(arr)):
        current=arr[i]
        j=i-1
        #shift smaller items right until current fits
        while j>=0 and arr[j][key_index]<current[key_index]:
            arr[j+1]=arr[j]
            j-=1
        arr[j+1]=current
    return arr

#get text style for hover buttons
def txt(text,size,text_colour,bg_colour):
    font=pygame.freetype.SysFont("Courier",size,bold=True)
    surface,_=font.render(text=text,fgcolor=text_colour,bgcolor=bg_colour)
    return surface.convert_alpha()

#hover buttons
class UI(Sprite):
    #initalize
    def __init__(self,center_position,text,size,bg_colour,text_colour):
        #mouse isnt over the text by default
        self.mouse_over=False
        #default size vs hover size
        default=txt(text=text,size=size,text_colour=text_colour,bg_colour=bg_colour)
        hover=txt(text=text,size=size*1.3,text_colour=text_colour,bg_colour=bg_colour)

        #keep img + collision in a list for ez switch
        self.images=[default,hover]
        self.rects=[default.get_rect(center=center_position),hover.get_rect(center=center_position)]
    
    #get img
    @property
    def image(self):
        return self.images[1] if self.mouse_over else self.images[0]
    
    #get collision
    @property
    def rect(self):
        return self.rects[1] if self.mouse_over else self.rects[0]
    
    #update if default vs hover version
    def update(self,mouse_pos):
        if self.rect.collidepoint(mouse_pos):
            self.mouse_over=True
        else:
            self.mouse_over=False
    
    #display
    def draw(self, surface):
        surface.blit(self.image, self.rect)

#base class
class Object:
    #initalize
    def __init__(self, rect, color):
        self.rect=rect
        self.color=color

    #display
    def draw(self, screen):
        pygame.draw.rect(screen,self.color,self.rect)

#paddle inherits base
class Paddle(Object):
    #initalize
    #error = how far off (pixels) the ai aims at each incoming ball
    #reaction = frames between ai re-aiming (bigger = laggier)
    def __init__(self,posx,posy,spd,error=0,reaction=1):
        super().__init__(pygame.Rect(posx,posy,15,100),WHITE)
        self.__speed=spd
        self.__error=error
        self.__reaction=max(1,reaction)
        self.__timer=0
        self.__home=posy+50
        self.__target=self.__home
        self.__offset=0
        self.__coming=False
    
    #ai move
    def left_move(self,ball):
        #only chase the ball when its coming towards the ai
        if ball.xspd<0:
            #new incoming ball: pick ONE aim offset for it (ai aims a bit off-center,
            #like a human) instead of a new random one every frame
            if not self.__coming:
                self.__coming=True
                self.__offset=r.randint(-self.__error,self.__error)
                self.__timer=0
            #re-aim every few frames
            self.__timer-=1
            if self.__timer<=0:
                self.__target=ball.rect.centery+self.__offset
                self.__timer=self.__reaction
            speed=self.__speed
        else:
            #ball going away, drift back to the middle slowly
            self.__coming=False
            self.__target=self.__home
            speed=self.__speed/2

        #move towards target (10px dead zone so it doesnt jitter)
        if self.rect.centery<self.__target-10:
            self.rect.y+=speed
        elif self.rect.centery>self.__target+10:
            self.rect.y-=speed

        #keep paddle on screen
        if self.rect.top<0:
            self.rect.top=0
        if self.rect.bottom>SCREEN_HEIGHT:
            self.rect.bottom=SCREEN_HEIGHT

#ball inherits base
class Ball(Object):
    #initalize
    def __init__(self,width,WIDTH,height,HEIGHT,spd):
        super().__init__(pygame.Rect(width//2,height//2,20,20),WHITE)
        self.xspd=spd
        self.yspd=spd
        self.__WIDTH=WIDTH
        self.__HEIGHT=HEIGHT
    
    #ball moving
    def move(self):
        self.rect.x+=self.xspd
        self.rect.y+=self.yspd
    
    #reset ball position
    def reset(self):
        self.rect.center=(self.__WIDTH//2,self.__HEIGHT//2)
        self.xspd = r.choice([-5,5])
        self.yspd = r.choice([-5,5])

sound_path=Path(__file__).resolve().parent.parent / "files"

def load_sound(filename):
    return pygame.mixer.Sound(sound_path / filename)