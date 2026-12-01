import os
import random
import sys
import time
import pygame as pg

DELTA = {
    pg.K_UP: (0, -5),     # 上のキーが押されたときの動く値
    pg.K_DOWN: (0, +5),   # 下のキーが押されたときの動く値
    pg.K_LEFT: (-5, 0),   # 左のキーが押されたときの動く値
    pg.K_RIGHT: (+5, 0),  # 右のキーが押されたときの動く値
}

WIDTH, HEIGHT = 1100, 650
os.chdir(os.path.dirname(os.path.abspath(__file__)))


def check_bound(obj_rct: pg.Rect) -> tuple[bool, bool]:
    """
    引数：こうかとんRectかばくだんRect
    戻り値：タプル（横方向判定結果，縦方向判定結果）
    画面内ならTrue、画面外ならFalse
    """
    yoko, tate = True, True     # 初期状態はどちらもTrue はみ出したらFalse
    if obj_rct.left < 0 or WIDTH < obj_rct.right:  # 横方向判定
        yoko = False
    if obj_rct.top < 0 or HEIGHT < obj_rct.bottom:  # 縦方向判定
        tate = False
    return yoko, tate   #横と縦ではみ出していないかをboolで返す


def gameover(screen: pg.Surface) -> None:
    go_sc = pg.Surface((WIDTH, HEIGHT)) # 黒い短形を描画するための空のSurfaceを作成
    go_sc.set_alpha(255)    # 透明度の設定
    go_txt = pg.font.Font(None, 80) # フォントSurfaceの作成
    txt = go_txt.render("Game Over", True, (255, 255, 255)) # 文字の色の設定
    go_sc.blit(txt, [(WIDTH / 2) - 150, (HEIGHT / 2) - 20]) # Game Overの文字を黒背景に描画
    go_img = pg.image.load("fig/8.png")  # こうかとんSurfaceの作成
    go_sc.blit(go_img, [(WIDTH / 2) - 200, (HEIGHT / 2) - 25])  # 左側のこうかとんを描画
    go_sc.blit(go_img, [(WIDTH / 2) + 160, (HEIGHT / 2) - 25])  # 右側のこうかとんを描画
    screen.blit(go_sc, [0, 0])  # ゲームオーバー画面をスクリーン全体に描画
    pg.display.update()
    time.sleep(5)   # 五秒間その画面で停止


def init_bb_imgs() -> tuple[list[pg.Surface], list[int]]:
    bb_imgs = []  # 空のリストを作る
    for r in range(1, 11):
        bb_img = pg.Surface((20 * r, 20 * r))  # Surfaceを作成、rでだんだん大きくする
        bb_img.set_alpha(255)
        pg.draw.circle(bb_img, (255, 0, 0), (10 * r, 10 * r), 10 * r)  # Surfaceに円を絵画
        bb_img.set_colorkey((0, 0, 0))
        bb_imgs.append(bb_img)  # リストにアペンド
    bb_accs = [a for a in range(1, 11)]  # 番号のリスト
    return bb_imgs, bb_accs


def get_kk_imgs() -> dict[tuple[int, int], pg.Surface]:
    kk_img0 = pg.image.load("fig/3.png")  # 左向きの元画像
    kk_img = pg.transform.flip(kk_img0, True, False)  # 左右反転した右向き画像
    kk_dict = {
        (0, 0): pg.transform.rotozoom(kk_img0, 0, 0.9),     # 静止（左向き）
        (-5, 0): pg.transform.rotozoom(kk_img0, 0, 0.9),    # 左
        (-5, -5): pg.transform.rotozoom(kk_img0, -45, 0.9), # 左上
        (-5, +5): pg.transform.rotozoom(kk_img0, 45, 0.9),  # 左下
        (+5, 0): pg.transform.rotozoom(kk_img, 0, 0.9),     # 右
        (+5, -5): pg.transform.rotozoom(kk_img, 45, 0.9),   # 右上
        (+5, +5): pg.transform.rotozoom(kk_img, -45, 0.9),  # 右下
        (0, -5): pg.transform.rotozoom(kk_img, 90, 0.9),    # 上
        (0, +5): pg.transform.rotozoom(kk_img, -90, 0.9),   # 下
    }
    return kk_dict


def main():
    pg.display.set_caption("逃げろ！こうかとん")
    screen = pg.display.set_mode((WIDTH, HEIGHT))  # スクリーンの設定
    bg_img = pg.image.load("fig/pg_bg.jpg")  # 背景をロード
    kk_imgs = get_kk_imgs()  # 方向ごとの画像辞書を取得
    kk_img = kk_imgs[(0, 0)]  # 最初は静止時の画像にしておく
    kk_rct = kk_img.get_rect()  # こうかとんのrectを取得
    kk_rct.center = 300, 200  # 中心を設定

    bb_imgs, bb_accs = init_bb_imgs()  # Surfaceのリストとレベルの数のリストを取得
    bb_img = bb_imgs[0]  # 最初は0のSurfaceを設定
    bb_rct = bb_img.get_rect()  # 弾のrectを取得
    bb_rct.center = random.randrange(WIDTH), random.randrange(HEIGHT)  # 横と縦の位置をランダムに
    vx, vy = +5, +5  # 横・縦方向に動くスピード・向き

    clock = pg.time.Clock()
    tmr = 0  # タイマー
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