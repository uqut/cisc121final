#import and initalize stuff
import classes as classes
from classes import UI, Paddle, Ball, insertion_sort, load_sound
import pygame
from pygame import mixer
import sys
import random as r
from pathlib import Path

FILES = Path(__file__).resolve().parent.parent / "files"
pygame.init()
mixer.init()

#sounds
wall_hit=load_sound("pongwallhit.wav")
paddle_hit=load_sound("pongpaddle.wav")
ai_score=load_sound("pongscoreCOMPUTER.wav")
player_score=load_sound("pongscore.wav")
player_win=load_sound("pongscoreExtra.wav")
ai_win=load_sound("pongLOSER.wav")

#fonts
global font
font=pygame.font.SysFont("Courier",70,bold=True)
font2=pygame.font.SysFont("Courier",30,bold=True)
#initalize constants & gui
WIDTH=800
HEIGHT=600
BLACK=(0,0,0)
WHITE=(255,255,255)
screen=pygame.display.set_mode((WIDTH, HEIGHT))

#open files to clear streak and get current highscore
streak_file=open(FILES / "streak.txt","w")
#make both variables global 4 other functions
global streak
streak=0
global highscore
highscore=int(open(FILES / "highscore.txt","r").readline().strip())
#write new streak (0) to file & close
streak_file.write(str(streak))
streak_file.close()

#get settings from file
def load_settings():
    #make settings a dictionary to store all settings in
    settings={}

    #open settings
    file=open(FILES / "settings.txt","r")

    #split lines & add to dictionary
    for line in file:
        key,value=line.strip().split("=")
        settings[key]=float(value)

    #return settings dictionary
    return settings

#save one finished game to the leaderboard file
def save_score(streak,player,ai):
    file=open(FILES / "scores.txt","a")
    file.write(f"{streak},{player},{ai}\n")
    file.close()

#read every saved game, returns list of (streak, margin, player, ai, game number)
def load_scores():
    records=[]
    #no file = no games played yet
    try:
        file=open(FILES / "scores.txt","r")
    except FileNotFoundError:
        return records

    #game number = order it was played in (1 = oldest)
    game=0
    for line in file:
        parts=line.strip().split(",")
        #skip any broken lines
        if len(parts)==3:
            game+=1
            streak=int(parts[0])
            player=int(parts[1])
            ai=int(parts[2])
            records.append((streak,player-ai,player,ai,game))
    file.close()
    return records

#sort the games, sort_by 0 = best streak, 1 = most recent
def sort_scores(records,sort_by):
    if sort_by==0:
        #sort by margin first so streak ties keep margin order (insertion sort is stable)
        records=insertion_sort(records,key_index=1)
        return insertion_sort(records,key_index=0)
    else:
        #game number is highest for the newest game
        return insertion_sort(records,key_index=4)

#leaderboard screen
def leaderboard():
    #0 = best streak, 1 = most recent
    sort_by=0

    #titles for each sort & location
    title_streak=font.render("Top 5",True,WHITE)
    title_recent=font.render("Latest 5",True,WHITE)
    title_rect=title_streak.get_rect(center=(WIDTH//2,70))
    title_rect2=title_recent.get_rect(center=(WIDTH//2,70))

    #buttons
    back=UI(center_position=(WIDTH//2,540),size=30,bg_colour=BLACK,text_colour=WHITE,text="Back")
    sort_streak=UI(center_position=(WIDTH//2,480),size=24,bg_colour=BLACK,text_colour=WHITE,text="Sort: Streak")
    sort_recent=UI(center_position=(WIDTH//2,480),size=24,bg_colour=BLACK,text_colour=WHITE,text="Sort: Recent")

    #load games & sort them (only top 5 get shown)
    records=load_scores()
    rows=sort_scores(records,sort_by)[:5]

    while True:
        mouse_pos=pygame.mouse.get_pos()

        for event in pygame.event.get():
            #make sure x = quit
            if event.type==pygame.QUIT:
                pygame.quit()
                sys.exit()
            if event.type==pygame.MOUSEBUTTONDOWN:
                #back to menu
                if back.rect.collidepoint(mouse_pos):
                    return
                #switch the sort & re sort
                if sort_by==0 and sort_streak.rect.collidepoint(mouse_pos):
                    sort_by=1
                    rows=sort_scores(records,sort_by)[:5]
                elif sort_by==1 and sort_recent.rect.collidepoint(mouse_pos):
                    sort_by=0
                    rows=sort_scores(records,sort_by)[:5]

        #keep bg black
        screen.fill(BLACK)

        #keep buttons updated for hover enlargement
        back.update(mouse_pos)
        sort_streak.update(mouse_pos)
        sort_recent.update(mouse_pos)

        #title depends on sort
        if sort_by==0:
            screen.blit(title_streak,title_rect)
        else:
            screen.blit(title_recent,title_rect2)

        #show message if nothing saved yet
        if len(rows)==0:
            empty_surface=font2.render("No games yet!",True,WHITE)
            empty_rect=empty_surface.get_rect(center=(WIDTH//2,250))
            screen.blit(empty_surface,empty_rect)

        #show each row
        for i in range(len(rows)):
            streak=rows[i][0]
            margin=rows[i][1]
            player=rows[i][2]
            ai=rows[i][3]
            row_surface=font2.render(f"{i+1}. Streak {streak}  {player}-{ai}  ({margin:+d})",True,WHITE)
            row_rect=row_surface.get_rect(center=(WIDTH//2,160+i*55))
            screen.blit(row_surface,row_rect)

        #show the button for the current sort
        if sort_by==0:
            sort_streak.draw(screen)
        else:
            sort_recent.draw(screen)
        back.draw(screen)
        pygame.display.flip()

#main!
def main():
    #render the title & location of it
    text_surface=font.render("Pong", True, WHITE)
    text_rect=text_surface.get_rect()
    text_rect.center=(WIDTH//2,(HEIGHT//2)-150)

    #create start & quit objects
    start=UI(center_position=(400,280),size=30,bg_colour=BLACK,text_colour=WHITE,text="Start")
    scores_btn=UI(center_position=(400,350),size=30,bg_colour=BLACK,text_colour=WHITE,text="Leaderboard")
    quit=UI(center_position=(400,420),size=30,bg_colour=BLACK,text_colour=WHITE,text="Quit")

    #main loop
    while True:
        #get mouse position for button hovering
        mouse_pos=pygame.mouse.get_pos()

        #event loop
        for event in pygame.event.get():
            #make quitting the program possible thru x button
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            #for clicks
            if event.type == pygame.MOUSEBUTTONDOWN:
                #if clicking start, starts game
                if start.rect.collidepoint(mouse_pos):
                    game(quit)
                #if clicking leaderboard, shows it
                if scores_btn.rect.collidepoint(mouse_pos):
                    leaderboard()
                #if clicking quit, quits
                if quit.rect.collidepoint(mouse_pos):
                    pygame.quit()
                    sys.exit()

        #make bg black
        screen.fill(BLACK)

        #update buttons for hovering
        start.update(pygame.mouse.get_pos())
        scores_btn.update(pygame.mouse.get_pos())
        quit.update(pygame.mouse.get_pos())
        #display everything!
        screen.blit(text_surface, text_rect)
        scores_btn.draw(screen)
        quit.draw(screen)
        start.draw(screen)
        pygame.display.flip()

#speed limit so the ball cant get out of control
MAX_SPEED=12

#flip a speed & change it slightly, capped at MAX_SPEED
def bounce(speed):
    new=-speed*r.uniform(0.98,1.1)
    return max(-MAX_SPEED,min(MAX_SPEED,new))

#ball
def ball_obj(ball,player,ai,score):
    #call move function
    ball.move()

    #collisions + sfx
    #only bounce if moving towards the thing & push ball back out of it,
    #otherwise it flips every frame while overlapping and gets stuck
    if ball.rect.top<=0 and ball.yspd<0:
        wall_hit.play()
        ball.rect.top=0
        ball.yspd=bounce(ball.yspd)
    if ball.rect.bottom>=HEIGHT and ball.yspd>0:
        wall_hit.play()
        ball.rect.bottom=HEIGHT
        ball.yspd=bounce(ball.yspd)
    if ball.rect.colliderect(player.rect) and ball.xspd>0:
        paddle_hit.play()
        ball.rect.right=player.rect.left
        ball.xspd=bounce(ball.xspd)
    if ball.rect.colliderect(ai.rect) and ball.xspd<0:
        paddle_hit.play()
        ball.rect.left=ai.rect.right
        ball.xspd=bounce(ball.xspd)
    #scoring
    if ball.rect.right >= WIDTH:
        ai_score.play()
        score[0]+=1
        ball.reset()
    elif ball.rect.left<=0:
        player_score.play()
        score[1]+=1
        ball.reset()

#actual game
def game(quit):
    #load settings from function
    settings=load_settings()

    #get settings from dictionary
    ai_speed=settings["AI_SPEED"]
    ball_speed=settings["BALL_SPEED"]
    win_score=int(settings["WIN_SCORE"])
    ai_error=int(settings["AI_ERROR"])
    ai_reaction=int(settings["AI_REACTION"])

    #make grid for the background
    grid = [[0 for _ in range(20)] for _ in range(15)]
    def draw_grid():
        for y in range(len(grid)):
            for x in range(len(grid[y])):
                pygame.draw.rect(screen,(40,40,40),(x*40,y*40,40,40),1)
    
    #clock for fps
    clock=pygame.time.Clock()
    #initalize objects
    ai=Paddle(40,250,ai_speed,ai_error,ai_reaction)
    player=Paddle(WIDTH-55,250,5)
    ball=Ball(25,WIDTH,25,HEIGHT,ball_speed)

    #initalize score
    score=[0,0]
    
    #variable for loop
    start=True

    #loop for variable above
    while start:
        #make quitting the program possible thru x button
        for event in pygame.event.get():
            if event.type==pygame.QUIT:
                pygame.quit()
                sys.exit()

        #player paddle movement
        mouse_y=pygame.mouse.get_pos()[1]
        player.rect.centery=mouse_y

        #keep paddle on screen
        if player.rect.top<0:
            player.rect.top=0
        if player.rect.bottom>HEIGHT:
            player.rect.bottom=HEIGHT

        #ai paddle movement
        ai.left_move(ball)

        #ball
        ball_obj(ball,player,ai,score)

        #background
        screen.fill(BLACK)
        #grid & seperating line down the middle
        draw_grid()
        pygame.draw.line(screen,WHITE,(WIDTH//2,0),(WIDTH//2,HEIGHT),3)

        #display objects
        ai.draw(screen)
        player.draw(screen)
        ball.draw(screen)

        #show ai score
        ai_score_text=font.render(str(score[0]),True,WHITE)
        screen.blit(ai_score_text,((WIDTH//2)-60,20))
        
        #show player score
        player_score_text=font.render(str(score[1]),True,WHITE)
        screen.blit(player_score_text,((WIDTH//2)+20,20))
        pygame.display.flip()

        #fps
        clock.tick(60)

        #game ends @ win score from settings
        if score[0]>=win_score or score[1]>=win_score:
            postgame(quit,score)

#retry/quit screen
def postgame(quit,score):
    #make streak + highscore global variables
    global streak
    global highscore

    #if right score (player) is higher, player wins
    if score[0]<score[1]:
        #play win sfx & change main text
        player_win.play()
        text_surface=font.render("You Win!",True,WHITE)
        #update streak
        write()
    #if left scores higher, ai wins
    elif score[0]>score[1]:
        #play win sfx & change main text
        ai_win.play()
        text_surface=font.render("Game Over.",True,WHITE)
        #clear streak
        streak=0
        streak_file=open(FILES / "streak.txt","w")
        streak_file.write(str(streak))
        streak_file.close()

    #save this game to the leaderboard
    save_score(streak,score[1],score[0])

    #keep bg black
    screen.fill(BLACK)

    #main text (win/loss)
    text_rect=text_surface.get_rect()
    text_rect.center=(WIDTH//2,(HEIGHT//2)-150)

    #initalize streak text
    streak_surface=font2.render(f"Win Streak: {str(streak)}",True,WHITE)
    streak_rect=streak_surface.get_rect()
    streak_rect.center=((WIDTH//2)+200,(HEIGHT//2)+200)
    
    #initalize highscore text
    highscore_surface=font2.render(f"High Score: {str(highscore)}",True,WHITE)
    highscore_rect=highscore_surface.get_rect()
    highscore_rect.center=((WIDTH//2)-200,(HEIGHT//2)+200)

    #initalize retry button/obhject
    retry=UI(center_position=(400,300),size=30,bg_colour=BLACK,text_colour=WHITE,text="Retry")

    #loop
    while True:
        #get mouse position
        mouse_pos=pygame.mouse.get_pos()

        for event in pygame.event.get():
            #make sure x = quit
            if event.type==pygame.QUIT:
                pygame.quit()
                sys.exit()
            #on click
            if event.type==pygame.MOUSEBUTTONDOWN:
                #replay game, reset scores
                if retry.rect.collidepoint(mouse_pos):
                    score[0]=0
                    score[1]=0
                    return score[0], score[1]
                #quit game
                if quit.rect.collidepoint(mouse_pos):
                    pygame.quit()
                    sys.exit()
        
        #keep bg black
        screen.fill(BLACK)

        #keep buttons updated for hover enlarfement
        retry.update(pygame.mouse.get_pos())
        quit.update(pygame.mouse.get_pos())

        #display everything
        screen.blit(text_surface,text_rect)
        screen.blit(streak_surface,streak_rect)
        screen.blit(highscore_surface,highscore_rect)
        quit.draw(screen)
        retry.draw(screen)
        pygame.display.flip()

#update streak+highscore on win
def write():
    #make variables global
    global streak
    global highscore
    #get streak pre update
    streak_file=open(FILES / "streak.txt","r")
    streak=int(streak_file.readline().strip())
    #update (add one)
    streak+=1
    #close file
    streak_file.close()
    #open file on write
    streak_file=open(FILES / "streak.txt","w")
    #update streak
    streak_file.write(str(streak))
    #close file
    streak_file.close()

    #if highscore is still highest, just return 
    if highscore>streak:
        return
    #if streak is higher, its the new highscore
    else:
        highscore=streak
        #open/reset file
        file=open(FILES/"highscore.txt","w")
        #write new highscore
        file.write(str(highscore))
        #close file
        file.close()

#call main
main()

