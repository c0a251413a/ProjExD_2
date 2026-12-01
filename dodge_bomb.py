import os
import random
import sys
import time
import pygame as pg

DELTA = {
    pg.K_UP: (0, -5),
    pg.K_DOWN: (0, +5),
    pg.K_LEFT: (-5, 0),
    pg.K_RIGHT: (+5, 0),
}

WIDTH, HEIGHT = 1100, 650
os.chdir(os.path.dirname(os.path.abspath(__file__)))


def check_bound(obj_rct: pg.Rect) -> tuple[bool, bool]:
    """
    引数：こうかとんRectかばくだんRect
    戻り値：タプル（横方向判定結果，縦方向判定結果）
    画面内ならTrue、画面外ならFalse
    """
    yoko, tate = True, True
    if obj_rct.left < 0 or WIDTH < obj_rct.right:  # 横方向判定
        yoko = False
    if obj_rct.top < 0 or HEIGHT < obj_rct.bottom:  # 縦方向判定
        tate = False
    return yoko, tate   #横と縦ではみ出していないかをboolで返す


def gameover(screen: pg.Surface) -> None:
    go_sc = pg.Surface((WIDTH, HEIGHT))
    go_sc.set_alpha(255)
    go_txt = pg.font.Font(None, 80)
    txt = go_txt.render("Game Over", True, (255, 255, 255))
    go_sc.blit(txt, [(WIDTH / 2) - 150, (HEIGHT / 2) - 20])
    go_img = pg.image.load("fig/8.png")
    go_sc.blit(go_img, [(WIDTH / 2) - 200, (HEIGHT / 2) - 25])
    go_sc.blit(go_img, [(WIDTH / 2) + 160, (HEIGHT / 2) - 25])
    screen.blit(go_sc, [0, 0])
    pg.display.update()
    time.sleep(5)


def init_bb_imgs() -> tuple[list[pg.Surface], list[int]]:
    bb_imgs = []
    for r in range(1, 11):
        bb_img = pg.Surface((20 * r, 20 * r))
        bb_img.set_alpha(255)
        pg.draw.circle(bb_img, (255, 0, 0), (10 * r, 10 * r), 10 * r)
        bb_img.set_colorkey((0, 0, 0))
        bb_imgs.append(bb_img)
    bb_accs = [a for a in range(1, 11)]
    return bb_imgs, bb_accs


def get_kk_imgs() -> dict[tuple[int, int], pg.Surface]:
    kk_img0 = pg.image.load("fig/3.png")
    kk_img = pg.transform.flip(kk_img0, True, False)
    kk_dict = {
        (0, 0): pg.transform.rotozoom(kk_img0, 0, 0.9),
        (-5, 0): pg.transform.rotozoom(kk_img0, 0, 0.9),
        (-5, -5): pg.transform.rotozoom(kk_img0, -45, 0.9),
        (-5, +5): pg.transform.rotozoom(kk_img0, 45, 0.9),
        (+5, 0): pg.transform.rotozoom(kk_img, 0, 0.9),
        (+5, -5): pg.transform.rotozoom(kk_img, 45, 0.9),
        (+5, +5): pg.transform.rotozoom(kk_img, -45, 0.9),
        (0, -5): pg.transform.rotozoom(kk_img, 90, 0.9),
        (0, +5): pg.transform.rotozoom(kk_img, -90, 0.9),
    }
    return kk_dict


def main():
    pg.display.set_caption("逃げろ！こうかとん")
    screen = pg.display.set_mode((WIDTH, HEIGHT))
    bg_img = pg.image.load("fig/pg_bg.jpg")
    kk_imgs = get_kk_imgs()
    kk_img = kk_imgs[(0, 0)]
    kk_rct = kk_img.get_rect()
    kk_rct.center = 300, 200

    bb_imgs, bb_accs = init_bb_imgs()
    bb_img = bb_imgs[0]
    bb_rct = bb_img.get_rect()
    bb_rct.center = random.randrange(WIDTH), random.randrange(HEIGHT)
    vx, vy = +5, +5

    clock = pg.time.Clock()
    tmr = 0
    while True:
        for event in pg.event.get():
            if event.type == pg.QUIT:
                return
        screen.blit(bg_img, [0, 0])

        bb_img = bb_imgs[min(tmr // 500, 9)]
        avx = vx * bb_accs[min(tmr // 500, 9)]
        avy = vy * bb_accs[min(tmr // 500, 9)]

        key_lst = pg.key.get_pressed()
        sum_mv = [0, 0]
        for key, mv in DELTA.items():
            if key_lst[key]:
                sum_mv[0] += mv[0]
                sum_mv[1] += mv[1]

        kk_img = kk_imgs[tuple(sum_mv)]
        kk_rct.move_ip(sum_mv)
        if check_bound(kk_rct) != (True, True):
            kk_rct.move_ip(-sum_mv[0], -sum_mv[1])
        screen.blit(kk_img, kk_rct)

        bb_rct.move_ip(avx, avy)
        bb_rct.width = bb_img.get_rect().width
        bb_rct.height = bb_img.get_rect().height
        yoko, tate = check_bound(bb_rct)
        if not yoko:
            vx *= -1
        if not tate:
            vy *= -1
        screen.blit(bb_img, bb_rct)

        if kk_rct.colliderect(bb_rct):
            gameover(screen)
            return

        pg.display.update()
        tmr += 1
        clock.tick(50)


if __name__ == "__main__":
    pg.init()
    main()
    pg.quit()
    sys.exit()