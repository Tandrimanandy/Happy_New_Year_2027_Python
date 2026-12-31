"""Portrait fireworks recreation: all effects are drawn locally with Pygame.

python -m pip install -r requirements.txt
python happy_new_year.py
SPACE replay | P pause | ESC quit | S save screenshot
"""
import argparse
import math
import os
import random
from pathlib import Path

os.environ['PYGAME_HIDE_SUPPORT_PROMPT'] = '1'
TAU = math.tau
WIDTH, HEIGHT, HORIZON = 478, 850, 418
DURATION = 16.63


def clamp(x, low=0., high=1.):
    return max(low, min(high, x))


def ease(x):
    x = clamp(x)
    return x*x*(3-2*x)


def options():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--year', default='2027')
    p.add_argument('--message', default='Happy New Year')
    p.add_argument('--scale', type=float, default=1., help='Window scale, e.g. 1.25')
    p.add_argument('--fps', type=int, default=60)
    p.add_argument('--once', action='store_true')
    p.add_argument('--headless', action='store_true')
    p.add_argument('--frames', type=int, default=0)
    p.add_argument('--snapshot-dir', type=Path, help='Save frames at 2, 4, 6, 8, 10, 12 and 14 seconds')
    p.add_argument('--screenshot', type=Path, help='Save the final rendered frame')
    args = p.parse_args()
    if not .5 <= args.scale <= 3:
        p.error('--scale must be between 0.5 and 3')
    if not 15 <= args.fps <= 120:
        p.error('--fps must be between 15 and 120')
    if args.frames < 0:
        p.error('--frames cannot be negative')
    return args


class Show:
    """Deterministic, time-based rendering keeps speed independent of frame rate."""
    def __init__(self, pg, year, message):
        self.pg = pg
        self.rng = random.Random(2027)
        self.canvas = pg.Surface((WIDTH, HEIGHT))
        self.sky = pg.Surface((WIDTH, HORIZON))
        self.city = pg.Surface((WIDTH, HORIZON), pg.SRCALPHA)
        self.effects = pg.Surface((WIDTH, HORIZON))
        self.glows = {}
        self.palette = [(255,222,151), (255,138,156), (126,190,255),
                        (153,249,182), (224,174,255), (255,245,220)]
        self.editor_font = self.font('consolas', 12)
        self.ui_font = self.font('consolas', 11, True)
        self.tiny_font = self.font('consolas', 8)
        self.make_city()
        self.year = self.make_text(year, (35, 145, 411, 147), (255,240,179), 1.05, True)
        self.greeting = self.make_text(message, (29, 78, 422, 51), (246,255,248), 1.0)
        self.numbers = {str(i): self.make_text(str(i), (389, 80, 35, 72),
                                             (255,228,151), 1.6) for i in range(1,4)}
        self.shells = []
        self.build_fireworks()
        self.rain = [(self.rng.uniform(26,452), self.rng.uniform(55,240),
                      self.rng.uniform(8.95,9.45), self.rng.uniform(20,50),
                      self.rng.random()*TAU) for _ in range(245)]
        self.water_samples = [(self.rng.randrange(2,476), self.rng.randrange(2,65),
                               self.rng.random(), self.rng.random()*TAU)
                              for _ in range(4000)]
        # The editor is a visual transcription, not the implementation being executed.
        self.code = '\n'.join([
            '# CoderAsia • New Year '+year,
            'import numpy as np',
            'from fireworks import Stage, Shell',
            '', 'YEAR = '+repr(year) if not year.isdigit() else 'YEAR = '+year,
            'MIDNIGHT = 2.25', 'stage = Stage(glow=True)', '',
            'def celebrate(t):', '    stage.countdown([3, 2, 1])',
            '    stage.launch_rocket(center=True)', '    if t >= MIDNIGHT:',
            '        burst = Shell.bloom("gold")', '        burst.ring(satellites=6)',
            '        dust = stage.glitter(YEAR)', '        dust.type('+repr(message)+')',
            '        stage.finale(salvo=8)', '        dust.fall(gravity=9.8)',
            '    stage.mirror_water(ripples=True)', '    return stage.render("@coder.asia")'])

    def font(self, name, size, bold=False, italic=False):
        return self.pg.font.SysFont(name, size, bold, italic)

    def make_city(self):
        pg, r = self.pg, self.rng
        self.sky.fill((0,0,2))
        for y in range(280,HORIZON):
            pg.draw.line(self.sky, (0,0,2+int((y-280)/23)), (0,y), (WIDTH,y))
        for _ in range(100):
            x,y = r.randrange(WIDTH), r.randrange(30,HORIZON)
            self.sky.set_at((x,y), (r.randrange(4,15),r.randrange(8,20),r.randrange(15,32)))
        x = 0
        while x < WIDTH:
            w = r.randrange(7,18)
            h = r.randrange(12,45) + (35 if 330<x<405 else 0)
            color = (10,18,32)
            pg.draw.rect(self.city,(0,1,5),(x,HORIZON-h,w,h))
            pg.draw.rect(self.city,color,(x,HORIZON-h,w,h),1)
            for wx in range(x+2,x+w-1,3):
                for wy in range(HORIZON-h+3,HORIZON-1,5):
                    if r.random()<.60:
                        value=r.randrange(28,100)
                        self.city.set_at((wx,wy),(value//2,value*3//4,value))
            x+=w+2
        # Clock tower dimensions and position follow the supplied portrait frame.
        pg.draw.rect(self.city,(2,3,7),(70,315,33,103))
        pg.draw.rect(self.city,(74,76,69),(70,315,33,103),1)
        pg.draw.polygon(self.city,(109,112,95),[(68,314),(86,282),(105,314)],1)
        pg.draw.line(self.city,(178,173,140),(86,282),(86,270))
        pg.draw.circle(self.city,(166,154,125),(86,273),1)
        for x in [73,77,95,99]:
            for y in range(320,417,3):
                self.city.set_at((x,y),(85,81,64))
        pg.draw.ellipse(self.city,(164,147,119),(80,320,12,21),1)
        pg.draw.line(self.city,(255,199,165),(86,324),(86,333),2)
        pg.draw.line(self.city,(236,199,162),(86,331),(89,334))
        pg.draw.line(self.city,(73,78,76),(0,417),(477,417))

    def make_text(self, text, rect, color, step, numerals=False):
        pg, r = self.pg, self.rng
        font = self.font('timesnewroman' if numerals else 'georgia', 180, True, True)
        mask = font.render(text, True, 'white')
        # Tight ink bounding box, then fit to the reference's proportions.
        bounds = mask.get_bounding_rect(min_alpha=80)
        if not bounds.width:
            return []
        x0,y0,w,h = rect
        mask = pg.transform.smoothscale(mask.subsurface(bounds),(w,h))
        if numerals:
            thick=pg.Surface((w,h),pg.SRCALPHA)
            for dx,dy in [(0,0),(-2,0),(2,0),(0,-1),(0,1)]:
                thick.blit(mask,(dx,dy))
            mask=thick
        points=[]
        for gy in range(int(h/step)):
            for gx in range(int(w/step)):
                x = clamp(gx*step+r.uniform(-.5,.5),0,w-1)
                y = clamp(gy*step+r.uniform(-.5,.5),0,h-1)
                if mask.get_at((int(x),int(y))).a > 110:
                    points.append((x+x0,y+y0,r.random()*TAU,color,
                                   r.uniform(-1,1),r.uniform(-1,1)))
        return points

    def glow(self, target, x, y, color, radius=5, strength=1.):
        pg=self.pg
        level=int(clamp(strength)*12)
        if not level:
            return
        key=(color,radius,level)
        if key not in self.glows:
            s=pg.Surface((radius*2+1,radius*2+1))
            for rr in range(radius,0,-1):
                v=(1-rr/(radius+1))**3 * level/12
                pg.draw.circle(s,tuple(int(c*v) for c in color),(radius,radius),rr)
            self.glows[key]=s
        target.blit(self.glows[key],(int(x)-radius,int(y)-radius),special_flags=pg.BLEND_RGB_ADD)

    def add_shell(self, start, x, y, color, count, speed, life, gravity=38, drag=.50):
        r=self.rng
        points=[]
        for i in range(count):
            a=i*TAU/count+r.uniform(-.016,.016)
            v=speed*(r.uniform(.83,1.02) if i%4==0 else math.sqrt(r.uniform(.025,1.)))
            points.append((math.cos(a)*v,math.sin(a)*v,r.uniform(.8,1.15),r.random()*TAU))
        self.shells.append((start,x,y,color,life,gravity,drag,points))

    def build_fireworks(self):
        gold=(240,221,172)
        self.add_shell(2.65,239,175,gold,330,182,3.5,48,.58)
        self.add_shell(2.70,239,175,(255,248,223),155,146,2.7,38,.55)
        for i in range(6):
            a=i*TAU/6
            self.add_shell(3.20+i*.045,239+90*math.cos(a),175+68*math.sin(a),
                           self.palette[(i+1)%6],85,57,1.8,12,.60)
        for i in range(18):
            a=i*TAU/18
            self.add_shell(3.65+(i%3)*.16,239+172*math.cos(a),196+148*math.sin(a),
                           (245,242,223),38,23,1.2,18,.90)
        for i,(x,y) in enumerate([(63,59),(406,62),(77,310),(412,332),(64,119),(404,135)]):
            self.add_shell(6.8+i*.19,x,y,self.palette[(i+1)%6],95,49,2.3,9,.45)

    def render_shells(self,t):
        pg=self.pg
        for start,x,y,color,life,g,k,points in self.shells:
            age=t-start
            if not 0<=age<life:
                continue
            factor=(1-math.exp(-k*age))/k
            gravity=g*(age-factor)/k
            fade=clamp((life-age)/.8)*min(1,age*12)
            if age<.22:
                self.glow(self.effects,x,y,(255,240,199),26,(1-age/.22)*.85)
            for vx,vy,variation,phase in points:
                a=age*variation
                f=(1-math.exp(-k*a))/k
                xx=x+vx*f; yy=y+vy*f+g*(a-f)/k
                if not 1<xx<477 or not 1<yy<417:
                    continue
                flick=.65+.35*(.5+.5*math.sin(phase+age*19))**3
                # A fine tapering, curved trail instead of thick painted streaks.
                end=(int(xx),int(yy))
                for j in range(1,17):
                    aa=max(0.,a-j*.038)
                    ff=(1-math.exp(-k*aa))/k
                    old=(int(x+vx*ff),int(y+vy*ff+g*(aa-ff)/k))
                    strength=fade*flick*(1-j/19)*.83
                    c=tuple(int(v*strength) for v in color)
                    pg.draw.line(self.effects,c,old,end)
                    if j%4==0 and math.sin(phase+j+age*15)>.35:
                        self.glow(self.effects,old[0],old[1],(255,249,224),2,fade*.65)
                    end=old
                c=tuple(int(v*fade*(.65+.35*flick)) for v in color)
                self.effects.set_at((int(xx),int(yy)),c)
                if math.sin(phase+age*24)>.70:
                    self.glow(self.effects,xx,yy,color,3,fade)

    def render_rocket(self,t):
        if not .35<t<2.65:
            return
        r=random.Random(int(t*60))
        f=(t-.35)/2.3
        x,y=239,405-230*f
        self.glow(self.effects,x,y,(255,229,155),30,.75)
        self.glow(self.effects,x,y,(255,250,224),10,1)
        for _ in range(60):
            d=r.uniform(0,42)
            xx=x+r.gauss(0,1.2+d*.035)
            yy=y+d
            if yy<417:
                c=(int(210*(1-d/45)),int(170*(1-d/45)),int(92*(1-d/45)))
                self.pg.draw.line(self.effects,c,(xx,yy),(xx+r.uniform(-1,1),yy+3))

    def draw_dust(self,points,t,start,form_duration,fall=False):
        pg=self.pg
        if t<start:
            return
        form=ease((t-start)/form_duration)
        fade=clamp((t-start)*2.5)
        f=max(0.,t-9.15) if fall else 0
        fade*=clamp(1-f/.65)
        if fade<=0:
            return
        for i,(x,y,phase,color,dx,dy) in enumerate(points):
            spread=(1-form)**2
            xx=x+dx*185*spread+math.sin(phase+t*2)*spread*7
            yy=y+dy*140*spread
            if f:
                yy+=f*f*(100+40*dy)
                xx+=dx*f*4
            if not 0<=xx<WIDTH or not 0<=yy<HORIZON:
                continue
            twinkle=.72+.28*(.5+.5*math.sin(phase+t*9))
            c=tuple(min(255,int(v*fade*twinkle)) for v in color)
            pg.draw.line(self.effects,c,(int(xx),int(yy)),(int(xx),int(yy)))
            if i%11==0 and twinkle>.96:
                self.glow(self.effects,xx,yy,color,3,fade*.70)

    def render_rain(self,t):
        pg=self.pg
        for x,y,start,v,phase in self.rain:
            a=t-start
            if not 0<a<3.4:
                continue
            yy=y+v*a+12*a*a
            xx=x+math.sin(phase)*a*3
            if yy>=417:
                continue
            alpha=clamp(a*4)*clamp((3.4-a)/.75)
            tail=25+min(90,a*25)
            for j in range(6):
                c=int((35+j*19)*alpha)
                pg.draw.line(self.effects,(c,c,int(c*.88)),(xx,yy-tail+j*tail/6),
                             (xx,yy-tail+(j+1)*tail/6))
            self.glow(self.effects,xx,yy,(250,249,223),3,alpha)
            if math.sin(phase+t*14)>.78:
                pg.draw.line(self.effects,(225,224,201),(xx-2,yy),(xx+2,yy))

    def render_water(self,t,scene):
        pg=self.pg
        reflection=pg.transform.smoothscale(pg.transform.flip(scene,False,True),(WIDTH,67))
        for x,y,seed,phase in self.water_samples:
            offset=math.sin(t*2+y*.21+phase)*2
            sx=int(clamp(x+offset,0,477))
            color=reflection.get_at((sx,y))
            factor=(.40+.65*seed)*(1-y/80)*(.65+.35*math.sin(t*3+phase)**2)
            c=tuple(int(v*factor) for v in color[:3])
            if max(c)>10:
                length=1+int(y/25+seed*2)
                pg.draw.line(self.canvas,c,(x,HORIZON+y),(x+length,HORIZON+y))

    def editor(self,t):
        pg=self.pg
        rect=pg.Rect(17,502,444,320)
        pg.draw.rect(self.canvas,(0,1,3),rect,border_radius=13)
        pg.draw.rect(self.canvas,(56,62,60),rect,1,border_radius=13)
        pg.draw.rect(self.canvas,(5,15,24),(18,503,442,30),border_top_left_radius=12,border_top_right_radius=12)
        for x,c in [(33,(236,136,113)),(48,(231,209,102)),(63,(128,215,136))]:
            pg.draw.circle(self.canvas,c,(x,517),4)
            pg.draw.circle(self.canvas,(225,227,199),(x-1,516),1)
        label=self.ui_font.render('happy_2027.py',True,(220,229,225))
        self.canvas.blit(label,label.get_rect(center=(239,518)))
        tag=self.tiny_font.render('reference recreation',True,(134,154,167))
        self.canvas.blit(tag,(460-tag.get_width()-10,514))
        progress=clamp((t-.3)/11.7)
        for x in range(20,20+int(438*progress)):
            f=(x-20)/438
            pg.draw.line(self.canvas,(int(120+110*f),int(207+10*f),int(222-87*f)),(x,532),(x,533))
        typed=self.code[:int(progress*len(self.code))]
        lines=typed.split('\n')
        first=max(0,len(lines)-12)
        self.canvas.set_clip((20,540,438,270))
        for row,line in enumerate(lines[first:]):
            idx=first+row
            yy=548+row*22
            num=self.editor_font.render(str(idx+1).rjust(2),True,(107,124,137))
            self.canvas.blit(num,(29,yy))
            color=(169,189,202) if line.startswith('#') else (222,226,204)
            if idx==len(lines)-1 and progress<1:
                pg.draw.rect(self.canvas,(7,10,5),(20,yy-1,438,19))
                self.canvas.blit(num,(29,yy))
                pg.draw.line(self.canvas,(207,216,172),(20,yy),(20,yy+17),2)
            txt=self.editor_font.render(line,True,color)
            self.canvas.blit(txt,(55,yy))
            if idx==len(lines)-1 and progress<1 and int(t*3)%2==0:
                cx=55+txt.get_width()
                pg.draw.rect(self.canvas,(207,225,169),(cx+1,yy,2,14))
        self.canvas.set_clip(None)

    def render(self,t):
        pg=self.pg
        self.canvas.fill('black'); self.effects.fill('black')
        self.render_rocket(t)
        self.render_shells(t)
        if .35<t<2.65:
            digit=str(max(1,3-int((t-.35)/.77)))
            self.draw_dust(self.numbers[digit],t,0,.01)
        self.draw_dust(self.year,t,5.15,1.75,True)
        self.draw_dust(self.greeting,t,6.3,1.1,True)
        self.render_rain(t)
        scene=self.sky.copy()
        scene.blit(self.effects,(0,0),special_flags=pg.BLEND_RGB_ADD)
        bloom=pg.transform.smoothscale(self.effects,(WIDTH//5,HORIZON//5))
        bloom=pg.transform.smoothscale(bloom,(WIDTH,HORIZON))
        bloom.fill((95,95,95),special_flags=pg.BLEND_RGB_MULT)
        scene.blit(bloom,(0,0),special_flags=pg.BLEND_RGB_ADD)
        scene.blit(self.city,(0,0))
        self.canvas.blit(scene,(0,0))
        self.render_water(t,scene)
        self.editor(t)
        # Fade the entire composition as the reference fades at the end.
        visibility=ease(t/.35)*clamp(1-(t-13)/1.7)
        if visibility<1:
            v=int(255*visibility)
            self.canvas.fill((v,v,v),special_flags=pg.BLEND_RGB_MULT)
        return self.canvas


def main():
    args=options()
    if args.headless:
        os.environ['SDL_VIDEODRIVER']='dummy'
    try:
        import pygame as pg
    except ImportError:
        raise SystemExit('Install the dependency first: python -m pip install -r requirements.txt')
    pg.display.init(); pg.font.init()
    size=(round(WIDTH*args.scale),round(HEIGHT*args.scale))
    screen=pg.display.set_mode(size)
    pg.display.set_caption('New Year Fireworks V2 | SPACE replay | P pause | ESC quit')
    show=Show(pg,str(args.year),args.message)
    clock=pg.time.Clock()
    t=0.; frames=0; paused=False; running=True; saved=set()
    screenshot=args.screenshot
    while running:
        dt=1/args.fps if args.headless else min(clock.tick(args.fps)/1000,.10)
        for e in pg.event.get():
            if e.type==pg.QUIT:
                running=False
            elif e.type==pg.KEYDOWN:
                if e.key==pg.K_ESCAPE: running=False
                elif e.key==pg.K_SPACE: t=0.; saved.clear()
                elif e.key==pg.K_p: paused=not paused
                elif e.key==pg.K_s:
                    pg.image.save(show.canvas,str(Path.cwd()/'fireworks_screenshot.png'))
        if not running: break
        if not paused: t+=dt
        end=t>=DURATION
        if end and not args.once: t%=DURATION
        frame=show.render(min(t,DURATION))
        screen.blit(frame if size==(WIDTH,HEIGHT) else pg.transform.smoothscale(frame,size),(0,0))
        pg.display.flip()
        frames+=1
        if args.snapshot_dir:
            for stamp in (2,4,6,8,10,12,14):
                if t>=stamp and stamp not in saved:
                    args.snapshot_dir.mkdir(parents=True,exist_ok=True)
                    pg.image.save(frame,str(args.snapshot_dir/f'frame_{stamp:02d}.png'))
                    saved.add(stamp)
        if (args.frames and frames>=args.frames) or (end and args.once): break
    if screenshot:
        screenshot.parent.mkdir(parents=True,exist_ok=True)
        pg.image.save(show.canvas,str(screenshot))
    pg.quit()
    print(f'Completed {frames} frames successfully.')


if __name__=='__main__':
    main()
