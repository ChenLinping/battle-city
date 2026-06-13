#!/usr/bin/env python3
"""
坦克大战 (Battle City / Tank 1990)
经典 NES/小霸王 坦克大战高还原度复刻
支持双人游戏：
  P1: WASD 移动, 空格射击
  P2: 方向键移动, 鼠标左键射击
"""

import pygame
import random
import sys
import os
import math

# ═══════════════════════════════════════════════════════════════
# 常量定义
# ═══════════════════════════════════════════════════════════════
CELL = 32                     # 每个地图格子像素数
COLS, ROWS = 26, 26           # 地图格子数
PLAY_W = CELL * COLS          # 游戏区域宽度 832
PLAY_H = CELL * ROWS          # 游戏区域高度 832
SIDEBAR = 160                 # 右侧信息栏宽度
WIN_W = PLAY_W + SIDEBAR     # 窗口总宽度
WIN_H = PLAY_H               # 窗口总高度
TANK_SZ = CELL * 2            # 坦克尺寸 (2x2 格子 = 64px)
BULLET_SZ = 8                 # 子弹尺寸
FPS = 60

# 方向常量
UP, RIGHT, DOWN, LEFT = 0, 1, 2, 3
DX = [0, 1, 0, -1]
DY = [-1, 0, 1, 0]

# 地图元素
EMPTY = 0
BRICK = 1
STEEL = 2
WATER = 3
FOREST = 4
ICE = 5
EAGLE = 6

# 游戏状态
ST_MENU = 0
ST_INTRO = 1
ST_PLAY = 2
ST_OVER = 3
ST_CLEAR = 4

# 敌人类型
EN_BASIC = 0
EN_FAST = 1
EN_POWER = 2
EN_ARMOR = 3

# 道具类型
PW_STAR = 0
PW_HELMET = 1
PW_CLOCK = 2
PW_GRENADE = 3
PW_SHOVEL = 4
PW_TANK = 5

# ═══════════════════════════════════════════════════════════════
# 颜色定义 (NES 风格)
# ═══════════════════════════════════════════════════════════════
BLACK = (0, 0, 0)
DARK_BG = (16, 16, 16)
GRAY_D = (64, 64, 64)
GRAY = (128, 128, 128)
GRAY_L = (192, 192, 192)
WHITE = (255, 255, 255)
RED = (200, 0, 0)
RED_L = (255, 60, 60)
RED_D = (140, 0, 0)

# 砖墙
BRICK_C = (168, 80, 0)
BRICK_D = (120, 56, 0)
BRICK_L = (200, 120, 40)

# 钢墙
STEEL_C = (192, 192, 192)
STEEL_D = (128, 128, 128)
STEEL_L = (240, 240, 240)

# 水
WATER_C = (0, 88, 248)
WATER_L = (60, 140, 255)

# 树林
FOREST_C = (0, 128, 0)
FOREST_L = (0, 180, 0)
FOREST_D = (0, 80, 0)

# 冰
ICE_C = (168, 200, 224)
ICE_L = (220, 240, 255)

# 坦克颜色方案 [body, highlight, dark, outline]
C_P1 = [(216, 208, 0), (255, 248, 60), (160, 152, 0), (80, 76, 0)]
C_P2 = [(0, 184, 0), (60, 232, 60), (0, 128, 0), (0, 72, 0)]
C_EB = [(192, 192, 192), (240, 240, 240), (128, 128, 128), (64, 64, 64)]
C_EF = [(192, 192, 192), (240, 240, 240), (128, 128, 128), (64, 64, 64)]
C_EP = [(192, 192, 192), (240, 240, 240), (128, 128, 128), (64, 64, 64)]
C_EA = [(192, 192, 192), (240, 240, 240), (128, 128, 128), (64, 64, 64)]

# 闪烁(道具坦克)红色版
C_RED = [(200, 0, 0), (255, 80, 80), (140, 0, 0), (80, 0, 0)]

# 升级后玩家坦克
C_P1S = [(216, 208, 0), (255, 248, 60), (160, 152, 0), (80, 76, 0)]
C_P2S = [(0, 184, 0), (60, 232, 60), (0, 128, 0), (0, 72, 0)]


# ═══════════════════════════════════════════════════════════════
# 精灵数据 (16x16 像素画, 放大到 64x64)
# ═══════════════════════════════════════════════════════════════
# 0=透明 1=轮廓 2=主色 3=亮色 4=暗色

_T = """
0000000220000000
0000000220000000
0000000220000000
0232000220002320
0232022222202320
0232023223202320
0232023223202320
0232023223202320
0232023223202320
0232022222202320
0232222442222320
0232224224222320
0232224224222320
0230022222200320
0230000000000320
0000000000000000
""".strip().split('\n')

SPRITE_UP = [[int(c) for c in row] for row in _T]

def _rotate_sprite(sp):
    """顺时针旋转90度"""
    n = len(sp)
    return [[sp[n-1-j][i] for j in range(n)] for i in range(n)]

SPRITE_RIGHT = _rotate_sprite(SPRITE_UP)
SPRITE_DOWN = _rotate_sprite(SPRITE_RIGHT)
SPRITE_LEFT = _rotate_sprite(SPRITE_DOWN)
SPRITES = [SPRITE_UP, SPRITE_RIGHT, SPRITE_DOWN, SPRITE_LEFT]

# 子弹精灵 (4x4)
BULLET_DATA = [
    [0,1,1,0],
    [1,2,2,1],
    [1,2,2,1],
    [0,1,1,0],
]

# 爆炸帧 (16x16)
_EX1 = """
0000000000000000
0000000000000000
0000000200000000
0000002320000000
0000023432000000
0000234320000000
0002343210000020
0023432100000232
0002343210000020
0000234320000000
0000023432000000
0000002320000000
0000000200000000
0000000000000000
0000000000000000
0000000000000000
""".strip().split('\n')

_EX2 = """
0000002000000000
0000023200000020
0000234320000232
0002343210002320
0023432100232100
0234321002321000
0023432123432100
2343210234321002
0023432123432100
0234321002321000
0023432100232100
0002343210002320
0000234320000232
0000023200000020
0000002000000000
0000000000000000
""".strip().split('\n')

EXPL_DATA = [
    [[int(c) for c in row] for row in _EX1],
    [[int(c) for c in row] for row in _EX2],
]

# 老鹰精灵 (16x16)
_EAGLE = """
0000000000000000
0001100000011000
0011110000111100
0112211001122110
0122221112222210
0122322222232210
0122332222332210
0122322222232210
0122221112222210
0112211001122110
0011110000111100
0001100000011000
0000000000000000
0000000000000000
0000000000000000
0000000000000000
""".strip().split('\n')
EAGLE_DATA = [[int(c) for c in row] for row in _EAGLE]

# 死亡老鹰
_EAGLE_DEAD = """
0000000000000000
0001100000011000
0010010000100100
0100001001000010
0000000100000000
0100000000000010
0000100000010000
0100000100000010
0000000000000000
0100100000010010
0010010000100100
0001100000011000
0000000000000000
0000000000000000
0000000000000000
0000000000000000
""".strip().split('\n')
EAGLE_DEAD_DATA = [[int(c) for c in row] for row in _EAGLE_DEAD]

# 道具图标 (16x16)
_PW_STAR = """
0000000200000000
0000002320000000
0000023432000000
0234323432343200
0023434343432000
0002343434320000
0000234343200000
0000234343200000
0002340034320000
0023400003432000
0023000000332000
0200000000002000
0000000000000000
0000000000000000
0000000000000000
0000000000000000
""".strip().split('\n')

# 关卡地图数据 (26x26)
# . = 空, B = 砖, S = 钢, W = 水, F = 树林, I = 冰, E = 老鹰
LEVELS = [
    # ── STAGE 1 ──
    [
        "..........................",
        "..........................",
        "..BB..BB..BB..BB..BB..BB..",
        "..BB..BB..BB..BB..BB..BB..",
        "..BB..BB..BB..BB..BB..BB..",
        "..BB..BB..BB..BB..BB..BB..",
        "..BB..BB..BBSSBB..BB..BB..",
        "..BB..BB..BBSSBB..BB..BB..",
        "..BB..BB..BB..BB..BB..BB..",
        "..BB..BB..BB..BB..BB..BB..",
        "..BB..BB........BB..BB....",
        "..BB..BB........BB..BB....",
        "........BB..BB............",
        "........BB..BB............",
        "..BB..BB..BB..BB..BB..BB..",
        "..BB..BB..BB..BB..BB..BB..",
        "..BB..BB..BB..BB..BB..BB..",
        "..BB..BB..BB..BB..BB..BB..",
        "..BB..BB..BB..BB..BB..BB..",
        "..BB..BB..BB..BB..BB..BB..",
        "..BB..BB..BB..BB..BB..BB..",
        "..BB..BB..BB..BB..BB..BB..",
        "...........BBBB...........",
        "...........BBBB...........",
        "...........BEEB...........",
        "...........BEEB...........",
    ],
    # ── STAGE 2 ──
    [
        "..........................",
        "..........................",
        "..BB..BB..SS..BB..BB..BB..",
        "..BB..BB..SS..BB..BB..BB..",
        "..BB..BB..SS..BB..BB..BB..",
        "..BB..BB......BB..BB..BB..",
        "..BB..BB..BB..BB..BB..BB..",
        "..BB..BB..BB..BB..BB..BB..",
        "......BB..BB..BB..BB......",
        "......BB..BB..BB..BB......",
        "..SS..BB........BB..SS....",
        "..SS..BB........BB..SS....",
        "..BB......BB..BB......BB..",
        "..BB......BB..BB......BB..",
        "..BB..BB..BB..BB..BB..BB..",
        "..BB..BB..BB..BB..BB..BB..",
        "......BB..SSSS..BB........",
        "......BB..SSSS..BB........",
        "..BB..BB........BB..BB....",
        "..BB..BB........BB..BB....",
        "..BB..BB..BB..BB..BB..BB..",
        "..BB..BB..BB..BB..BB..BB..",
        "...........BBBB...........",
        "...........BBBB...........",
        "...........BEEB...........",
        "...........BEEB...........",
    ],
    # ── STAGE 3 ──
    [
        "..........................",
        "..........................",
        "..BB..SS..BB..BB..SS..BB..",
        "..BB..SS..BB..BB..SS..BB..",
        "..BB..SS..BB..BB..SS..BB..",
        "..BB......BB..BB......BB..",
        "..BB..BBWWBB..BBWWBB..BB..",
        "..BB..BBWWBB..BBWWBB..BB..",
        "..BB..BB..BB..BB..BB..BB..",
        "..BB..BB..BB..BB..BB..BB..",
        "......BB..FFFF..BB........",
        "......BB..FFFF..BB........",
        "..SS......FFFF......SS....",
        "..SS......FFFF......SS....",
        "..BB..BB..FFFF..BB..BB....",
        "..BB..BB..FFFF..BB..BB....",
        "..BB..BBSSBB..BBSSBB..BB..",
        "..BB..BBSSBB..BBSSBB..BB..",
        "..BB..BB..BB..BB..BB..BB..",
        "..BB..BB..BB..BB..BB..BB..",
        "..BB..BB..BB..BB..BB..BB..",
        "..BB..BB..BB..BB..BB..BB..",
        "...........BBBB...........",
        "...........BBBB...........",
        "...........BEEB...........",
        "...........BEEB...........",
    ],
]


# ═══════════════════════════════════════════════════════════════
# 辅助函数
# ═══════════════════════════════════════════════════════════════

def make_sprite(data, colors, scale=4):
    """从像素数据创建精灵 Surface"""
    h = len(data)
    w = len(data[0]) if h > 0 else 0
    surf = pygame.Surface((w * scale, h * scale), pygame.SRCALPHA)
    surf.fill((0, 0, 0, 0))
    for y, row in enumerate(data):
        for x, v in enumerate(row):
            if v == 0:
                continue
            if v == 1:
                c = colors[3] if len(colors) > 3 else (0, 0, 0)
            elif v == 2:
                c = colors[0]
            elif v == 3:
                c = colors[1]
            elif v == 4:
                c = colors[2] if len(colors) > 2 else colors[0]
            else:
                c = colors[0]
            pygame.draw.rect(surf, c, (x*scale, y*scale, scale, scale))
    return surf


def make_tank_surfaces(colors):
    """为4个方向创建坦克精灵"""
    return [make_sprite(SPRITES[d], colors) for d in range(4)]


def make_expl_surfaces():
    """创建爆炸动画帧"""
    colors = [(255, 120, 0), (255, 220, 60), (255, 60, 0), (200, 0, 0)]
    frames = []
    for data in EXPL_DATA:
        frames.append(make_sprite(data, colors, 4))
    return frames


def make_eagle_surface(alive=True):
    """创建老鹰精灵"""
    if alive:
        colors = [(200, 0, 0), (255, 80, 80), (140, 0, 0), (80, 0, 0)]
    else:
        colors = [(100, 100, 100), (160, 160, 160), (60, 60, 60), (40, 40, 40)]
    data = EAGLE_DATA if alive else EAGLE_DEAD_DATA
    return make_sprite(data, colors, 4)


# ═══════════════════════════════════════════════════════════════
# 音效管理
# ═══════════════════════════════════════════════════════════════

class SoundManager:
    """简单音效合成(无需外部音频文件)"""
    def __init__(self):
        self.enabled = True
        try:
            pygame.mixer.init(22050, -16, 1, 512)
        except Exception:
            self.enabled = False
            return
        self.sounds = {}
        self._gen_sounds()

    def _make_sound(self, freq, dur, vol=0.3, wave='square'):
        """合成简单音效"""
        sr = 22050
        n = int(sr * dur)
        buf = bytearray(n * 2)
        import struct
        for i in range(n):
            t = i / sr
            env = max(0, 1 - t / dur)
            if wave == 'square':
                val = 1.0 if math.sin(2 * math.pi * freq * t) > 0 else -1.0
            elif wave == 'noise':
                val = random.uniform(-1, 1)
            elif wave == 'sine':
                val = math.sin(2 * math.pi * freq * t)
            else:
                val = math.sin(2 * math.pi * freq * t)
            # freq sweep
            if wave == 'sweep':
                f = freq * (1 - t/dur) + freq*0.5 * (t/dur)
                val = math.sin(2 * math.pi * f * t)
            s = int(val * env * vol * 32767)
            s = max(-32768, min(32767, s))
            struct.pack_into('<h', buf, i * 2, s)
        snd = pygame.mixer.Sound(bytes(buf))
        return snd

    def _gen_sounds(self):
        try:
            self.sounds['shoot'] = self._make_sound(800, 0.08, 0.2, 'square')
            self.sounds['hit'] = self._make_sound(200, 0.15, 0.25, 'noise')
            self.sounds['explode'] = self._make_sound(100, 0.3, 0.3, 'noise')
            self.sounds['powerup'] = self._make_sound(600, 0.3, 0.2, 'sweep')
            self.sounds['gameover'] = self._make_sound(200, 0.8, 0.3, 'sine')
            self.sounds['start'] = self._make_sound(440, 0.5, 0.2, 'sweep')
        except Exception:
            pass

    def play(self, name):
        if self.enabled and name in self.sounds:
            try:
                self.sounds[name].play()
            except Exception:
                pass


# ═══════════════════════════════════════════════════════════════
# 游戏地图
# ═══════════════════════════════════════════════════════════════

class GameMap:
    def __init__(self, level_idx=0):
        self.grid = [[EMPTY]*COLS for _ in range(ROWS)]
        self.eagle_alive = True
        self.eagle_x = 12
        self.eagle_y = 24
        self._load_level(level_idx)
        self._build_surfaces()

    def _load_level(self, idx):
        idx = idx % len(LEVELS)
        data = LEVELS[idx]
        char_map = {
            '.': EMPTY, 'B': BRICK, 'S': STEEL,
            'W': WATER, 'F': FOREST, 'I': ICE, 'E': EAGLE
        }
        for r in range(min(ROWS, len(data))):
            for c in range(min(COLS, len(data[r]))):
                ch = data[r][c]
                self.grid[r][c] = char_map.get(ch, EMPTY)
        # 从地图数据自动检测老鹰位置 (取E格子的左上角)
        min_ec, min_er = COLS, ROWS
        found = False
        for r in range(ROWS):
            for c in range(COLS):
                if self.grid[r][c] == EAGLE:
                    min_ec = min(min_ec, c)
                    min_er = min(min_er, r)
                    found = True
        if found:
            self.eagle_x = min_ec
            self.eagle_y = min_er

    def _build_surfaces(self):
        """预渲染地图非森林层"""
        self.bg_surf = pygame.Surface((PLAY_W, PLAY_H))
        self.bg_surf.fill(BLACK)
        self.forest_surf = pygame.Surface((PLAY_W, PLAY_H), pygame.SRCALPHA)
        self.forest_surf.fill((0, 0, 0, 0))
        self._render_map()

    def _render_map(self):
        for r in range(ROWS):
            for c in range(COLS):
                t = self.grid[r][c]
                x, y = c * CELL, r * CELL
                if t == BRICK:
                    self._draw_brick(self.bg_surf, x, y)
                elif t == STEEL:
                    self._draw_steel(self.bg_surf, x, y)
                elif t == WATER:
                    self._draw_water(self.bg_surf, x, y)
                elif t == ICE:
                    self._draw_ice(self.bg_surf, x, y)
                elif t == FOREST:
                    self._draw_forest(self.forest_surf, x, y)
                elif t == EAGLE:
                    pass  # 老鹰单独绘制

    def _draw_brick(self, surf, x, y):
        """绘制砖墙 (带有砖缝纹理)"""
        surf.fill(BRICK_C, (x, y, CELL, CELL))
        # 水平砖缝
        for i in range(0, CELL, 8):
            pygame.draw.line(surf, BRICK_D, (x, y+i), (x+CELL-1, y+i))
        # 垂直砖缝 (交错)
        for i in range(0, CELL, 8):
            offset = 0 if (i // 8) % 2 == 0 else 8
            for j in range(offset, CELL, 16):
                pygame.draw.line(surf, BRICK_D, (x+j, y+i), (x+j, y+i+7))

    def _draw_steel(self, surf, x, y):
        """绘制钢墙"""
        surf.fill(STEEL_C, (x, y, CELL, CELL))
        pygame.draw.rect(surf, STEEL_L, (x+1, y+1, CELL-2, 2))
        pygame.draw.rect(surf, STEEL_L, (x+1, y+1, 2, CELL-2))
        pygame.draw.rect(surf, STEEL_D, (x+1, y+CELL-3, CELL-2, 2))
        pygame.draw.rect(surf, STEEL_D, (x+CELL-3, y+1, 2, CELL-2))

    def _draw_water(self, surf, x, y):
        """绘制水面"""
        surf.fill(WATER_C, (x, y, CELL, CELL))
        for i in range(0, CELL, 6):
            yy = y + i
            for j in range(0, CELL, 4):
                xx = x + j + (3 if (i//6) % 2 else 0)
                pygame.draw.line(surf, WATER_L, (xx, yy), (xx+2, yy))

    def _draw_ice(self, surf, x, y):
        """绘制冰面"""
        surf.fill(ICE_C, (x, y, CELL, CELL))
        for i in range(0, CELL, 8):
            pygame.draw.line(surf, ICE_L, (x+i, y), (x+i+4, y+CELL), 1)

    def _draw_forest(self, surf, x, y):
        """绘制树林 (覆盖在坦克上层)"""
        surf.fill(FOREST_C, (x, y, CELL, CELL))
        for i in range(0, CELL, 8):
            for j in range(0, CELL, 8):
                if (i + j) % 16 == 0:
                    pygame.draw.circle(surf, FOREST_L, (x+j+4, y+i+4), 3)
                else:
                    pygame.draw.circle(surf, FOREST_D, (x+j+4, y+i+4), 2)

    def destroy_cell(self, r, c):
        """销毁一个格子(砖墙变空)"""
        if 0 <= r < ROWS and 0 <= c < COLS:
            if self.grid[r][c] == BRICK:
                self.grid[r][c] = EMPTY
                return True
            elif self.grid[r][c] == STEEL:
                return True  # 子弹碰到钢墙但不摧毁
            elif self.grid[r][c] == EAGLE:
                self.eagle_alive = False
                self.grid[r][c] = EMPTY
                return True
        return False

    def fortify_eagle(self):
        """用钢墙保护老鹰 - 完整包围"""
        ex, ey = self.eagle_x, self.eagle_y
        positions = [
            # 外层顶部
            (ey - 2, ex - 1), (ey - 2, ex), (ey - 2, ex + 1), (ey - 2, ex + 2),
            # 内层顶部
            (ey - 1, ex - 1), (ey - 1, ex), (ey - 1, ex + 1), (ey - 1, ex + 2),
            # 左右两侧
            (ey, ex - 1), (ey + 1, ex - 1),
            (ey, ex + 2), (ey + 1, ex + 2),
            # 底部
            (ey + 2, ex - 1), (ey + 2, ex), (ey + 2, ex + 1), (ey + 2, ex + 2),
        ]
        for r, c in positions:
            if 0 <= r < ROWS and 0 <= c < COLS:
                if self.grid[r][c] != EAGLE:
                    self.grid[r][c] = STEEL
        self._build_surfaces()

    def restore_eagle_bricks(self):
        """恢复老鹰周围的砖墙"""
        ex, ey = self.eagle_x, self.eagle_y
        positions = [
            (ey - 2, ex - 1), (ey - 2, ex), (ey - 2, ex + 1), (ey - 2, ex + 2),
            (ey - 1, ex - 1), (ey - 1, ex), (ey - 1, ex + 1), (ey - 1, ex + 2),
            (ey, ex - 1), (ey + 1, ex - 1),
            (ey, ex + 2), (ey + 1, ex + 2),
            (ey + 2, ex - 1), (ey + 2, ex), (ey + 2, ex + 1), (ey + 2, ex + 2),
        ]
        for r, c in positions:
            if 0 <= r < ROWS and 0 <= c < COLS:
                if self.grid[r][c] != EAGLE:
                    self.grid[r][c] = BRICK
        self._build_surfaces()

    def draw(self, screen, offset_x=0, offset_y=0):
        """绘制地图(不含森林)"""
        screen.blit(self.bg_surf, (offset_x, offset_y))

    def draw_forest(self, screen, offset_x=0, offset_y=0):
        """绘制森林层(覆盖在坦克上面)"""
        screen.blit(self.forest_surf, (offset_x, offset_y))

    def draw_eagle(self, screen, offset_x=0, offset_y=0):
        """绘制老鹰"""
        ex = self.eagle_x * CELL + offset_x
        ey = self.eagle_y * CELL + offset_y
        eagle_surf = make_eagle_surface(self.eagle_alive)
        screen.blit(eagle_surf, (ex, ey))


# ═══════════════════════════════════════════════════════════════
# 子弹
# ═══════════════════════════════════════════════════════════════

class Bullet:
    def __init__(self, x, y, direction, speed, owner, power=1):
        self.x = x
        self.y = y
        self.dir = direction
        self.speed = speed
        self.owner = owner      # 'p1', 'p2', or 'enemy'
        self.power = power      # 1=普通, 2=可破钢墙
        self.alive = True
        self.rect = pygame.Rect(x, y, BULLET_SZ, BULLET_SZ)

    def update(self):
        self.x += DX[self.dir] * self.speed
        self.y += DY[self.dir] * self.speed
        self.rect.x = int(self.x)
        self.rect.y = int(self.y)

    def draw(self, screen, ox=0, oy=0):
        colors = [(255, 255, 255), (255, 200, 100), (200, 200, 200), (128, 128, 128)]
        s = make_sprite(BULLET_DATA, colors, 2)
        screen.blit(s, (int(self.x) + ox, int(self.y) + oy))


# ═══════════════════════════════════════════════════════════════
# 爆炸动画
# ═══════════════════════════════════════════════════════════════

class Explosion:
    def __init__(self, x, y, big=False):
        self.x = x
        self.y = y
        self.big = big
        self.frame = 0
        self.timer = 0
        self.alive = True
        self.max_frame = 12 if big else 8

    def update(self):
        self.timer += 1
        if self.timer % 2 == 0:
            self.frame += 1
        if self.frame >= self.max_frame:
            self.alive = False

    def draw(self, screen, ox=0, oy=0):
        idx = min(self.frame // 4, len(EXPL_DATA) - 1)
        colors = [(255, 120, 0), (255, 220, 60), (255, 60, 0), (200, 0, 0)]
        s = make_sprite(EXPL_DATA[idx], colors, 4)
        sz = TANK_SZ if self.big else TANK_SZ // 2
        s = pygame.transform.scale(s, (sz, sz))
        cx = self.x - sz // 2 + ox
        cy = self.y - sz // 2 + oy
        screen.blit(s, (cx, cy))


# ═══════════════════════════════════════════════════════════════
# 坦克基类
# ═══════════════════════════════════════════════════════════════

class Tank:
    def __init__(self, x, y, direction, speed, tank_type='basic'):
        self.x = float(x)
        self.y = float(y)
        self.dir = direction
        self.speed = speed
        self.alive = True
        self.tank_type = tank_type
        self.hp = 1
        self.shoot_cooldown = 0
        self.shoot_delay = 20
        self.max_bullets = 1
        self.bullets_alive = 0
        self.shield = 0          # 护盾帧数
        self.moving = False
        self.anim_frame = 0
        self.spawn_timer = 60    # 出生保护动画
        self.rect = pygame.Rect(int(self.x), int(self.y), TANK_SZ, TANK_SZ)

    def update_rect(self):
        self.rect.x = int(self.x)
        self.rect.y = int(self.y)

    def cells_occupied(self):
        """返回坦克占据的格子坐标列表"""
        c1 = int(self.x) // CELL
        r1 = int(self.y) // CELL
        c2 = min(COLS - 1, (int(self.x) + TANK_SZ - 1) // CELL)
        r2 = min(ROWS - 1, (int(self.y) + TANK_SZ - 1) // CELL)
        cells = []
        for r in range(max(0, r1), min(ROWS, r2 + 1)):
            for c in range(max(0, c1), min(COLS, c2 + 1)):
                cells.append((r, c))
        return cells

    def snap_to_grid(self):
        """对齐到格子"""
        if self.dir in (UP, DOWN):
            self.x = round(self.x / CELL) * CELL
        else:
            self.y = round(self.y / CELL) * CELL

    def _is_position_clear(self, px, py, game_map, tanks):
        """检查某个位置是否合法(无碰撞)"""
        if px < 0 or px + TANK_SZ > PLAY_W:
            return False
        if py < 0 or py + TANK_SZ > PLAY_H:
            return False
        c1 = int(px) // CELL
        r1 = int(py) // CELL
        c2 = (int(px) + TANK_SZ - 1) // CELL
        r2 = (int(py) + TANK_SZ - 1) // CELL
        for r in range(max(0, r1), min(ROWS, r2 + 1)):
            for c in range(max(0, c1), min(COLS, c2 + 1)):
                t = game_map.grid[r][c]
                if t in (BRICK, STEEL, WATER, EAGLE):
                    return False
        if tanks:
            test_rect = pygame.Rect(int(px), int(py), TANK_SZ, TANK_SZ)
            for tank in tanks:
                if tank is self or not tank.alive:
                    continue
                if test_rect.colliderect(tank.rect):
                    return False
        return True

    def try_move(self, direction, game_map, tanks):
        """尝试移动，返回是否成功"""
        # 如果转向，先对齐垂直轴(带碰撞检查)
        if direction != self.dir:
            old_x, old_y = self.x, self.y
            self.dir = direction
            self.snap_to_grid()
            # 如果对齐后位置不合法，恢复原位(但保留方向变更)
            if not self._is_position_clear(self.x, self.y, game_map, tanks):
                self.x, self.y = old_x, old_y

        self.moving = True
        nx = self.x + DX[direction] * self.speed
        ny = self.y + DY[direction] * self.speed

        # 边界检查
        if nx < 0 or nx + TANK_SZ > PLAY_W:
            return False
        if ny < 0 or ny + TANK_SZ > PLAY_H:
            return False

        # 地图碰撞
        c1 = int(nx) // CELL
        r1 = int(ny) // CELL
        c2 = (int(nx) + TANK_SZ - 1) // CELL
        r2 = (int(ny) + TANK_SZ - 1) // CELL

        for r in range(max(0, r1), min(ROWS, r2 + 1)):
            for c in range(max(0, c1), min(COLS, c2 + 1)):
                t = game_map.grid[r][c]
                if t in (BRICK, STEEL, WATER, EAGLE):
                    return False

        # 与其他坦克碰撞
        test_rect = pygame.Rect(int(nx), int(ny), TANK_SZ, TANK_SZ)
        for tank in tanks:
            if tank is self or not tank.alive:
                continue
            if test_rect.colliderect(tank.rect):
                return False

        self.x = nx
        self.y = ny
        self.update_rect()
        return True

    def shoot(self):
        """发射子弹，返回Bullet对象或None"""
        if self.shoot_cooldown > 0:
            return None
        if self.bullets_alive >= self.max_bullets:
            return None

        self.shoot_cooldown = self.shoot_delay
        self.bullets_alive += 1

        # 子弹从炮管前端发射
        cx = self.x + TANK_SZ // 2 - BULLET_SZ // 2
        cy = self.y + TANK_SZ // 2 - BULLET_SZ // 2

        bx = cx + DX[self.dir] * (TANK_SZ // 2)
        by = cy + DY[self.dir] * (TANK_SZ // 2)

        bspd = getattr(self, 'bullet_speed', None) or (11 if self.tank_type != 'power' else 13)
        return Bullet(bx, by, self.dir, bspd, self, self.power)

    def update(self):
        if self.shoot_cooldown > 0:
            self.shoot_cooldown -= 1
        if self.shield > 0:
            self.shield -= 1
        if self.spawn_timer > 0:
            self.spawn_timer -= 1
        if self.moving:
            self.anim_frame += 1
        self.moving = False


# ═══════════════════════════════════════════════════════════════
# 玩家坦克
# ═══════════════════════════════════════════════════════════════

class PlayerTank(Tank):
    def __init__(self, x, y, player_num=1):
        super().__init__(x, y, UP, 3, 'player')
        self.player_num = player_num
        self.level = 0          # 升级等级 0-3
        self.lives = 3
        self.score = 0
        self.respawn_x = x
        self.respawn_y = y
        self.power = 1
        self.shoot_delay = 15
        self._apply_level()

    def _apply_level(self):
        if self.level >= 1:
            self.shoot_delay = 10
        if self.level >= 2:
            self.max_bullets = 2
        if self.level >= 3:
            self.power = 2  # 可破钢墙

    def upgrade(self):
        self.level = min(3, self.level + 1)
        self._apply_level()

    def respawn(self):
        self.x = self.respawn_x
        self.y = self.respawn_y
        self.dir = UP
        self.alive = True
        self.level = 0
        self.power = 1
        self.max_bullets = 1
        self.shoot_delay = 15
        self.shield = 180      # 3秒保护
        self.spawn_timer = 60
        self.bullets_alive = 0
        self.update_rect()


# ═══════════════════════════════════════════════════════════════
# 敌方坦克
# ═══════════════════════════════════════════════════════════════

class EnemyTank(Tank):
    def __init__(self, x, y, etype=EN_BASIC, has_item=False):
        self.etype = etype
        self.has_item = has_item
        self.flash_timer = 0
        speed_map = {EN_BASIC: 1.5, EN_FAST: 3, EN_POWER: 2, EN_ARMOR: 1.5}
        hp_map = {EN_BASIC: 1, EN_FAST: 1, EN_POWER: 1, EN_ARMOR: 4}
        spd = speed_map.get(etype, 1.5)
        super().__init__(x, y, DOWN, spd, 'enemy')
        self.hp = hp_map.get(etype, 1)
        self.max_hp = self.hp
        self.ai_timer = 0
        self.ai_change = random.randint(30, 120)
        self.shoot_delay_map = {EN_BASIC: 40, EN_FAST: 30, EN_POWER: 20, EN_ARMOR: 30}
        self.shoot_delay = self.shoot_delay_map.get(etype, 40)
        self.score_value = {EN_BASIC: 100, EN_FAST: 200, EN_POWER: 300, EN_ARMOR: 400}.get(etype, 100)
        self.power = 2 if etype == EN_POWER else 1

    def update_ai(self, game_map, tanks, player_tanks):
        """简单AI"""
        self.ai_timer += 1

        # 随机改变方向
        if self.ai_timer >= self.ai_change or random.random() < 0.005:
            self.ai_timer = 0
            self.ai_change = random.randint(30, 120)

            # 有概率朝玩家方向移动
            if player_tanks and random.random() < 0.4:
                target = random.choice([t for t in player_tanks if t.alive]) if player_tanks else None
                if target:
                    dx = target.x - self.x
                    dy = target.y - self.y
                    if abs(dx) > abs(dy):
                        self.dir = RIGHT if dx > 0 else LEFT
                    else:
                        self.dir = DOWN if dy > 0 else UP
                else:
                    self.dir = random.randint(0, 3)
            else:
                # 偏向向下(朝老鹰)
                weights = [1, 1, 3, 1]
                self.dir = random.choices([UP, RIGHT, DOWN, LEFT], weights=weights, k=1)[0]

        # 尝试移动
        if not self.try_move(self.dir, game_map, tanks):
            # 碰到障碍物换方向
            self.dir = random.randint(0, 3)

        # 射击
        if random.random() < 0.03:
            return self.shoot()
        return None

    def get_colors(self):
        """根据类型和状态返回颜色"""
        if self.has_item and (self.flash_timer // 5) % 2 == 0:
            return C_RED
        color_map = {EN_BASIC: C_EB, EN_FAST: C_EF, EN_POWER: C_EP, EN_ARMOR: C_EA}
        colors = color_map.get(self.etype, C_EB)
        # 装甲坦克根据HP变色
        if self.etype == EN_ARMOR:
            if self.hp <= 1:
                colors = [(0, 180, 0), (60, 230, 60), (0, 120, 0), (0, 60, 0)]
            elif self.hp == 2:
                colors = [(216, 208, 0), (255, 248, 60), (160, 152, 0), (80, 76, 0)]
            elif self.hp == 3:
                colors = [(200, 100, 0), (240, 160, 40), (160, 60, 0), (80, 30, 0)]
        self.flash_timer += 1
        return colors


# ═══════════════════════════════════════════════════════════════
# 道具
# ═══════════════════════════════════════════════════════════════

class PowerUp:
    def __init__(self, ptype=None):
        if ptype is None:
            ptype = random.randint(0, 5)
        self.ptype = ptype
        self.x = random.randint(2, COLS - 4) * CELL
        self.y = random.randint(2, ROWS - 4) * CELL
        self.alive = True
        self.timer = 0
        self.max_time = FPS * 20  # 20秒后消失
        self.rect = pygame.Rect(self.x, self.y, TANK_SZ, TANK_SZ)

    def update(self):
        self.timer += 1
        if self.timer >= self.max_time:
            self.alive = False

    def draw(self, screen, ox=0, oy=0):
        if (self.timer // 10) % 2 == 0:
            return  # 闪烁效果
        x = self.x + ox
        y = self.y + oy
        s = pygame.Surface((TANK_SZ, TANK_SZ), pygame.SRCALPHA)
        s.fill((0, 0, 0, 0))
        # 背景
        pygame.draw.rect(s, (40, 40, 40, 180), (0, 0, TANK_SZ, TANK_SZ))
        # 根据类型画不同图标
        cx, cy = TANK_SZ//2, TANK_SZ//2
        if self.ptype == PW_STAR:
            # 星星 - 黄色
            self._draw_star(s, cx, cy, (255, 220, 0))
        elif self.ptype == PW_HELMET:
            # 头盔 - 蓝色盾牌
            pygame.draw.circle(s, (60, 120, 255), (cx, cy-4), 18)
            pygame.draw.rect(s, (60, 120, 255), (cx-18, cy-4, 36, 18))
            pygame.draw.rect(s, (40, 80, 200), (cx-14, cy+4, 28, 8))
        elif self.ptype == PW_CLOCK:
            # 时钟 - 白色
            pygame.draw.circle(s, WHITE, (cx, cy), 20, 3)
            pygame.draw.line(s, WHITE, (cx, cy), (cx, cy-14), 3)
            pygame.draw.line(s, WHITE, (cx, cy), (cx+10, cy), 3)
        elif self.ptype == PW_GRENADE:
            # 手榴弹 - 红色
            pygame.draw.circle(s, RED, (cx, cy), 18)
            pygame.draw.rect(s, RED_D, (cx-3, cy-24, 6, 8))
        elif self.ptype == PW_SHOVEL:
            # 铲子 - 灰色
            pygame.draw.rect(s, GRAY, (cx-4, cy-20, 8, 28))
            pygame.draw.rect(s, GRAY_L, (cx-14, cy+8, 28, 12))
        elif self.ptype == PW_TANK:
            # 坦克 - 绿色
            pygame.draw.rect(s, (0, 180, 0), (cx-18, cy-10, 36, 20))
            pygame.draw.rect(s, (0, 140, 0), (cx-3, cy-20, 6, 12))
        screen.blit(s, (x, y))

    def _draw_star(self, surf, cx, cy, color):
        import math as m
        pts = []
        for i in range(10):
            angle = m.pi/2 + i * m.pi / 5
            r = 20 if i % 2 == 0 else 10
            pts.append((cx + int(r * m.cos(angle)), cy - int(r * m.sin(angle))))
        pygame.draw.polygon(surf, color, pts)


# ═══════════════════════════════════════════════════════════════
# 出生动画
# ═══════════════════════════════════════════════════════════════

class SpawnEffect:
    def __init__(self, x, y, callback=None):
        self.x = x
        self.y = y
        self.timer = 0
        self.max_time = 60
        self.alive = True
        self.callback = callback

    def update(self):
        self.timer += 1
        if self.timer >= self.max_time:
            self.alive = False
            if self.callback:
                self.callback()

    def draw(self, screen, ox=0, oy=0):
        x = self.x + ox
        y = self.y + oy
        phase = (self.timer // 4) % 4
        sizes = [TANK_SZ, TANK_SZ*3//4, TANK_SZ//2, TANK_SZ*3//4]
        sz = sizes[phase]
        cx = x + TANK_SZ//2
        cy = y + TANK_SZ//2
        colors = [WHITE, (100, 200, 255), (200, 200, 255), WHITE]
        c = colors[phase]
        pygame.draw.rect(screen, c, (cx-sz//2, cy-sz//2, sz, sz), 2)
        pygame.draw.rect(screen, c, (cx-sz//3, cy-sz//3, sz*2//3, sz*2//3), 2)


# ═══════════════════════════════════════════════════════════════
# 主游戏类
# ═══════════════════════════════════════════════════════════════

class Game:
    def __init__(self):
        pygame.init()
        self.screen = pygame.display.set_mode((WIN_W, WIN_H))
        pygame.display.set_caption("坦克大战 - Battle City")
        self.clock = pygame.time.Clock()
        # 查找可用的中文字体
        cn_font = None
        for name in ['simhei', 'microsoftyahei', 'msyh', 'nsimsun', 'simsun']:
            if name in pygame.font.get_fonts():
                cn_font = name
                break
        if cn_font:
            self.font_lg = pygame.font.SysFont(cn_font, 48, bold=True)
            self.font_md = pygame.font.SysFont(cn_font, 28)
            self.font_sm = pygame.font.SysFont(cn_font, 20)
        else:
            self.font_lg = pygame.font.Font(None, 48)
            self.font_md = pygame.font.Font(None, 28)
            self.font_sm = pygame.font.Font(None, 20)
        self.font_en = pygame.font.Font(None, 36)
        self.font_en_sm = pygame.font.Font(None, 24)
        self.sound = SoundManager()

        # 预渲染坦克精灵缓存
        self.tank_cache = {}
        self.expl_surfaces = make_expl_surfaces()

        self.state = ST_MENU
        self.running = True
        self.menu_sel = 0       # 0=1P, 1=2P
        self.two_player = False

        # 游戏对象
        self.game_map = None
        self.p1 = None
        self.p2 = None
        self.enemies = []
        self.bullets = []
        self.explosions = []
        self.powerups = []
        self.spawns = []
        self.all_tanks = []

        # 关卡状态
        self.stage = 1
        self.enemies_left = 20
        self.enemy_queue = []
        self.spawn_points = [(0, 0), (12*CELL, 0), (24*CELL, 0)]
        self.spawn_idx = 0
        self.spawn_timer = 0
        self.max_enemies_on_screen = 4

        # 状态计时器
        self.state_timer = 0
        self.game_over_y = WIN_H  # game over 文字滚动
        self.freeze_timer = 0     # 敌人冻结帧数

        # 统计
        self.enemies_killed = {EN_BASIC: 0, EN_FAST: 0, EN_POWER: 0, EN_ARMOR: 0}

    def _get_tank_surfaces(self, cache_key, colors):
        """获取缓存的坦克精灵"""
        if cache_key not in self.tank_cache:
            self.tank_cache[cache_key] = make_tank_surfaces(colors)
        return self.tank_cache[cache_key]

    # ─── 游戏流程控制 ───────────────────────────────

    def start_game(self, two_player=False):
        self.two_player = two_player
        self.stage = 1
        self.sound.play('start')
        self._init_stage()
        # 单人模式: P1 子弹速度加快, 移动速度 x1.5
        if not two_player and self.p1:
            self.p1.bullet_speed = 20
            self.p1.speed *= 1.5

    def _init_stage(self):
        """初始化关卡"""
        self.state = ST_INTRO
        self.state_timer = 0
        self.game_map = GameMap(self.stage - 1)
        self.bullets = []
        self.explosions = []
        self.powerups = []
        self.spawns = []
        self.enemies = []
        self.freeze_timer = 0
        self.enemies_killed = {EN_BASIC: 0, EN_FAST: 0, EN_POWER: 0, EN_ARMOR: 0}

        # 玩家坦克
        p1x, p1y = 8 * CELL, 24 * CELL
        p2x, p2y = 16 * CELL, 24 * CELL

        if self.p1 is None:
            self.p1 = PlayerTank(p1x, p1y, 1)
            self.p1.shield = 180
        else:
            self.p1.respawn_x, self.p1.respawn_y = p1x, p1y
            self.p1.x, self.p1.y = p1x, p1y
            self.p1.dir = UP
            self.p1.alive = True
            self.p1.shield = 180
            self.p1.spawn_timer = 60
            self.p1.update_rect()

        if self.two_player:
            if self.p2 is None:
                self.p2 = PlayerTank(p2x, p2y, 2)
                self.p2.shield = 180
            else:
                self.p2.respawn_x, self.p2.respawn_y = p2x, p2y
                self.p2.x, self.p2.y = p2x, p2y
                self.p2.dir = UP
                self.p2.alive = True
                self.p2.shield = 180
                self.p2.spawn_timer = 60
                self.p2.update_rect()
        else:
            self.p2 = None

        # 敌方队列
        self.enemies_left = 20
        self.enemy_queue = []
        for i in range(20):
            if i == 3 or i == 10 or i == 17:
                etype = random.choice([EN_BASIC, EN_FAST, EN_POWER, EN_ARMOR])
                self.enemy_queue.append((etype, True))  # 带道具
            else:
                weights = [5, 3, 2, 1]
                etype = random.choices([EN_BASIC, EN_FAST, EN_POWER, EN_ARMOR], weights=weights, k=1)[0]
                self.enemy_queue.append((etype, False))
        self.spawn_idx = 0
        self.spawn_timer = 60

        self._update_tank_list()

    def _update_tank_list(self):
        self.all_tanks = []
        if self.p1 and self.p1.alive:
            self.all_tanks.append(self.p1)
        if self.p2 and self.p2.alive:
            self.all_tanks.append(self.p2)
        for e in self.enemies:
            if e.alive:
                self.all_tanks.append(e)

    # ─── 敌人出生 ────────────────────────────────────

    def _spawn_enemy(self):
        if not self.enemy_queue:
            return
        if len(self.enemies) >= self.max_enemies_on_screen:
            return

        etype, has_item = self.enemy_queue.pop(0)
        sp = self.spawn_points[self.spawn_idx % len(self.spawn_points)]
        self.spawn_idx += 1

        # 检查出生点是否被占
        test_rect = pygame.Rect(sp[0], sp[1], TANK_SZ, TANK_SZ)
        for t in self.all_tanks:
            if t.alive and test_rect.colliderect(t.rect):
                self.enemy_queue.insert(0, (etype, has_item))
                return

        def on_spawn():
            # 出生前再次检查碰撞(防止多个敌人重叠出生)
            for sp_try in [sp] + [self.spawn_points[i] for i in range(len(self.spawn_points))]:
                test = pygame.Rect(sp_try[0], sp_try[1], TANK_SZ, TANK_SZ)
                overlap = False
                for t in self.all_tanks:
                    if t.alive and test.colliderect(t.rect):
                        overlap = True
                        break
                if not overlap:
                    enemy = EnemyTank(sp_try[0], sp_try[1], etype, has_item)
                    self.enemies.append(enemy)
                    self.all_tanks.append(enemy)
                    return
            # 所有出生点都被占，放回队列等下次
            self.enemy_queue.insert(0, (etype, has_item))

        self.spawns.append(SpawnEffect(sp[0], sp[1], on_spawn))

    # ─── 碰撞检测 ────────────────────────────────────

    def _check_bullet_collisions(self):
        for bullet in self.bullets:
            if not bullet.alive:
                continue

            # 出界
            if (bullet.x < 0 or bullet.x + BULLET_SZ > PLAY_W or
                bullet.y < 0 or bullet.y + BULLET_SZ > PLAY_H):
                bullet.alive = False
                bullet.owner.bullets_alive = max(0, bullet.owner.bullets_alive - 1)
                self.explosions.append(Explosion(bullet.x, bullet.y, False))
                continue

            # 碰墙
            c1 = int(bullet.x) // CELL
            r1 = int(bullet.y) // CELL
            c2 = (int(bullet.x) + BULLET_SZ - 1) // CELL
            r2 = (int(bullet.y) + BULLET_SZ - 1) // CELL

            hit_wall = False
            hit_steel = False
            hit_eagle = False

            for r in range(max(0, r1), min(ROWS, r2 + 1)):
                for c in range(max(0, c1), min(COLS, c2 + 1)):
                    t = self.game_map.grid[r][c]
                    if t == BRICK:
                        self.game_map.destroy_cell(r, c)
                        hit_wall = True
                    elif t == STEEL:
                        if bullet.power >= 2 and isinstance(bullet.owner, PlayerTank):
                            self.game_map.grid[r][c] = EMPTY
                            self.game_map._build_surfaces()
                        hit_steel = True
                    elif t == EAGLE:
                        self.game_map.destroy_cell(r, c)
                        hit_eagle = True

            if hit_eagle:
                bullet.alive = False
                bullet.owner.bullets_alive = max(0, bullet.owner.bullets_alive - 1)
                self.game_map.eagle_alive = False
                self.explosions.append(Explosion(
                    self.game_map.eagle_x * CELL + CELL,
                    self.game_map.eagle_y * CELL + CELL, True))
                self.sound.play('explode')
                continue

            if hit_wall or hit_steel:
                bullet.alive = False
                bullet.owner.bullets_alive = max(0, bullet.owner.bullets_alive - 1)
                self.explosions.append(Explosion(bullet.x, bullet.y, False))
                if hit_wall:
                    self.game_map._build_surfaces()
                self.sound.play('hit')
                continue

            # 子弹碰子弹
            for other in self.bullets:
                if other is bullet or not other.alive:
                    continue
                if bullet.rect.colliderect(other.rect):
                    bullet.alive = False
                    other.alive = False
                    bullet.owner.bullets_alive = max(0, bullet.owner.bullets_alive - 1)
                    other.owner.bullets_alive = max(0, other.owner.bullets_alive - 1)
                    break

            if not bullet.alive:
                continue

            # 子弹碰坦克
            if bullet.owner in (self.p1, self.p2) or (hasattr(bullet.owner, 'tank_type') and bullet.owner.tank_type == 'player'):
                # 玩家子弹打敌人
                for enemy in self.enemies:
                    if not enemy.alive:
                        continue
                    if bullet.rect.colliderect(enemy.rect):
                        bullet.alive = False
                        bullet.owner.bullets_alive = max(0, bullet.owner.bullets_alive - 1)
                        enemy.hp -= 1
                        if enemy.hp <= 0:
                            enemy.alive = False
                            self.explosions.append(Explosion(
                                enemy.x + TANK_SZ//2, enemy.y + TANK_SZ//2, True))
                            self.sound.play('explode')
                            # 计分
                            if bullet.owner == self.p1:
                                self.p1.score += enemy.score_value
                            elif self.p2 and bullet.owner == self.p2:
                                self.p2.score += enemy.score_value
                            self.enemies_killed[enemy.etype] = self.enemies_killed.get(enemy.etype, 0) + 1
                            self.enemies_left -= 1
                            # 道具
                            if enemy.has_item:
                                self.powerups.append(PowerUp())
                        else:
                            self.explosions.append(Explosion(bullet.x, bullet.y, False))
                            self.sound.play('hit')
                        break
            else:
                # 敌人子弹打玩家
                for player in [self.p1, self.p2]:
                    if player is None or not player.alive:
                        continue
                    if bullet.rect.colliderect(player.rect):
                        bullet.alive = False
                        bullet.owner.bullets_alive = max(0, bullet.owner.bullets_alive - 1)
                        if player.shield <= 0:
                            player.lives -= 1
                            self.explosions.append(Explosion(
                                player.x + TANK_SZ//2, player.y + TANK_SZ//2, True))
                            self.sound.play('explode')
                            if player.lives >= 0:
                                player.respawn()
                            else:
                                player.alive = False
                        break

    # ─── 道具拾取 ────────────────────────────────────

    def _check_powerup_pickup(self):
        for pw in self.powerups:
            if not pw.alive:
                continue
            for player in [self.p1, self.p2]:
                if player is None or not player.alive:
                    continue
                if player.rect.colliderect(pw.rect):
                    pw.alive = False
                    self.sound.play('powerup')
                    self._apply_powerup(pw.ptype, player)

    def _apply_powerup(self, ptype, player):
        if ptype == PW_STAR:
            player.upgrade()
        elif ptype == PW_HELMET:
            player.shield = FPS * 10  # 10秒保护
        elif ptype == PW_CLOCK:
            self.freeze_timer = FPS * 10  # 冻结敌人10秒
        elif ptype == PW_GRENADE:
            # 消灭所有在场敌人
            for e in self.enemies:
                if e.alive:
                    e.alive = False
                    self.explosions.append(Explosion(e.x+TANK_SZ//2, e.y+TANK_SZ//2, True))
                    self.enemies_left -= 1
                    player.score += e.score_value
            self.sound.play('explode')
        elif ptype == PW_SHOVEL:
            self.game_map.fortify_eagle()
            # 20秒后恢复
            self.shovel_timer = FPS * 20
        elif ptype == PW_TANK:
            player.lives += 1

    # ─── 游戏状态判断 ────────────────────────────────

    def _check_game_state(self):
        # 老鹰被毁 = 游戏结束
        if not self.game_map.eagle_alive:
            self.state = ST_OVER
            self.state_timer = 0
            self.game_over_y = WIN_H
            self.sound.play('gameover')
            return

        # 所有玩家死亡
        p1_dead = self.p1 is None or (not self.p1.alive and self.p1.lives < 0)
        p2_dead = self.p2 is None or (not self.p2.alive and self.p2.lives < 0)
        if p1_dead and p2_dead:
            self.state = ST_OVER
            self.state_timer = 0
            self.game_over_y = WIN_H
            self.sound.play('gameover')
            return

        # 关卡完成
        if self.enemies_left <= 0 and not self.enemy_queue:
            alive_enemies = any(e.alive for e in self.enemies)
            if not alive_enemies and not any(s.alive for s in self.spawns):
                self.state = ST_CLEAR
                self.state_timer = 0

    # ─── 主循环 ──────────────────────────────────────

    def run(self):
        while self.running:
            self._handle_events()
            self._update()
            self._draw()
            self.clock.tick(FPS)

        pygame.quit()
        sys.exit()

    # ─── 事件处理 ────────────────────────────────────

    def _handle_events(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False

            if event.type == pygame.KEYDOWN:
                if self.state == ST_MENU:
                    if event.key in (pygame.K_UP, pygame.K_w):
                        self.menu_sel = (self.menu_sel - 1) % 2
                    elif event.key in (pygame.K_DOWN, pygame.K_s):
                        self.menu_sel = (self.menu_sel + 1) % 2
                    elif event.key in (pygame.K_RETURN, pygame.K_SPACE):
                        self.start_game(self.menu_sel == 1)

                elif self.state == ST_OVER:
                    if event.key in (pygame.K_RETURN, pygame.K_SPACE):
                        self.state = ST_MENU
                        self.p1 = None
                        self.p2 = None

                elif self.state == ST_CLEAR:
                    if event.key in (pygame.K_RETURN, pygame.K_SPACE):
                        self.stage += 1
                        self._init_stage()

            if event.type == pygame.MOUSEBUTTONDOWN:
                if self.state == ST_MENU:
                    mx, my = event.pos
                    # 简单按钮检测
                    btn1_rect = pygame.Rect(WIN_W//2 - 120, 380, 240, 50)
                    btn2_rect = pygame.Rect(WIN_W//2 - 120, 450, 240, 50)
                    if btn1_rect.collidepoint(mx, my):
                        self.start_game(False)
                    elif btn2_rect.collidepoint(mx, my):
                        self.start_game(True)

                elif self.state == ST_OVER:
                    mx, my = event.pos
                    btn_rect = pygame.Rect(WIN_W//2 - 100, 500, 200, 50)
                    if btn_rect.collidepoint(mx, my):
                        self.state = ST_MENU
                        self.p1 = None
                        self.p2 = None

    # ─── 游戏更新 ────────────────────────────────────

    def _update(self):
        if self.state == ST_INTRO:
            self.state_timer += 1
            if self.state_timer >= FPS * 2:  # 2秒介绍画面
                self.state = ST_PLAY
            return

        if self.state != ST_PLAY:
            if self.state == ST_OVER:
                self.state_timer += 1
                self.game_over_y = max(WIN_H // 2 - 20, self.game_over_y - 4)
            if self.state == ST_CLEAR:
                self.state_timer += 1
            return

        # 确保事件队列更新(防止Windows下按键状态卡死)
        pygame.event.pump()

        # 获取按键状态
        keys = pygame.key.get_pressed()
        mouse = pygame.mouse.get_pressed()

        # ── 坦克脱困检测(玩家+敌人) ──
        for tank in self.all_tanks:
            if tank and tank.alive and tank.spawn_timer <= 0:
                if not tank._is_position_clear(tank.x, tank.y, self.game_map, self.all_tanks):
                    escaped = False
                    for dist in range(2, TANK_SZ + 1, 2):
                        for dx, dy in [(0,-dist),(0,dist),(-dist,0),(dist,0)]:
                            nx, ny = tank.x + dx, tank.y + dy
                            if tank._is_position_clear(nx, ny, self.game_map, self.all_tanks):
                                tank.x, tank.y = nx, ny
                                tank.update_rect()
                                escaped = True
                                break
                        if escaped:
                            break
                    if not escaped:
                        if hasattr(tank, 'respawn_x'):
                            # 玩家: 回到出生点
                            tank.x = tank.respawn_x
                            tank.y = tank.respawn_y
                            tank.shield = max(tank.shield, 120)
                            tank.update_rect()
                        else:
                            # 敌人: 实在推不开就销毁
                            tank.alive = False

        # ── 玩家1输入 (WASD + 空格) ──
        if self.p1 and self.p1.alive and self.p1.spawn_timer <= 0:
            moved = False
            if keys[pygame.K_w]:
                self.p1.try_move(UP, self.game_map, self.all_tanks)
                moved = True
            elif keys[pygame.K_s]:
                self.p1.try_move(DOWN, self.game_map, self.all_tanks)
                moved = True
            elif keys[pygame.K_a]:
                self.p1.try_move(LEFT, self.game_map, self.all_tanks)
                moved = True
            elif keys[pygame.K_d]:
                self.p1.try_move(RIGHT, self.game_map, self.all_tanks)
                moved = True

            if keys[pygame.K_SPACE]:
                b = self.p1.shoot()
                if b:
                    b.owner = self.p1
                    self.bullets.append(b)
                    self.sound.play('shoot')

        # ── 玩家2输入 (方向键 + 鼠标左键) ──
        if self.p2 and self.p2.alive and self.p2.spawn_timer <= 0:
            if keys[pygame.K_UP]:
                self.p2.try_move(UP, self.game_map, self.all_tanks)
            elif keys[pygame.K_DOWN]:
                self.p2.try_move(DOWN, self.game_map, self.all_tanks)
            elif keys[pygame.K_LEFT]:
                self.p2.try_move(LEFT, self.game_map, self.all_tanks)
            elif keys[pygame.K_RIGHT]:
                self.p2.try_move(RIGHT, self.game_map, self.all_tanks)

            if mouse[0]:  # 鼠标左键
                b = self.p2.shoot()
                if b:
                    b.owner = self.p2
                    self.bullets.append(b)
                    self.sound.play('shoot')

        # ── 更新玩家 ──
        if self.p1:
            self.p1.update()
        if self.p2:
            self.p2.update()

        # ── 敌人生成 ──
        self.spawn_timer += 1
        if self.spawn_timer >= 120 and self.enemy_queue:
            self.spawn_timer = 0
            self._spawn_enemy()

        # ── 更新敌人AI ──
        if self.freeze_timer > 0:
            self.freeze_timer -= 1
        else:
            for enemy in self.enemies:
                if enemy.alive:
                    player_tanks = [t for t in [self.p1, self.p2] if t and t.alive]
                    b = enemy.update_ai(self.game_map, self.all_tanks, player_tanks)
                    if b:
                        b.owner = enemy
                        self.bullets.append(b)

        # ── 更新敌人 ──
        for enemy in self.enemies:
            enemy.update()

        # ── 更新子弹 ──
        for bullet in self.bullets:
            if bullet.alive:
                bullet.update()

        # ── 碰撞检测 ──
        self._check_bullet_collisions()
        self._check_powerup_pickup()

        # ── 更新爆炸 ──
        for expl in self.explosions:
            expl.update()

        # ── 更新道具 ──
        for pw in self.powerups:
            pw.update()

        # ── 更新出生效果 ──
        for sp in self.spawns:
            sp.update()

        # ── 清理死亡对象 ──
        self.bullets = [b for b in self.bullets if b.alive]
        self.explosions = [e for e in self.explosions if e.alive]
        self.powerups = [p for p in self.powerups if p.alive]
        self.spawns = [s for s in self.spawns if s.alive]
        self.enemies = [e for e in self.enemies if e.alive or e.spawn_timer > 0]

        self._update_tank_list()

        # ── 检查胜负 ──
        self._check_game_state()

    # ─── 绘制 ────────────────────────────────────────

    def _draw(self):
        self.screen.fill(DARK_BG)

        if self.state == ST_MENU:
            self._draw_menu()
        elif self.state == ST_INTRO:
            self._draw_intro()
        elif self.state == ST_PLAY:
            self._draw_game()
        elif self.state == ST_OVER:
            self._draw_game()
            self._draw_game_over()
        elif self.state == ST_CLEAR:
            self._draw_game()
            self._draw_stage_clear()

        pygame.display.flip()

    def _draw_menu(self):
        # 标题
        title = self.font_lg.render("坦 克 大 战", True, WHITE)
        title_r = title.get_rect(centerx=WIN_W//2, y=120)
        self.screen.blit(title, title_r)

        sub = self.font_en.render("BATTLE CITY", True, GRAY)
        sub_r = sub.get_rect(centerx=WIN_W//2, y=180)
        self.screen.blit(sub, sub_r)

        # 装饰坦克
        tank_surf = self._get_tank_surfaces('menu_p1', C_P1)
        self.screen.blit(tank_surf[UP], (WIN_W//2 - 80, 230))
        if len(self._get_tank_surfaces('menu_p2', C_P2)) > 0:
            tank_surf2 = self._get_tank_surfaces('menu_p2', C_P2)
            self.screen.blit(tank_surf2[UP], (WIN_W//2 + 16, 230))

        # 按钮
        btn_y = [380, 450]
        labels = ["1P 单人游戏", "2P 双人游戏"]
        for i, label in enumerate(labels):
            btn_rect = pygame.Rect(WIN_W//2 - 120, btn_y[i], 240, 50)
            color = (80, 80, 0) if i == self.menu_sel else (40, 40, 40)
            border = (255, 220, 0) if i == self.menu_sel else GRAY
            pygame.draw.rect(self.screen, color, btn_rect)
            pygame.draw.rect(self.screen, border, btn_rect, 2)
            txt = self.font_md.render(label, True, WHITE if i == self.menu_sel else GRAY)
            txt_r = txt.get_rect(center=btn_rect.center)
            self.screen.blit(txt, txt_r)

            # 选择光标
            if i == self.menu_sel:
                cursor = self.font_md.render(">", True, (255, 220, 0))
                self.screen.blit(cursor, (btn_rect.left - 30, btn_rect.centery - 14))

        # 操作说明
        help_y = 560
        lines = [
            "P1: WASD 移动 / 空格射击",
            "P2: 方向键移动 / 鼠标左键射击",
            "回车键确认 / ESC退出",
        ]
        for i, line in enumerate(lines):
            txt = self.font_sm.render(line, True, GRAY)
            txt_r = txt.get_rect(centerx=WIN_W//2, y=help_y + i * 28)
            self.screen.blit(txt, txt_r)

    def _draw_intro(self):
        """关卡介绍画面"""
        self.screen.fill((128, 128, 128))
        txt = self.font_lg.render(f"STAGE  {self.stage}", True, BLACK)
        txt_r = txt.get_rect(center=(WIN_W//2, WIN_H//2))
        self.screen.blit(txt, txt_r)

    def _draw_game(self):
        ox, oy = 0, 0

        # 绘制地图底层
        self.game_map.draw(self.screen, ox, oy)

        # 绘制老鹰
        self.game_map.draw_eagle(self.screen, ox, oy)

        # 绘制出生效果
        for sp in self.spawns:
            sp.draw(self.screen, ox, oy)

        # 绘制坦克
        if self.p1 and self.p1.alive:
            self._draw_tank(self.p1, C_P1, ox, oy)
        if self.p2 and self.p2.alive:
            self._draw_tank(self.p2, C_P2, ox, oy)

        for enemy in self.enemies:
            if enemy.alive:
                colors = enemy.get_colors()
                self._draw_tank(enemy, colors, ox, oy)

        # 绘制子弹
        for bullet in self.bullets:
            if bullet.alive:
                bullet.draw(self.screen, ox, oy)

        # 绘制树林覆盖层
        self.game_map.draw_forest(self.screen, ox, oy)

        # 绘制爆炸(在树林上面)
        for expl in self.explosions:
            expl.draw(self.screen, ox, oy)

        # 绘制道具
        for pw in self.powerups:
            pw.draw(self.screen, ox, oy)

        # 绘制护盾效果
        for player in [self.p1, self.p2]:
            if player and player.alive and player.shield > 0:
                sx = int(player.x) + ox + TANK_SZ // 2
                sy = int(player.y) + oy + TANK_SZ // 2
                alpha = 100 + int(80 * math.sin(player.shield * 0.3))
                shield_surf = pygame.Surface((TANK_SZ + 8, TANK_SZ + 8), pygame.SRCALPHA)
                pygame.draw.circle(shield_surf, (100, 200, 255, alpha),
                                   (TANK_SZ//2 + 4, TANK_SZ//2 + 4), TANK_SZ//2 + 2, 2)
                self.screen.blit(shield_surf, (sx - TANK_SZ//2 - 4, sy - TANK_SZ//2 - 4))

        # 绘制侧边栏
        self._draw_sidebar()

    def _draw_tank(self, tank, colors, ox, oy):
        """绘制坦克"""
        cache_key = f"tank_{id(colors)}_{colors[0]}"
        surfs = self._get_tank_surfaces(cache_key, colors)
        surf = surfs[tank.dir]

        # 移动动画(履带效果)
        x = int(tank.x) + ox
        y = int(tank.y) + oy

        if tank.spawn_timer > 0 and tank.spawn_timer % 4 < 2:
            return  # 出生闪烁

        self.screen.blit(surf, (x, y))

    def _draw_sidebar(self):
        """绘制右侧信息栏"""
        sx = PLAY_W + 10
        sy = 20

        # 敌人剩余标志
        for i in range(self.enemies_left):
            row = i // 2
            col = i % 2
            x = sx + 80 + col * 24
            y = sy + row * 24
            pygame.draw.rect(self.screen, GRAY, (x, y, 18, 18))
            pygame.draw.rect(self.screen, GRAY_L, (x+2, y+2, 14, 14), 1)

        # 分割线
        ey = sy + (self.enemies_left // 2 + 1) * 24 + 10
        pygame.draw.line(self.screen, GRAY_D, (sx, ey), (sx + SIDEBAR - 20, ey))

        # 玩家信息
        info_y = ey + 20

        # P1
        p1_label = self.font_sm.render("1P", True, (216, 208, 0))
        self.screen.blit(p1_label, (sx, info_y))
        if self.p1:
            # 生命
            lives_txt = self.font_en_sm.render(f"HP {max(0, self.p1.lives)}", True, WHITE)
            self.screen.blit(lives_txt, (sx, info_y + 26))
            # 分数
            score_txt = self.font_en_sm.render(f"{self.p1.score}", True, WHITE)
            self.screen.blit(score_txt, (sx, info_y + 50))
            # 星级
            star_txt = self.font_en_sm.render(f"Lv{self.p1.level + 1}", True, (255, 220, 0))
            self.screen.blit(star_txt, (sx, info_y + 74))

        # P2
        if self.p2:
            info_y2 = info_y + 110
            p2_label = self.font_sm.render("2P", True, (0, 184, 0))
            self.screen.blit(p2_label, (sx, info_y2))
            lives_txt = self.font_en_sm.render(f"HP {max(0, self.p2.lives)}", True, WHITE)
            self.screen.blit(lives_txt, (sx, info_y2 + 26))
            score_txt = self.font_en_sm.render(f"{self.p2.score}", True, WHITE)
            self.screen.blit(score_txt, (sx, info_y2 + 50))
            star_txt = self.font_en_sm.render(f"Lv{self.p2.level + 1}", True, (255, 220, 0))
            self.screen.blit(star_txt, (sx, info_y2 + 74))

        # 关卡号
        stage_y = WIN_H - 60
        pygame.draw.rect(self.screen, GRAY_D, (sx, stage_y - 5, SIDEBAR - 20, 30))
        flag = self.font_sm.render(f"[F] STAGE {self.stage}", True, WHITE)
        self.screen.blit(flag, (sx + 5, stage_y))

        # 冻结指示器
        if self.freeze_timer > 0:
            freeze_txt = self.font_sm.render("[!] FREEZE", True, (100, 200, 255))
            self.screen.blit(freeze_txt, (sx, stage_y - 35))

    def _draw_game_over(self):
        """游戏结束画面"""
        # 半透明遮罩
        overlay = pygame.Surface((WIN_W, WIN_H), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 150))
        self.screen.blit(overlay, (0, 0))

        # GAME OVER 文字
        y = int(self.game_over_y)
        txt = self.font_lg.render("GAME OVER", True, RED)
        txt_r = txt.get_rect(centerx=WIN_W//2, y=y)
        self.screen.blit(txt, txt_r)

        if self.state_timer > FPS:
            txt2 = self.font_md.render("按回车键返回主菜单", True, GRAY_L)
            txt2_r = txt2.get_rect(centerx=WIN_W//2, y=y + 60)
            self.screen.blit(txt2, txt2_r)

            # 显示最终分数
            if self.p1:
                s1 = self.font_md.render(f"1P: {self.p1.score}", True, (216, 208, 0))
                self.screen.blit(s1, (WIN_W//2 - 120, y + 110))
            if self.p2:
                s2 = self.font_md.render(f"2P: {self.p2.score}", True, (0, 184, 0))
                self.screen.blit(s2, (WIN_W//2 + 20, y + 110))

    def _draw_stage_clear(self):
        """关卡完成画面"""
        if self.state_timer < FPS:
            return

        overlay = pygame.Surface((WIN_W, WIN_H), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 180))
        self.screen.blit(overlay, (0, 0))

        txt = self.font_lg.render(f"STAGE {self.stage} CLEAR!", True, (0, 255, 0))
        txt_r = txt.get_rect(centerx=WIN_W//2, y=WIN_H//2 - 120)
        self.screen.blit(txt, txt_r)

        # 击杀统计
        stats_y = WIN_H//2 - 40
        names = {EN_BASIC: "普通坦克", EN_FAST: "快速坦克", EN_POWER: "强力坦克", EN_ARMOR: "装甲坦克"}
        scores = {EN_BASIC: 100, EN_FAST: 200, EN_POWER: 300, EN_ARMOR: 400}
        total = 0
        for i, etype in enumerate([EN_BASIC, EN_FAST, EN_POWER, EN_ARMOR]):
            count = self.enemies_killed.get(etype, 0)
            pts = count * scores[etype]
            total += pts
            line = f"{names[etype]}  x{count}  = {pts}"
            txt = self.font_sm.render(line, True, WHITE)
            self.screen.blit(txt, (WIN_W//2 - 140, stats_y + i * 32))

        total_txt = self.font_md.render(f"总分: {total}", True, (255, 220, 0))
        self.screen.blit(total_txt, (WIN_W//2 - 60, stats_y + 140))

        if self.state_timer > FPS * 2:
            next_txt = self.font_sm.render("按回车键进入下一关", True, GRAY_L)
            next_r = next_txt.get_rect(centerx=WIN_W//2, y=stats_y + 190)
            self.screen.blit(next_txt, next_r)


# ═══════════════════════════════════════════════════════════════
# 入口
# ═══════════════════════════════════════════════════════════════

def main():
    # 设置工作目录
    if getattr(sys, 'frozen', False):
        os.chdir(os.path.dirname(sys.executable))
    else:
        os.chdir(os.path.dirname(os.path.abspath(__file__)))

    try:
        game = Game()
        game.run()
    except Exception as e:
        import traceback
        error_msg = traceback.format_exc()
        # 写入崩溃日志
        log_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'crash_log.txt')
        try:
            with open(log_path, 'w', encoding='utf-8') as f:
                f.write(f"坦克大战崩溃日志\n")
                f.write(f"Python: {sys.version}\n")
                f.write(f"Platform: {sys.platform}\n")
                f.write(f"Pygame: {pygame.version.ver}\n")
                f.write(f"{'='*50}\n")
                f.write(error_msg)
        except Exception:
            pass
        # 同时打印到控制台
        print("\n" + "=" * 50)
        print("游戏发生崩溃！错误信息已保存到 crash_log.txt")
        print("=" * 50)
        print(error_msg)
        # 尝试弹出错误对话框
        try:
            import ctypes
            ctypes.windll.user32.MessageBoxW(
                0,
                f"游戏崩溃了！\n\n{error_msg}\n\n错误详情已保存到 crash_log.txt",
                "坦克大战 - 错误",
                0x10
            )
        except Exception:
            pass
        sys.exit(1)


if __name__ == '__main__':
    main()
