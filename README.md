# アプリ名: Japan_Destinator(ジャパンディスティネーター JD)

## 作業分担

| 担当 | GitHub | 担当する作業 | 実際に行った作業（PR番号） |
|---|---|---|---|
| A: 都道府県と計算 | @pipipipipiko | 都道府県のデータと一覧画面、ランダム座標、距離計算 | #6、#12 |
| B: ユーザーと全体 | @k20073kk | ユーザーの一覧・登録・編集画面、ホーム、CSS、サンプルの削除 | #1、#11 |
| C: 登録結果 | @Mr-711-ait | 登録結果の一覧・登録・編集画面 | #2、#3、#5、#10 |
| リーダー | @suzuuuuu09 | 役割分担、開発のサポート、レビュー、マージ、ドキュメントの更新 | #4、#7、#8、#9、#13 |

各自でGitHubのユーザー名を記入し（公開リポジトリのため氏名は書かない）、PRがマージされたら「実際に行った作業」に内容とPR番号を追記してください。
担当ファイル、完了条件、進める順番は [docs/spec.md](docs/spec.md) にあります。


----

## 概要:  
```
ユーザーと都道府県を登録した際に日本国内のランダムな座標も登録され、登録した都道府県からその座標までの直線距離が登録されるアプリ
```


----

## 仕様: 

画面と動作の決まりは [docs/spec.md](docs/spec.md)、テーブルの設計は [docs/db-design.md](docs/db-design.md) にまとめています（どちらも現在は案です）。
コードの書き方は [docs/coding-rules.md](docs/coding-rules.md) に従います。


----

## ディレクトリ

完成時の構成です。まだ作っていないファイルも含みます。

```
.
├── .github/
│   ├── PULL_REQUEST_TEMPLATE.md
│   └── workflows/
│       └── ci.yml                 # GitHub Actions CI（ruff と単体テスト）
├── data/
│   ├── prefectures.json           # 都道府県庁所在地の緯度経度
│   └── japan_land.geojson         # 日本の陸地の地図データ
├── docs/
│   ├── spec.md                    # 仕様と作業分担
│   ├── db-design.md               # DB設計書
│   ├── coding-rules.md            # コーディングルール
│   └── ops/                       # レビューとCIの運用手順
├── models/
│   ├── __init__.py
│   ├── db.py                      # データベース接続
│   ├── user.py                    # ユーザー
│   ├── prefecture.py              # 都道府県
│   └── japan_destinator.py        # 登録結果（座標と距離）
├── routes/
│   ├── __init__.py
│   ├── user.py                    # ユーザーの一覧・登録・編集
│   ├── prefecture.py              # 都道府県の一覧
│   ├── japan_destinator.py        # 登録結果の一覧・登録・編集
│   ├── random_land.py             # 日本の陸地からランダムな座標を選ぶ
│   └── length.py                  # 2点間の直線距離を計算する
├── static/
│   └── base-style.css
├── templates/
│   ├── index.html
│   ├── user_list.html
│   ├── user_add.html
│   ├── user_edit.html
│   ├── prefecture_list.html
│   ├── japan_destinator_list.html
│   ├── japan_destinator_add.html
│   └── japan_destinator_edit.html
├── tests/                         # 単体テスト
├── .gitignore
├── .python-version
├── app.py
├── requirements.txt
├── ruff.toml                      # ruff（コードの検査）の設定
└── README.md
```


----

## 引用
- 都道府県庁所在地の緯度経度（`data/prefectures.json`）: [三菱電機の資料 59ページ](https://dl.mitsubishielectric.co.jp/dl/ldg/wink/ssl/wink_doc/m_contents/wink/SHO_IB/e770z928h23.pdf#page=59)

- 日本の陸地の地図データ（`data/japan_land.geojson`、追加予定）: 出典 地球地図日本。[dataofjapan/land](https://github.com/dataofjapan/land) の `japan.geojson` を使用


----

## アピールポイント

> TODO: 提出前になにかしら書く
この部分に、発表に替わる内容を書きます。
アプリケーション動作のサンプル動画などを貼り付けられると良いです。
※動画の貼り付けは、GIFアニメーションなどでも可です。


----

## 動作条件: require

> TODO: 最終的に書く

```bash
python 3.14 or higher

# python lib
Flask==3.1.3
geopandas==1.2.1
peewee==4.5.3
pytest==9.2.0
ruff==0.17.7
```

---

## 依存関係のインストール

`requirements.txt` に必要なライブラリをまとめているので、以下のコマンドでまとめてインストールしてください。

```sh
pip install -r requirements.txt
```

----

## 使い方: usage

> TODO: このリポジトリのアプリを動作させるために行う手順を詳細に書いてください。

```bash
$ python app.py
# Try accessing "http://localhost:8080" in your browser.
```

