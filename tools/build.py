#!/usr/bin/env python3
# ミエグレヒーローズ 派生版ビルド
#
#  元データ(手で直すのはこの2つだけ):
#    index.html          … 本編フル版
#    handheld/game.js    … 携帯機キット(= Light版の絵とプログラムの元)
#  このスクリプトが作るもの(手で直さない。直したらここで作り直す):
#    gaiden/index.html     … 本編から「起動したらすぐ外伝」にした版
#    boss-test/index.html  … 本編にボステスト用の操作パネルを足した版
#    light/index.html      … 携帯機キットの中身を本編の枠に入れた版(オープニング動画内蔵)
#
#  使い方(リポジトリの一番上で):
#    python3 tools/build.py          … 3つとも作り直す
#    python3 tools/build.py --check  … 作り直した結果が今のファイルと同じか確かめるだけ(書き込まない)
import sys, re, base64, os, hashlib

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LIGHT_INTRO = os.path.join(ROOT, 'tools', 'build_src', 'light_intro.mp4')
HEADER = '<!-- 自動生成ファイル: tools/build.py で作る。手で直さない(直すのは index.html か handheld/game.js) -->\n'

def rep(s, a, b, cnt=1):
    n = s.count(a)
    if n != cnt:
        raise SystemExit(f'目印が見つからない(数 {n} != {cnt}): {a[:80]!r}')
    return s.replace(a, b)

def rd(p):
    return open(os.path.join(ROOT, p), encoding='utf-8').read()

# ---------- 外伝 ----------
def build_gaiden(s):
    s = rep(s, "<title>ミエグレヒーローズ - STAGE 1 三重重工正門</title>", "<title>ミエグレ外伝 正門突破</title>")
    s, n = re.subn(r'const INTRO_SRCS = \[[^\]]*\];', 'const INTRO_SRCS = []; // 外伝単体:オープニング動画なし', s); assert n == 1
    s = rep(s, "    if (BONUS.done) game.state = 'title';\n", "    if (BONUS.done) BONUS.start(); // 外伝単体:「もどる」は外伝のタイトルへ\n")
    s = rep(s, "centerText('A で始める ／ B でもどる', 100, 13, COL.teal);", "centerText('A で始める', 100, 13, COL.teal);")
    s = rep(s, "    else if (edge.kick) S.mode = 'exit';\n    return clearEdges();", "    return clearEdges();")
    s = rep(s, "\nloop(); // 全部の準備ができてから動かし始める", "\nendIntro(); game.state = 'bonus'; BONUS.start(); // 外伝単体:起動したらすぐ外伝\nloop(); // 全部の準備ができてから動かし始める")
    return s

# ---------- ボステスト ----------
UI = r'''
// ===================== ボステスト(本編には入っていない、確認用の部分) =====================
const BT = { boss: 'kb', diff: 1, inv: true, on: false, endT: 0 };
const BT_KB = [
  ['パンチ', () => btKb('smash')], ['吹き飛ばし', () => btKb('blow')], ['地面殴り(柱)', () => btKb('quake')],
  ['突進', () => btKb('rush')], ['咆哮', () => btKbRoar()], ['手下を呼ぶ', () => btKbSummon()],
];
const BT_HW = [
  ['水の玉', () => btHw('ball')], ['水の鞭', () => btHw('whip')], ['水柱', () => btHw('pillar')], ['渦', () => btHw('swirl')],
  ['大波', () => btHw('wave')], ['突進', () => btHw('dash')], ['回復', () => btHw('heal')], ['必殺技', () => btHw('sp')],
];
function btBossReady() {
  return boss && game.state === 'play' && !(boss.dying > 0) && !(boss.entrance > 0) && boss.st !== 'intro' && !bossIntroActive();
}
function btKb(type) {
  if (!btBossReady() || boss.kind === 'hw') return;
  if (boss.teleTimer > 0 || boss.quakeHold > 0 || boss.roarT > 0 || boss.summonT > 0 || boss.reviveAnim > 0) return;
  boss.teleType = type;
  boss.targetY = player.y;
  boss.teleTimer = type === 'quake' ? BOSS_SPEC.quakeTele : type === 'rush' ? BOSS_SPEC.rushTele : type === 'blow' ? BOSS_SPEC.blowTele : BOSS_SPEC.tele;
  boss.post = 0;
  boss.turn = 0;
  boss.atkCd = 9999; // 自分では次の技を出さない(ボタンで出す)
}
function btKbRoar() {
  if (!btBossReady() || boss.kind === 'hw' || boss.teleTimer > 0 || boss.roarT > 0) return;
  boss.roarT = BOSS_ROAR.dur; boss.vx = 0; boss.post = 0; boss.turn = 0; boss.atkCd = 9999;
}
function btKbSummon() {
  if (!btBossReady() || boss.kind === 'hw' || boss.teleTimer > 0 || boss.summonT > 0) return;
  boss.summonT = BOSS_SUMMON.pose; boss.atkCd = 9999;
}
function btHw(move) {
  if (!btBossReady() || boss.kind !== 'hw') return;
  if (boss.st === 'move' || boss.st === 'hurt') return;
  hwStart(move);
  boss.atkCd = 9999;
}
function btAuto() {
  // 「おまかせ」:ボスが自分で技を選ぶ(ふだんの戦い方)
  if (boss) boss.atkCd = 30;
  BT.auto = true;
}
function btRage() {
  if (!boss || boss.dying > 0) return;
  boss.hp = Math.min(boss.hp, Math.floor(boss.maxHp * 0.45));
}
function btStart() {
  btHideMenu();
  game.diff = BT.diff;
  if (BT.boss === 'hw') startStage2(); else startStage();
  game.titleCall = 0;
  game.story = false;
  game.entryDone = true; // ランキングには載せない
  const bi = WAVES.findIndex((w) => w.isBoss);
  for (let i = 0; i < bi; i++) WAVES[i].types = [];
  game.waveIdx = bi;
  player.x = WAVES[bi].trigger + 4;
  cameraX = Math.max(0, Math.min(STAGE_LENGTH - W, player.x - 260));
  if (typeof drums !== 'undefined') drums.length = 0;
  BT.on = true;
  BT.auto = false;
  BT.endT = 0;
  btBar(true);
}
function btTick() {
  if (BT.on) {
    if (BT.inv && game.state === 'play') { player.hp = player.maxHp || 100; game.lives = Math.max(game.lives, 3); }
    if (boss && !BT.auto && boss.atkCd < 9000 && btBossReady() && !(boss.teleTimer > 0)) boss.atkCd = 9999; // ボタンで出す時は、ボスは自分で攻撃しない
    // 倒した・やられた → 少し見せてからメニューへ
    if (game.state !== 'play' || (boss && boss.dying > 0 && boss.dying < 3)) BT.endT++;
    if (BT.endT > 150) { BT.on = false; btBar(false); goTitle(); btShowMenu(); }
  }
  requestAnimationFrame(btTick);
}
const btCss = document.createElement('style');
btCss.textContent = `
#btMenu{position:fixed;inset:0;z-index:50;display:flex;align-items:center;justify-content:center;background:rgba(6,8,24,.82);font-family:'Hiragino Kaku Gothic ProN','Noto Sans JP',sans-serif;color:#eef}
#btMenu .box{background:#141a3c;border:2px solid #ffb23f;border-radius:10px;padding:18px 20px;width:min(92vw,420px);box-sizing:border-box}
#btMenu h1{margin:0 0 4px;font-size:20px;color:#ffb23f}
#btMenu p{margin:0 0 14px;font-size:12px;opacity:.8;line-height:1.5}
#btMenu .row{margin:10px 0}
#btMenu .lbl{font-size:12px;opacity:.75;margin-bottom:5px}
#btMenu .opts{display:flex;gap:6px;flex-wrap:wrap}
#btMenu button,#btBar button{font:inherit;cursor:pointer;border-radius:6px;border:1px solid #6d7ad8;background:#22295c;color:#eef}
#btMenu .opts button{flex:1;padding:10px 6px;font-size:14px}
#btMenu .opts button.on{background:#ffb23f;color:#1a1030;border-color:#ffb23f;font-weight:bold}
#btMenu .go{width:100%;margin-top:14px;padding:13px;font-size:17px;font-weight:bold;background:#c4141f;border-color:#ff6b6b}
#btBar{position:fixed;left:0;right:0;top:0;z-index:40;display:none;flex-wrap:wrap;gap:4px;padding:4px 6px;background:rgba(6,8,24,.72);font-family:'Hiragino Kaku Gothic ProN','Noto Sans JP',sans-serif}
#btBar button{padding:6px 8px;font-size:12px}
#btBar button.sys{background:#3a1d3a;border-color:#c06ac0}
#btBar button.on{background:#ffb23f;color:#1a1030}
`;
document.head.appendChild(btCss);
const btMenu = document.createElement('div');
btMenu.id = 'btMenu';
document.body.appendChild(btMenu);
const btBarEl = document.createElement('div');
btBarEl.id = 'btBar';
document.body.appendChild(btBarEl);
function btOpts(label, list, get, set) {
  const row = document.createElement('div'); row.className = 'row';
  row.innerHTML = '<div class="lbl"></div><div class="opts"></div>';
  row.firstChild.textContent = label;
  list.forEach(([v, t]) => {
    const b = document.createElement('button');
    b.textContent = t;
    if (get() === v) b.className = 'on';
    b.onclick = () => { set(v); btShowMenu(); };
    row.lastChild.appendChild(b);
  });
  return row;
}
function btShowMenu() {
  btMenu.innerHTML = '';
  const box = document.createElement('div'); box.className = 'box';
  box.innerHTML = '<h1>ボステスト</h1><p>ボスの部屋からすぐ戦えます。戦闘中は画面の上のボタンで、ボスに好きな技を出させられます。</p>';
  box.appendChild(btOpts('ボス', [['kb', '瓦礫の王'], ['hw', 'ヒステリックウェイブ']], () => BT.boss, (v) => (BT.boss = v)));
  box.appendChild(btOpts('難易度', [[0, 'やさしい'], [1, 'ふつう'], [2, 'むずかしい']], () => BT.diff, (v) => (BT.diff = v)));
  box.appendChild(btOpts('自分', [[true, '無敵'], [false, 'ふつうにダメージ']], () => BT.inv, (v) => (BT.inv = v)));
  const go = document.createElement('button'); go.className = 'go'; go.textContent = 'たたかう';
  go.onclick = () => { try { unlockAudio(); } catch (e) {} btStart(); };
  box.appendChild(go);
  btMenu.appendChild(box);
  btMenu.style.display = 'flex';
}
function btHideMenu() { btMenu.style.display = 'none'; }
function btBar(show) {
  btBarEl.innerHTML = '';
  btBarEl.style.display = show ? 'flex' : 'none';
  if (!show) return;
  (BT.boss === 'hw' ? BT_HW : BT_KB).forEach(([t, f]) => {
    const b = document.createElement('button'); b.textContent = t; b.onclick = (e) => { e.preventDefault(); BT.auto = false; f(); }; btBarEl.appendChild(b);
  });
  const add = (t, f, cls) => { const b = document.createElement('button'); b.textContent = t; b.className = cls || 'sys'; b.onclick = (e) => { e.preventDefault(); f(b); }; btBarEl.appendChild(b); };
  add('おまかせ', () => btAuto());
  add('体力半分(怒り)', () => btRage());
  add(BT.inv ? '無敵:ON' : '無敵:OFF', (b) => { BT.inv = !BT.inv; b.textContent = BT.inv ? '無敵:ON' : '無敵:OFF'; });
  add('メニュー', () => { BT.on = false; btBar(false); goTitle(); btShowMenu(); });
}
// ボタンを押した時に、ゲームのキー入力(スペース・Enter)として拾われないように
btBarEl.addEventListener('touchstart', (e) => e.stopPropagation(), { passive: true });
endIntro();
game.state = 'title';
btShowMenu();
requestAnimationFrame(btTick);
'''

def build_bosstest(s):
    s = rep(s, "<title>ミエグレヒーローズ - STAGE 1 三重重工正門</title>", "<title>[ボステスト] ミエグレヒーローズ</title>")
    s, n = re.subn(r'const INTRO_SRCS = \[[^\]]*\];', 'const INTRO_SRCS = []; // ボステスト:オープニング動画なし', s); assert n == 1
    s = rep(s, "\nloop(); // 全部の準備ができてから動かし始める", UI + "\nloop(); // 全部の準備ができてから動かし始める")
    return s

# ---------- Light ----------
def build_light(f, k, mp4):
    # 中華機版の下準備を外す
    a = k.index('const LITE_SRC = {')
    assert 'const PORT_HANDHELD = true;' in k[:a]
    k = k[a:]
    k = rep(k, "    // 中華機版:Anbernicの文字どおり、右のA=攻撃・下のB=ガード(標準配置では下=0番、右=1番)\n    A: btn(1) || btn(5) || btn(7), // 右のボタン、R1、R2\n    B: btn(0) || btn(4) || btn(6), // 下のボタン、L1、L2\n",
            "    A: btn(0) || btn(5) || btn(7), // A/Cross, R1, R2\n    B: btn(1) || btn(4) || btn(6), // B/Circle, L1, L2\n")
    vid = 'data:video/mp4;base64,' + base64.b64encode(open(mp4, 'rb').read()).decode()
    k = rep(k, 'const INTRO_SRCS = []; // 中華機版はオープニング動画なし', 'const INTRO_SRCS = ["' + vid + '"]; // Light版:オープニングはページに埋め込み')
    a = k.index("  if (game.portMsg) {\n    // 中華機版:ゲームオーバー/クリア画面はAでもう一度\n")
    b = k.index("    return;\n  }\n", a) + len("    return;\n  }\n")
    k = k[:a] + k[b:]
    k = rep(k, "setTimeout(() => {\n  if (typeof introStage !== 'undefined' && introStage !== 'done') endIntro();\n  game.titleGuardUntil = 0;\n}, 50);\n", "")
    k = rep(k, "  if (game.portMsg) drawPortMsg();\n", "")
    k = rep(k, "  game.portMsg = { t: t, s: s, score: game.score };\n", "")
    k = rep(k, "function pollGamepadSafe() { try { pollGamepad(); } catch (e) {} }\n", "")
    k = rep(k, "// 確認用(PCのブラウザで動作を調べる時に使う)\ntry { window.__miegure = { game, keys, restart }; } catch (e) {}\n", "")
    a = k.index('function drawPortMsg() {'); b = k.index('\n}\n', a) + 3; k = k[:a] + k[b:]
    assert 'portMsg' not in k and 'PORT_HANDHELD = true' not in k, [m.start() for m in re.finditer('portMsg', k)]
    k = rep(k, "const GAME_VERSION = '", "const GAME_LIGHT = true; // Light版\nconst GAME_VERSION = '")
    s = f[:f.index('<script>') + 8] + '\n' + k + '\n' + f[f.rindex('</script>'):]
    s = rep(s, '<title>ミエグレヒーローズ - STAGE 1 三重重工正門</title>', '<title>ミエグレヒーローズ Light</title>')
    return s

def stamp(s):
    # 先頭の <!DOCTYPE html> の直後に「自動生成」の印を入れる(DOCTYPEより前に置くと表示モードが変わるので後ろ)
    a = s.index('>', s.lower().index('<!doctype')) + 1
    return s[:a] + '\n' + HEADER.rstrip('\n') + s[a:]

# ---------- アーティファクト用(Claudeのアーティファクトに載せる形) ----------
# 埋め込みの絵と動画を別ファイル(a/フォルダ)に出す。1ファイルに数百個の埋め込みがあると、
# 会社の外の人がアーティファクトを開けないため。納品用(1ファイルのまま)には使わない
DATA_RE = re.compile(r"(['\"])data:(image/(?:webp|png|jpeg|gif)|video/mp4);base64,([A-Za-z0-9+/=]+)\1")
CHUNK = 40  # 1ファイルに入れる絵の数(多すぎると、そのファイルが確認できず社外の人が開けなくなる)

def externalize(s, out_dir):
    # 絵は40個ずつ a/p0.js, a/p1.js … に分けて入れ、本体からは __A[番号] で使う(中身は今まで通り data: のまま)。
    # 動画は大きいのでそのまま a/ にファイルとして出す
    os.makedirs(os.path.join(out_dir, 'a'), exist_ok=True)
    uris, index, files = [], {}, {}
    def sub(m):
        mime, b64 = m.group(2), m.group(3)
        if mime == 'video/mp4':
            raw = base64.b64decode(b64)
            name = 'a/' + hashlib.sha1(raw).hexdigest()[:16] + '.mp4'
            open(os.path.join(out_dir, name), 'wb').write(raw)
            files[name] = len(raw)
            return '"' + name + '"'
        u = 'data:' + mime + ';base64,' + b64
        if u not in index:
            index[u] = len(uris)
            uris.append(u)
        return '__A[' + str(index[u]) + ']'
    s = DATA_RE.sub(sub, s)
    tags = []
    for c in range(0, len(uris), CHUNK):
        name = f'a/p{c // CHUNK}.js'
        body = '(window.__A = window.__A || []);\n' + ''.join(f"__A[{i}] = '{uris[i]}';\n" for i in range(c, min(len(uris), c + CHUNK)))
        open(os.path.join(out_dir, name), 'w', encoding='utf-8').write(body)
        files[name] = len(body)
        tags.append(f'<script src="{name}"></script>')
    i = s.index('<script>')
    s = s[:i] + '\n'.join(tags) + '\n' + s[i:]
    return s, files

def build_artifacts(out_root, intro_src):
    import shutil
    full = rd('index.html')
    kit = rd('handheld/game.js')
    full_art = rep(full, 'const INTRO_SRCS = ["intro.mp4"];', 'const INTRO_SRCS = [' + repr(intro_src).replace("'", '"') + '];') if intro_src else full
    plan = {
        'full': (stamp(full_art), True),
        'gaiden': (stamp(build_gaiden(full)), True),
        'boss-test': (stamp(build_bosstest(full)), True),
        'light': (stamp(build_light(full, kit, LIGHT_INTRO)), True),
    }
    for name, (s, voice) in plan.items():
        d = os.path.join(out_root, name)
        if os.path.exists(d):
            shutil.rmtree(d)
        os.makedirs(d)
        s, seen = externalize(s, d)
        open(os.path.join(d, 'index.html'), 'w', encoding='utf-8').write(s)
        if voice:
            shutil.copytree(os.path.join(ROOT, 'voice'), os.path.join(d, 'voice'))
        print(f'アーティファクト用  {name}: index.html {len(s.encode())//1024:,}KB + 分けたファイル {len(seen)}個 {sum(seen.values())//1024:,}KB')

def main():
    if '--artifact' in sys.argv:
        # python3 tools/build.py --artifact 出力フォルダ [--intro 本編のオープニング動画の場所]
        out = sys.argv[sys.argv.index('--artifact') + 1]
        intro = sys.argv[sys.argv.index('--intro') + 1] if '--intro' in sys.argv else None
        build_artifacts(os.path.abspath(out), intro)
        return
    check = '--check' in sys.argv
    full = rd('index.html')
    kit = rd('handheld/game.js')
    outs = {
        'gaiden/index.html': stamp(build_gaiden(full)),
        'boss-test/index.html': stamp(build_bosstest(full)),
        'light/index.html': stamp(build_light(full, kit, LIGHT_INTRO)),
    }
    bad = 0
    for p, s in outs.items():
        path = os.path.join(ROOT, p)
        old = open(path, encoding='utf-8').read() if os.path.exists(path) else None
        same = old == s
        if check:
            print(('OK  ' if same else 'ちがう') + '  ' + p)
            bad += not same
        else:
            if not same:
                open(path, 'w', encoding='utf-8').write(s)
            print(('そのまま' if same else '作り直した') + '  ' + p + f'  ({len(s.encode())//1024:,}KB)')
    if check and bad:
        sys.exit(1)

if __name__ == '__main__':
    main()
