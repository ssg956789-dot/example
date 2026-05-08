import tkinter as tk
import random

# ── 상수 ───────────────────────────────────────────────
COLS, ROWS = 10, 20
CELL = 30
WIDTH  = COLS * CELL
HEIGHT = ROWS * CELL
SIDE_W = 160
FPS_INIT = 500   # ms per drop

COLORS = {
    'I': '#00FFFF', 'O': '#FFFF00', 'T': '#AA00FF',
    'S': '#00FF00', 'Z': '#FF0000', 'J': '#0000FF', 'L': '#FF8800',
}

SHAPES = {
    'I': [[(0,1),(1,1),(2,1),(3,1)], [(2,0),(2,1),(2,2),(2,3)]],
    'O': [[(0,0),(1,0),(0,1),(1,1)]],
    'T': [[(0,1),(1,1),(2,1),(1,0)], [(1,0),(1,1),(1,2),(2,1)],
          [(0,1),(1,1),(2,1),(1,2)], [(1,0),(1,1),(1,2),(0,1)]],
    'S': [[(1,0),(2,0),(0,1),(1,1)], [(1,0),(1,1),(2,1),(2,2)]],
    'Z': [[(0,0),(1,0),(1,1),(2,1)], [(2,0),(1,1),(2,1),(1,2)]],
    'J': [[(0,0),(0,1),(1,1),(2,1)], [(1,0),(2,0),(1,1),(1,2)],
          [(0,1),(1,1),(2,1),(2,2)], [(1,0),(1,1),(0,2),(1,2)]],
    'L': [[(2,0),(0,1),(1,1),(2,1)], [(1,0),(1,1),(1,2),(2,2)],
          [(0,1),(1,1),(2,1),(0,2)], [(0,0),(1,0),(1,1),(1,2)]],
}


# ── 게임 로직 ───────────────────────────────────────────
class Tetris:
    def __init__(self):
        self.board = [[None]*COLS for _ in range(ROWS)]
        self.score = 0
        self.level = 1
        self.lines = 0
        self.game_over = False
        self.paused   = False
        self.piece = None
        self.next_type = random.choice(list(SHAPES))
        self.spawn()

    def spawn(self):
        t = self.next_type
        self.next_type = random.choice(list(SHAPES))
        self.ptype  = t
        self.prot   = 0
        self.px, self.py = COLS//2 - 2, 0
        if self.collide(self.px, self.py, self.prot):
            self.game_over = True

    def cells(self, px, py, rot):
        return [(px+dx, py+dy) for dx,dy in SHAPES[self.ptype][rot % len(SHAPES[self.ptype])]]

    def collide(self, px, py, rot):
        for x,y in self.cells(px, py, rot):
            if x < 0 or x >= COLS or y >= ROWS:
                return True
            if y >= 0 and self.board[y][x]:
                return True
        return False

    def lock(self):
        for x,y in self.cells(self.px, self.py, self.prot):
            if y >= 0:
                self.board[y][x] = self.ptype
        cleared = 0
        new_board = [r for r in self.board if any(c is None for c in r)]
        cleared = ROWS - len(new_board)
        self.board = [[None]*COLS for _ in range(cleared)] + new_board
        pts = [0,100,300,500,800]
        self.score += pts[cleared] * self.level
        self.lines += cleared
        self.level = self.lines // 10 + 1
        self.spawn()

    def move(self, dx):
        if not self.collide(self.px+dx, self.py, self.prot):
            self.px += dx

    def rotate(self):
        nr = (self.prot+1) % len(SHAPES[self.ptype])
        if not self.collide(self.px, self.py, nr):
            self.prot = nr
        elif not self.collide(self.px-1, self.py, nr):
            self.px -= 1; self.prot = nr
        elif not self.collide(self.px+1, self.py, nr):
            self.px += 1; self.prot = nr

    def drop(self):
        if not self.collide(self.px, self.py+1, self.prot):
            self.py += 1
            return True
        else:
            self.lock()
            return False

    def hard_drop(self):
        while not self.collide(self.px, self.py+1, self.prot):
            self.py += 1
            self.score += 2
        self.lock()

    def ghost_y(self):
        gy = self.py
        while not self.collide(self.px, gy+1, self.prot):
            gy += 1
        return gy


# ── UI ─────────────────────────────────────────────────
class App:
    def __init__(self, root):
        self.root = root
        root.title("Tetris")
        root.resizable(False, False)
        root.configure(bg='#1a1a2e')

        # 캔버스
        self.canvas = tk.Canvas(root, width=WIDTH, height=HEIGHT,
                                bg='#0f0f23', highlightthickness=1,
                                highlightbackground='#444')
        self.canvas.grid(row=0, column=0, padx=(10,5), pady=10)

        # 사이드 패널
        side = tk.Frame(root, bg='#1a1a2e', width=SIDE_W)
        side.grid(row=0, column=1, sticky='n', padx=(5,10), pady=10)

        def lbl(text, size=12, bold=False, color='#cccccc'):
            font = ('Courier', size, 'bold' if bold else 'normal')
            return tk.Label(side, text=text, font=font,
                            bg='#1a1a2e', fg=color)

        lbl('TETRIS', 20, True, '#00FFFF').pack(pady=(0,15))

        lbl('SCORE', 10, True, '#888').pack()
        self.score_var = tk.StringVar(value='0')
        lbl_score = tk.Label(side, textvariable=self.score_var,
                             font=('Courier',16,'bold'), bg='#1a1a2e', fg='white')
        lbl_score.pack(pady=(0,10))

        lbl('LEVEL', 10, True, '#888').pack()
        self.level_var = tk.StringVar(value='1')
        tk.Label(side, textvariable=self.level_var,
                 font=('Courier',14,'bold'), bg='#1a1a2e', fg='#FFFF00').pack(pady=(0,10))

        lbl('LINES', 10, True, '#888').pack()
        self.lines_var = tk.StringVar(value='0')
        tk.Label(side, textvariable=self.lines_var,
                 font=('Courier',14,'bold'), bg='#1a1a2e', fg='#AAFFAA').pack(pady=(0,20))

        lbl('NEXT', 10, True, '#888').pack()
        self.next_canvas = tk.Canvas(side, width=120, height=80,
                                     bg='#0f0f23', highlightthickness=1,
                                     highlightbackground='#444')
        self.next_canvas.pack(pady=(0,20))

        lbl('─── 조작법 ───', 9, color='#555').pack()
        controls = [
            ('←→',  '좌우 이동'),
            ('↑',   '회전'),
            ('↓',   '빠른 낙하'),
            ('Space','즉시 낙하'),
            ('P',   '일시정지'),
            ('R',   '재시작'),
        ]
        for key, desc in controls:
            row = tk.Frame(side, bg='#1a1a2e')
            row.pack(fill='x', padx=5)
            tk.Label(row, text=f'{key:6}', font=('Courier',9,'bold'),
                     bg='#1a1a2e', fg='#00FFFF').pack(side='left')
            tk.Label(row, text=desc, font=('Courier',9),
                     bg='#1a1a2e', fg='#888').pack(side='left')

        # 키 바인딩
        root.bind('<Left>',  lambda e: self.key_move(-1))
        root.bind('<Right>', lambda e: self.key_move(1))
        root.bind('<Up>',    lambda e: self.key_rotate())
        root.bind('<Down>',  lambda e: self.key_down())
        root.bind('<space>', lambda e: self.key_space())
        root.bind('<p>',     lambda e: self.toggle_pause())
        root.bind('<P>',     lambda e: self.toggle_pause())
        root.bind('<r>',     lambda e: self.restart())
        root.bind('<R>',     lambda e: self.restart())

        self.game = Tetris()
        self._after_id = None
        self.loop()

    # ── 키 핸들러 ──
    def key_move(self, dx):
        if not self.game.game_over and not self.game.paused:
            self.game.move(dx); self.draw()

    def key_rotate(self):
        if not self.game.game_over and not self.game.paused:
            self.game.rotate(); self.draw()

    def key_down(self):
        if not self.game.game_over and not self.game.paused:
            self.game.drop(); self.draw()

    def key_space(self):
        if not self.game.game_over and not self.game.paused:
            self.game.hard_drop(); self.draw()
            self.reschedule()

    def toggle_pause(self):
        if self.game.game_over:
            return
        self.game.paused = not self.game.paused
        if not self.game.paused:
            self.loop()
        self.draw()

    def restart(self):
        if self._after_id:
            self.root.after_cancel(self._after_id)
        self.game = Tetris()
        self.loop()

    # ── 게임 루프 ──
    def loop(self):
        if not self.game.game_over and not self.game.paused:
            self.game.drop()
            self.draw()
            interval = max(100, FPS_INIT - (self.game.level - 1) * 40)
            self._after_id = self.root.after(interval, self.loop)

    def reschedule(self):
        if self._after_id:
            self.root.after_cancel(self._after_id)
        self.loop()

    # ── 그리기 ──
    def draw(self):
        c = self.canvas
        c.delete('all')

        # 격자
        for x in range(COLS):
            for y in range(ROWS):
                c.create_rectangle(x*CELL, y*CELL,
                                   (x+1)*CELL-1, (y+1)*CELL-1,
                                   fill='#1a1a2e', outline='#222')

        # 고정 블록
        for y in range(ROWS):
            for x in range(COLS):
                t = self.game.board[y][x]
                if t:
                    self._draw_cell(c, x, y, COLORS[t])

        if not self.game.game_over:
            # 고스트
            gy = self.game.ghost_y()
            for x,y in self.game.cells(self.game.px, gy, self.game.prot):
                if y >= 0:
                    self._draw_cell(c, x, y, '#333355', ghost=True)

            # 현재 피스
            for x,y in self.game.cells(self.game.px, self.game.py, self.game.prot):
                if y >= 0:
                    self._draw_cell(c, x, y, COLORS[self.game.ptype])

        # 오버레이
        if self.game.game_over:
            c.create_rectangle(0, HEIGHT//2-50, WIDTH, HEIGHT//2+50,
                                fill='#000000aa', outline='')
            c.create_text(WIDTH//2, HEIGHT//2-15, text='GAME OVER',
                          font=('Courier',22,'bold'), fill='#FF4444')
            c.create_text(WIDTH//2, HEIGHT//2+18, text='R  키로 재시작',
                          font=('Courier',12), fill='#cccccc')
        elif self.game.paused:
            c.create_rectangle(0, HEIGHT//2-30, WIDTH, HEIGHT//2+30,
                                fill='#000000bb', outline='')
            c.create_text(WIDTH//2, HEIGHT//2, text='일  시  정  지',
                          font=('Courier',16,'bold'), fill='#FFFF00')

        # 사이드 업데이트
        self.score_var.set(str(self.game.score))
        self.level_var.set(str(self.game.level))
        self.lines_var.set(str(self.game.lines))
        self._draw_next()

    def _draw_cell(self, canvas, gx, gy, color, ghost=False):
        x1, y1 = gx*CELL+1, gy*CELL+1
        x2, y2 = x1+CELL-3, y1+CELL-3
        if ghost:
            canvas.create_rectangle(x1, y1, x2, y2,
                                    outline=color, fill='', width=1)
        else:
            canvas.create_rectangle(x1, y1, x2, y2, fill=color, outline='')
            # 하이라이트
            canvas.create_line(x1, y1, x2, y1, fill='white', width=1)
            canvas.create_line(x1, y1, x1, y2, fill='white', width=1)

    def _draw_next(self):
        nc = self.next_canvas
        nc.delete('all')
        t = self.game.next_type
        cells = SHAPES[t][0]
        xs = [dx for dx,dy in cells]
        ys = [dy for dx,dy in cells]
        ox = (4 - (max(xs)-min(xs)+1)) // 2 - min(xs)
        oy = (3 - (max(ys)-min(ys)+1)) // 2 - min(ys)
        S = 22
        for dx,dy in cells:
            x1 = (dx+ox)*S + 10
            y1 = (dy+oy)*S + 10
            nc.create_rectangle(x1, y1, x1+S-2, y1+S-2,
                                 fill=COLORS[t], outline='')
            nc.create_line(x1,y1, x1+S-2,y1, fill='white', width=1)
            nc.create_line(x1,y1, x1,y1+S-2, fill='white', width=1)


if __name__ == '__main__':
    root = tk.Tk()
    App(root)
    root.mainloop()
