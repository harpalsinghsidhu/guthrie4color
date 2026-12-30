from kivy.app import App
from kivy.core.window import Window 
from kivy.graphics import Color, Line, Rectangle
from kivy.metrics import dp
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.button import Button
from kivy.uix.label import Label 
from kivy.uix.widget import Widget 

PAINT = [(.90, .30, .28), (.96, .76, .22), (.25, .68, .40), (.26, .52, .90)]
BLANK = (.86, .84, .78)

# Schematic map of the ceremonial counties: one letter per tile, north at the top
GRID = """
........AA............
.......AAAA...........
......AAAABB..........
.....DDAACBB..........
....DDDDCCCC..........
....DDDDDCCCC.........
.....DDDEEEEEE........
......IIEEEEEEE.......
......IIIHHEEFFF......
......IIIHHHGFFFF.....
.....JJKKKHGGGFOOO....
.....JJKKKMGGGOOOO....
......LLLMMMNNOOOO....
.....QLLPPMMTTOOOOXXX.
.....QQQPPPPTTUOOXXXXX
.....QQQPPSTTTUVWWXXXX
.....ZQaaRSSTTVVWWXXX.
.....ZZaaaSSSVVVWWYYY.
.....ZZbbaSScVVeWWYYY.
......bbbbbccddefgggY.
.......mlbbccddffggg..
.......mmkkkjdhhhhgg..
.......mmkkjjjhhihhh..
....nnmmmkkqqsshhhtttt
...nnnnmppkqqsssttttt.
..onnnnpppqqqvvsuuut..
.ooonn..pp.qqvvvuu....
ooo...................
............rr........
""".split()
NAMES = ("Northumberland,Tyne and Wear,Durham,Cumbria,North Yorkshire,"
         "East Riding of Yorkshire,South Yorkshire,West Yorkshire,Lancashire,"
         "Merseyside,Greater Manchester,Cheshire,Derbyshire,Nottinghamshire,"
         "Lincolnshire,Staffordshire,Shropshire,West Midlands,Warwickshire,"
         "Leicestershire,Rutland,Northamptonshire,Cambridgeshire,Norfolk,Suffolk,"
         "Herefordshire,Worcestershire,Gloucestershire,Oxfordshire,"
         "Buckinghamshire,Bedfordshire,Hertfordshire,Essex,Greater London,"
         "City of London,Berkshire,Wiltshire,Bristol,Somerset,Devon,Cornwall,"
         "Dorset,Hampshire,Isle of Wight,Surrey,Kent,East Sussex,"
         "West Sussex").split(",")
KEYS = "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuv"


def county_data():
    cells, near = {}, [set() for _ in KEYS]
    for r, row in enumerate(GRID):
        for c, ch in enumerate(row):
            if ch != ".":
                cells[c, r] = KEYS.index(ch)
    for (c, r), a in cells.items():
        for other in ((c + 1, r), (c, r + 1)):
            b = cells.get(other, a)
            if a != b:
                near[a].add(b)
                near[b].add(a)
    return cells, near 
    
    
class Board(Widget):
    def __init__(self, say, **kw):
        super().__init__(**kw)
        self.say, self.pick = say, 0
        self.cells, self.near = county_data()
        self.fill = [None] * len(self.near)
        self.bind(pos=self.draw, size=self.draw)
        
    def rgb(self, region):
        paint = self.fill[region]
        return BLANK if paint is None else PAINT[paint]
        
    def layout(self):
        s = min(self.width / 22, self.height / 29)
        return s, self.center_x - 11 * s, self.center_y + 14.5 * s
        
    def draw(self, *_):
        self.canvas.clear()
        with self.canvas:
            self.draw_map()
            
    def draw_map(self):
        s, left, top = self.layout()
        for (c, r), a in self.cells.items():
            Color(*self.rgb(a))
            Rectangle(pos=(left + c * s, top - (r + 1) * s), size=(s + 1, s + 1))
        Color(.08, .09, .13)
        for (c, r), a in self.cells.items():
            x, y = left + c * s, top - (r + 1) * s
            for other, line in (((c - 1, r), (x, y, x, y + s)),
                                ((c + 1, r), (x + s, y, x + s, y + s)),
                                ((c, r - 1), (x, y + s, x + s, y + s)),
                                ((c, r + 1), (x, y, x + s, y))):
                if self.cells.get(other) != a:
                    Line(points=line, width=dp(1))
                    
    def region_at(self, x, y):
        s, left, top = self.layout()
        return self.cells.get((int((x - left) // s), int((top - y) // s)))
        
    def on_touch_up(self, touch):
        if not self.collide_point(*touch.pos):
            return False
        self.paint(self.region_at(*touch.pos))
        return True
        
    def paint(self, region):
        if region is None:
            return 
        name = NAMES[region]
        if self.fill[region] == self.pick:
            self.fill[region] = None
        elif any(self.fill[n] == self.pick for n in self.near[region]):
            self.say(f"{name}: a neighbour already has that colour")
            return 
        else:
            self.fill[region] = self.pick 
        left = self.fill.count(None)
        self.say(f"{name}  |  {left} left" if left else f"{name}  |  Solved!")
        self.draw()
        
    def clear(self):
        self.fill = [None] * len(self.near)
        self.say("Tap a county to learn its name")
        self.draw()
        
        
class Guthrie4Color(App):
    title = "Guthrie Puzzle"
    
    def build(self):
        Window.clearcolor = (.08, .09, .13, 1)
        root = BoxLayout(orientation="vertical", padding=dp(8), spacing=dp(6))
        info = Label(text="Tap a county to learn its name", size_hint_y=None, height=dp(44))
        board = Board(lambda text: setattr(info, "text", text))
        colours = BoxLayout(size_hint_y=None, height=dp(56), spacing=dp(8))
        buttons = []
        
        def choose(button):
            board.pick = button.index
            for b in buttons:
                b.text = "PICKED" if b is button else ""
                
        for i, rgb in enumerate(PAINT):
            b = Button(background_normal="", background_color=(*rgb, 1), bold=True)
            b.index = i
            b.bind(on_release=choose)
            buttons.append(b)
            colours.add_widget(b)
        choose(buttons[0])
        menu = BoxLayout(size_hint_y=None, height=dp(48), spacing=dp(8))
        menu.add_widget(Button(text="Clear", on_release=lambda _: board.clear()))
        for widget in (info, board, colours, menu):
            root.add_widget(widget)
        return root 
        
        
if __name__ == "__main__":
    Guthrie4Color().run()
    
