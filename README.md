# emela-drill

[Emela](https://github.com/emela-lang/emela) の effect と handler を、動かしながら覚えるドリル。
1 本 5〜10 分のレッスンが 9 本ある。どれも 1 つのファイルで、標準ライブラリだけで動く。

Hands-on lessons on effects and handlers in Emela, written in Japanese.

## 用意

Emela 0.29.3 と、Node.js 22 以上が要る。

```sh
curl -fsSL https://emela.dev/install.sh | EMELA_VERSION=0.29.3 sh
git clone https://github.com/Nyanziba/emela-drill
cd emela-drill
emela run lessons/lesson1_handler.emel
```

「こんにちは、Emelaさん」「よっ、Emela」と出れば、準備は終わり。
`emela` が見つからないと言われたら、`$HOME/.emela/bin` を `PATH` に足す。
Windows では `install.sh` が使えないので、[公式の手順](https://docs.emela.dev/start/installation/#windows)で入れる。

## 進め方

`()` や `#{…}` のような、Emela の基本の書き方は説明していない。
Emela が初めてなら、先に [Emela ツアー](https://docs.emela.dev/tour/)の「1. 基本」（5 ページ）を見る。

1. 先頭の説明と、コードを読む
2. 何が出るか、動かす前に予想する
3. `emela run lessons/lesson1_handler.emel` のように動かして、答え合わせをする
4. 末尾の「やってみよう」のとおりに書きかえて、また動かす

「やってみよう」は、1 つ試すごとに元の形に戻してから、次へ進む。戻し方は `git restore lessons`。

「型を見る」と書いてあるときは、エディタで名前の上にマウスかカーソルを置く
（[エディタの用意](https://docs.emela.dev/tools/editors/)。Neovim なら `K` を押す）。
エディタを使わないときは、関数の本体の `{` の前に `uses {}` と書いて動かす（`fn hello() uses {} {` の形）。
足りない effect の名前がエラーに出る。エラーが出なければ、その関数は何も頼まない。

## レッスン

| ファイル | 分かること | 公式のガイド |
|---|---|---|
| [lesson1_handler](lessons/lesson1_handler.emel) | effect は注文の一覧、handler はその中身 | [エフェクトとハンドラ](https://docs.emela.dev/guide/effects/) |
| [lesson2_uses](lessons/lesson2_uses.emel) | `uses` の読み方 | 〃 |
| [lesson3_init](lessons/lesson3_init.emel) | 準備と後片付け | [状態と資源](https://docs.emela.dev/guide/resources/) |
| [lesson4_outer](lessons/lesson4_outer.emel) | handler を重ねる | [エフェクトとハンドラ](https://docs.emela.dev/guide/effects/) |
| [lesson5_suspend](lessons/lesson5_suspend.emel) | 待てる注文と、タスクの交代 | [中断する操作](https://docs.emela.dev/guide/suspend/)、[並行処理](https://docs.emela.dev/guide/concurrency/) |
| [lesson6_state](lessons/lesson6_state.emel) | 値を覚えておく。画面を偽物に替えて試す | [状態と資源](https://docs.emela.dev/guide/resources/) |
| [lesson7_label](lessons/lesson7_label.emel) | 同じ effect の handler を 2 つ使い分ける | [エフェクトのラベル](https://docs.emela.dev/guide/labels/) |
| [lesson8_where](lessons/lesson8_where.emel) | 注文がどの handler に届くか | [エフェクトとハンドラ](https://docs.emela.dev/guide/effects/) |
| [lesson9_plan](lessons/lesson9_plan.emel) | 関数を返す注文 | [型と効果の体系](https://docs.emela.dev/reference/type-system/#節を省略したときの意味) |

書き方・決まり・エラーの番号は、[早見表](effects.md)にまとめてある。

## レッスンを直すとき

```sh
emela fmt --check lessons/*.emel
python3 test/check.py
```

`test/check.py` は、全部のレッスンと「やってみよう」を動かして、出力とエラーの番号を確かめる。
正しい答えは `test/check.py` の中に書いてある。レッスンの文章とは比べないので、直すときは両方を直す。

## ライセンス

[Apache License 2.0](LICENSE)
