# effect と handler の早見表

Emela 0.29.2 の仕様から、よく使う所を抜き出したもの。[ ] は仕様書の節の番号。
くわしくは[公式のガイド](https://docs.emela.dev/guide/effects/)と、
[仕様書の 8 章](https://github.com/emela-lang/emela/blob/v0.29.2/spec/language/08-effects.md)（英語）。

## 1. 書き方

| 書き方 | 意味 | 節 |
|---|---|---|
| `effect Log { fn write(text: String) -> () }` | 頼めること（注文）の一覧 | 8.1 |
| `suspend fn read() -> Int` | 待つかもしれない注文 | 8.1 |
| `fn buy(item: String) -> Int fails Closed` | 失敗するかもしれない注文（下の例） | 8.1 |
| `log <- Log` | この行から { } の終わりまで、Log を log と呼ぶ | 8.2 |
| `log.write("a")` | 注文する | 8.2 |
| `with Quiet { … }` | { } の中の注文を Quiet が受ける。全体の値は { } の値 | 8.3 |
| `with quiet = Quiet { … }` | 名前を付ける。`quiet.write(…)` と書いた注文だけが届く | 8.3 |
| `handler Quiet: Log { fn write(text) { () } }` | 注文の中身。型は effect から決まるので書かない | 8.4 |
| `handler Titled(title: String): Log { … }` | 持ち物のある handler。`self.title` で見る | 8.4 |
| `init(title: String) { Self(title:) }` | with に入るとき 1 回。持ち物をそろえる | 8.4 |
| `release { … }` | with を出るとき 1 回 | 8.4 |
| `suspend fn read(resume) { resume(42) }` | 待てる注文の中身。`resume(答え)` で、頼んだ側が続きへ進む | 8.4 |
| `layer Usual { Process, Direct }` | いつも並べる handler をまとめる。カンマか改行で区切る | 8.5 |
| `State.run(0, \|\| 仕事)` | 書き換えられる値を用意する。(答え, 最後の値) を返す | 8.8 |
| `\|\| 式` | 何も受け取らない、名前の無い関数。( ) を付けて呼んだときに、初めて動く | 6.1 |
| `Task.both(f, g)` | 2 つの関数をタスクとして始めて、両方終わるまで待つ | 11.4 |
| `effect MapSolver of Solver` | Solver と同じ注文を持つ、別の effect（label） | 8.9 |
| `with MapSolver by Direct { … }` | MapSolver の係を Direct に決める | 8.9 |
| `with MapSolver { … }` | { } の中の Solver の注文を、MapSolver の係に回す | 8.9 |

失敗する注文の例。

```emela
error Closed

effect Store {
  fn buy(item: String) -> Int fails Closed
}

handler Holiday: Store {
  fn buy(_) { fail Closed }
}

# 頼む側は、失敗したときの代わりの答えを escape で書く。
fn price() -> Int {
  store <- Store
  store.buy("りんご") escape { Closed -> 0 }
}
```

## 2. 決まり

**届く先**

1. 注文は、呼んだ場所から見て、その effect のいちばん内側の handler に届く。[8.2] レッスン 4・8
2. handler の中から頼む注文は、外側の with か、同じ with に並べた handler に届く。
   だから、同じ effect を頼むと、自分の 1 つ外の handler に届く。[8.3・14.2] レッスン 3・4
3. 同じ effect の handler をカンマで並べると、あとの物だけが残る。先の物は init も動かない。
   警告は出ない。`quiet = …` や `MapSolver by …` の形で並べた物は、どれも残る。[8.3] レッスン 4
4. 違う effect の handler は、同じ with に並べれば、どちらを先に書いても、片方がもう片方を使える。
   `with Titled(title: "日誌"), Process { … }` でも、Titled は Process の Console を使える。[8.3] レッスン 3

**uses の数え方**

5. 関数の uses は、中で頼む effect と、中で呼ぶ関数の uses を合わせた物。
   with で受けた分は消えて、その handler が使う分が増える。[8.3・9.4] レッスン 2
   引数で受け取った関数の分は、with で受けても消えない。消すには、その引数の型に `uses { Log }` と書く。
6. main の uses は、空にする。残ってよいのは Async と ProcessHost だけ（このページの 4 の表）。[8.3]
7. 注文の引数や答えの型に書いた `fn(…) -> …` は、uses を書かなければ「何も頼まない関数」。[8.1] レッスン 9

**handler にできないこと**

8. 注文の中身は、effect に書いていない失敗を起こせない。
   だから handler を替えても、注文する側の失敗は増えない。[8.4]
   init は別で、失敗してもよい。その失敗は、with を書いた所に出る。[14.2]
9. `fn` の注文の中では待てない。待つなら effect の側を `suspend fn` にする。[8.1] レッスン 5
10. 持ち物は書き換えられない。覚えるには State を使う。[8.8] レッスン 6
11. `resume` は 1 回だけ。2 回呼ぶと、プログラムがその場で終わる。[8.4] レッスン 5
    `resume` は、無くす方向で[話し合われている](https://github.com/emela-lang/emela/issues/1078#issuecomment-8002968795)。
    無くなると、`suspend fn` も最後の値がそのまま答えになる。

**準備と後片付け**

12. カンマで並べた handler の init は、書いた順に動く。ただし、ほかの handler を使う物は、その handler のあと。
    release は、init の逆の順に動く。[14.2]
13. release は、ふつうに終わっても、失敗でも、panic でも動く。
    動かないのは、Ctrl-C で止めたときと、init が最後まで行かなかった handler。[14.2] レッスン 3

## 3. エラーの番号

| 番号 | 意味 | 直し方 |
|---|---|---|
| E4301 | その effect を受ける handler が無い | with で用意する。`uses` を書いた関数なら、そこへ足す |
| E4301（expected `uses {}` と出たとき） | 「何も頼まない関数」と決めた所で頼んだ | その関数の中で頼まないようにするか、型に `uses { Console }` などを足す |
| E4001 | effect にある注文のうち、handler に書いていない物がある | 足りない注文を書く |
| E4004 | effect と handler で、suspend の有無が違う | effect の側に合わせる |
| E4005 | `Titled(…)` や `Self(…)` を、書けない所に書いた | `Titled(…)` は with に並べる。`Self(…)` は init の中だけ |
| E4006 | 持ち物があるのに init が無い | `init(…) { Self(…) }` を書く |
| E4101 | 同じ with の handler が、おたがいに相手を必要としている | 片方を、相手を使わない形に直す |
| E4102 | layer の中に、同じ effect の handler が 2 つある | 片方を消すか、`with Usual, Coarse(group: 3) { … }` のように layer のあとに並べる |
| E4104 | handler に付ける ( ) の有無が、init と合わない | init に引数があれば `Titled(title: "日誌")` と渡す。無ければ、( ) を取るか、`init(title: String) { … }` を書く |
| E4303 | `fn` の注文の中で待った。待てる effect（`Clock` など）を使う関数を呼んだだけでも出る | effect の側を `suspend fn` にする。待たないなら、注文の中に `clock.now()` と直接書く |
| E4404 | `x <- E` の x を、値として渡した | 渡さずに、使う関数の中で `x <- E` と書く |
| E3201 | 書いていない失敗を起こした | `escape` で受けるか、その注文や関数に `fails` を足す |
| W4401 | `x = use E` は古い書き方 | `x <- E` と書く |

## 4. 型に出てくる、自分で書いていない effect

| 名前 | 意味 |
|---|---|
| Async | あとで再開されることがある。本物の時計や `Task` を使うと付く。実際には待たなくても付く |
| ProcessHost | OS のプログラムとして動くこと。ファイル・引数・標準入力などの、本物の handler を使うと付く |
| External | C や JS で書いた関数を、handler の外で呼んでいる |

`Process` は時計もファイルもまとめた物なので、`with Process { … }` と書くと Async と ProcessHost が付く。
表の 3 つは、どれも受ける handler を書けない。

## 5. 公式の文書の言葉

| このドリル | ガイド | 仕様書 |
|---|---|---|
| 注文 | 操作 | operation |
| 頼む | 呼ぶ | call |
| 受ける、用意する | 供給する | provide |
| 持ち物 | フィールド | field |
| 待つ | 中断する | suspend |
| 失敗 | エラー | error |
| 係 | 担い手 | provider |
