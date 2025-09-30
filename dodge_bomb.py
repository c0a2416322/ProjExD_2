import os
import sys
import random
import pygame as pg


WIDTH, HEIGHT = 1100, 650
DELTA = {
    pg.K_UP: (0, -5),
    pg.K_DOWN: (0, +5),
    pg.K_LEFT: (-5, 0),
    pg.K_RIGHT: (+5, 0)
    }
os.chdir(os.path.dirname(os.path.abspath(__file__)))


def check_bound(rct: pg.Rect) -> tuple[bool, bool]:
    """

    引数: こうかとんrect or 爆弾rect
    戻り値: 判定結果タプル(横方向, 縦方向)
    雨んないならTrue, 画面外ならFalse 
    """
    yoko, tate = True, True
    if rct.left < 0 or WIDTH < rct.right:  # 横方向のはみだしの判定
        yoko = False
    if rct.top < 0 or HEIGHT < rct.bottom:  # 縦方向のはみだしの判定
        tate = False
    return yoko, tate


def gameover(screen: pg.Surface) -> None:
    """
    引数:screen
    戻り値:なし
    ゲームオーバー画面を表示し5秒後に消す
    """
    # 黒背景Surfaceを作成
    go_img = pg.Surface((WIDTH, HEIGHT))  # 画面と同じサイズのSurfaceを作成
    pg.draw.rect(go_img, (0, 0, 0), (0, 0, WIDTH, HEIGHT))  # 画面サイズの黒い四角形を生成
    go_img.set_alpha(200)  # 四角形の不透明度を設定

    # Game Over のテキストSurfaceを作成
    go_font = pg.font.Font(None, 80)  # Surfaceを作成
    txt_surf = go_font.render("Game Over", True, (255, 255, 255))  # 白文字のGame Over Surface
    txt_rect = txt_surf.get_rect()
    txt_rect.center = WIDTH/2, HEIGHT/2
    go_img.blit(txt_surf, txt_rect)

    # 泣いているこうかとん画像Surface作成
    ck_img = pg.image.load("fig/8.png")

    ck_R_img = ck_img.get_rect
    go_img.blit(ck_img, [(WIDTH/2)+180, HEIGHT/2 - 30])  # 泣いているこうかとん(右)を配置

    ck_L_img = ck_img.get_rect
    go_img.blit(ck_img, [(WIDTH/2)-200, HEIGHT/2 - 30])  # 泣いているこうかとん(左)を配置

    screen.blit(go_img, [0, 0])

    # 画面の更新, 5s待機
    pg.display.update()  # 画面の更新
    pg.time.wait(5000)  # 5000ms秒待機


def init_bb_imgs() -> tuple[list[pg.Surface], list[int]]:
    """
    引数:なし
    戻り値:拡大,加速度のリスト    
    爆弾の拡大と加速度の10段階のリストを返す
    """
    bb_imgs=[]  # 空のリストの作成
    bb_accs = [a for a in range(1, 11)]  # 加速度リスト作成,値の追加

    for r in range(1, 11):
        bb_img = pg.Surface((20*r, 20*r))
        pg.draw.circle(bb_img, (255, 0, 0), (10*r, 10*r), 10*r)
        bb_img.set_colorkey((0, 0, 0))
        bb_imgs.append(bb_img)
    
    return bb_imgs, bb_accs

def main():
    pg.display.set_caption("逃げろ！こうかとん")
    screen = pg.display.set_mode((WIDTH, HEIGHT))
    bg_img = pg.image.load("fig/pg_bg.jpg")    
    kk_img = pg.transform.rotozoom(pg.image.load("fig/3.png"), 0, 0.9)
    kk_rct = kk_img.get_rect()
    kk_rct.center = 300, 200
    bb_img = pg.Surface((20,20))  # 20*20の正方形のSurfaceを作成
    pg.draw.circle(bb_img, (255, 0, 0), (10, 10), 10)  # 中心に半径10の赤い円を描画
    bb_img.set_colorkey((0, 0, 0))  # 四隅の余りを透過
    bb_rct = bb_img.get_rect()  # 爆弾rect
    bb_rct.centerx = random.randint(0, WIDTH)  # 爆弾の初期位置の縦座標をを画面内のランダムな位置に設定
    bb_rct.centery = random.randint(0, HEIGHT)  # 爆弾の初期位置の横座標を画面内のランダムな位置に設定
    vx, vy = +5, +5  # 爆弾の速度の設定
    clock = pg.time.Clock()
    tmr = 0
    
    while True:
        bb_imgs,bb_accs=init_bb_imgs()
        avx = vx*bb_accs[min(tmr//500, 9)]
        bb_img = bb_imgs[min(tmr//500, 9)]
        for event in pg.event.get():
            if event.type == pg.QUIT: 
                return
        screen.blit(bg_img, [0, 0])
        if  kk_rct.colliderect(bb_rct):  # 衝突判定
            gameover(screen)
            return

        key_lst = pg.key.get_pressed()
        sum_mv = [0, 0]
        for key, mv in DELTA.items():
            if key_lst[key]:
                sum_mv[0] += mv[0] # 横方向の移動量を加算
                sum_mv[1] += mv[1] # 縦方向の移動量を加算
        # if key_lst[pg.K_UP]:
        #     sum_mv[1] -= 5
        # if key_lst[pg.K_DOWN]:
        #     sum_mv[1] += 5
        # if key_lst[pg.K_LEFT]:
        #     sum_mv[0] -= 5
        # if key_lst[pg.K_RIGHT]:
        #     sum_mv[0] += 5
        kk_rct.move_ip(sum_mv)
        if check_bound(kk_rct) != (True, True):
            kk_rct.move_ip(-sum_mv[0], -sum_mv[1])
        screen.blit(kk_img, kk_rct)
        bb_rct.move_ip(vx, vy)  # 爆弾の移動
        yoko, tate = check_bound(bb_rct)
        if not yoko:  # 爆弾の横方向のはみだし判定
            vx *= -1
        if not tate:  # 爆弾の縦方向のはみだし判定
            vy *= -1
        screen.blit(bb_img, bb_rct)  # 爆弾の描画
        pg.display.update()
        tmr += 1
        clock.tick(50)


if __name__ == "__main__":
    pg.init()
    main()
    pg.quit()
    sys.exit()
