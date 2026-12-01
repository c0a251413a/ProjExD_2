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

WIDTH, HEIGHT = 1100, 650  # ウィンドウの幅と高さ
os.chdir(os.path.dirname(os.path.abspath(__file__)))  # カレントディレクトリをこのファイルの場所に移動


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
    pg.display.update()  # 画面を更新してゲームオーバーを表示
    time.sleep(5)   # 五秒間その画面で停止


def init_bb_imgs() -> tuple[list[pg.Surface], list[int]]:
    bb_imgs = []  # 空のリストを作る
    for r in range(1, 11):  # 1〜10段階のサイズでループ
        bb_img = pg.Surface((20 * r, 20 * r))  # Surfaceを作成、rでだんだん大きくする
        bb_img.set_alpha(255)  # 透明度を設定
        pg.draw.circle(bb_img, (255, 0, 0), (10 * r, 10 * r), 10 * r)  # Surfaceに円を絵画
        bb_img.set_colorkey((0, 0, 0))  # 黒色部分を透過色に設定
        bb_imgs.append(bb_img)  # リストにアペンド
    bb_accs = [a for a in range(1, 11)]  # 番号のリスト
    return bb_imgs, bb_accs  # 爆弾画像リストと加速度リストを返す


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
    return kk_dict  # 移動量タプルをキーとした画像辞書を返す


def main():
    pg.display.set_caption("逃げろ！こうかとん")  # ウィンドウタイトルを設定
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

    clock = pg.time.Clock()  # フレームレート制御用のClockオブジェクトを生成
    tmr = 0  # タイマー
    while True:
        for event in pg.event.get():  # イベントを順番に取得
            if event.type == pg.QUIT:  # ウィンドウの×ボタンが押されたら終了
                return
        screen.blit(bg_img, [0, 0])  # 背景画像を画面全体に描画

        bb_img = bb_imgs[min(tmr // 500, 9)]  # 時間経過に応じて爆弾の画像を拡大（最大10段階）
        avx = vx * bb_accs[min(tmr // 500, 9)]  # 時間経過に応じた横方向の速度を計算
        avy = vy * bb_accs[min(tmr // 500, 9)]  # 時間経過に応じた縦方向の速度を計算

        key_lst = pg.key.get_pressed()  # 全キーの押下状態を取得
        sum_mv = [0, 0]  # 合計移動量 [横, 縦] を初期化
        for key, mv in DELTA.items():  # 方向キーと移動量の辞書を順に確認
            if key_lst[key]:  # 該当するキーが押されていたら
                sum_mv[0] += mv[0]  # 横方向の移動量を加算
                sum_mv[1] += mv[1]  # 縦方向の移動量を加算

        kk_img = kk_imgs[tuple(sum_mv)]  # 移動方向に応じたこうかとん画像に切り替え
        kk_rct.move_ip(sum_mv)  # こうかとんの位置を移動
        if check_bound(kk_rct) != (True, True):  # 画面外に出ていたら
            kk_rct.move_ip(-sum_mv[0], -sum_mv[1])  # 移動を取り消して画面内に戻す
        screen.blit(kk_img, kk_rct)  # こうかとんを画面に描画

        bb_rct.move_ip(avx, avy)  # 爆弾の位置を移動
        bb_rct.width = bb_img.get_rect().width  # 拡大後の爆弾に合わせて当たり判定の幅を更新
        bb_rct.height = bb_img.get_rect().height  # 拡大後の爆弾に合わせて当たり判定の高さを更新
        yoko, tate = check_bound(bb_rct)  # 爆弾が画面内に収まっているか判定
        if not yoko:  # 左右の端に達したら横方向の向きを反転
            vx *= -1
        if not tate:  # 上下の端に達したら縦方向の向きを反転
            vy *= -1
        screen.blit(bb_img, bb_rct)  # 爆弾を画面に描画

        if kk_rct.colliderect(bb_rct):  # こうかとんと爆弾が衝突したら
            gameover(screen)  # ゲームオーバー画面を表示
            return  # main関数を抜けてゲーム終了

        pg.display.update()  # 画面の描画内容を更新
        tmr += 1  # フレームカウンタ（タイマー）を1進める
        clock.tick(50)  # フレームレートを50fpsに制限


if __name__ == "__main__":
    pg.init()  # Pygameを初期化
    main()  # ゲームのメイン処理を実行
    pg.quit()  # Pygameを終了
    sys.exit()  # プログラムを完全に終了