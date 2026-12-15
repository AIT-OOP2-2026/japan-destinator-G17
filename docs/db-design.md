# DB設計書

状態: **案**（テーブルを3つに分けることは、[spec.md](spec.md) の「7. チームで確認すること」で決める）

- DBMS: SQLite（ファイル名: `my_database.db`、Gitには含めない）
- ORM: Peewee
- 主キーの `id` は Peewee が自動で作る

## 1. ER図

```mermaid
erDiagram
    User ||--o{ JapanDestinator : "登録する"
    Prefecture ||--o{ JapanDestinator : "起点になる"

    User {
        int id PK
        string name UK
    }
    Prefecture {
        int id PK
        string name UK
        string capital
        float lat
        float lon
    }
    JapanDestinator {
        int id PK
        int user_id FK
        int prefecture_id FK
        float random_lat
        float random_lon
        float distance_km
        datetime created_at
    }
```

- 1人のユーザーは、登録結果を何件でも持てる。
- 1つの都道府県は、何件の登録結果からでも参照できる。

## 2. テーブル定義

すべての項目を必須（NULL不可）とする。

### User（ユーザー）

ファイル: `models/user.py`

| 項目 | 型 | 制約 | 内容 |
|---|---|---|---|
| id | AutoField | 主キー | |
| name | CharField | 重複不可 | ユーザー名 |

サンプルにある `age` は使わないので削除する。

### Prefecture（都道府県）

ファイル: `models/prefecture.py`

| 項目 | 型 | 制約 | 内容 |
|---|---|---|---|
| id | AutoField | 主キー | |
| name | CharField | 重複不可 | 都道府県名（例: 愛知県） |
| capital | CharField | | 都道府県庁所在地（例: 名古屋市） |
| lat | FloatField | | 所在地の緯度 |
| lon | FloatField | | 所在地の経度 |

### JapanDestinator（登録結果）

ファイル: `models/japan_destinator.py`

| 項目 | 型 | 制約 | 内容 |
|---|---|---|---|
| id | AutoField | 主キー | |
| user | ForeignKeyField | User を参照、`backref='destinations'` | 登録したユーザー |
| prefecture | ForeignKeyField | Prefecture を参照、`backref='destinations'` | 距離の起点 |
| random_lat | FloatField | | ランダム座標の緯度 |
| random_lon | FloatField | | ランダム座標の経度 |
| distance_km | FloatField | | 直線距離（km）。丸めずに保存する |
| created_at | DateTimeField | 初期値は現在日時 | 登録日時 |

`user` と `prefecture` は、DB上では `user_id` と `prefecture_id` という列名になる。

## 3. 初期データ

- `data/prefectures.json` の47件を Prefecture に入れる。`_comment` は都道府県ではないので除く。
- 投入は `models/prefecture.py` の `seed_prefectures()` が行う。`initialize_database()` でテーブルを作った後に呼び出す。
- テスト用 DB でも、`tests/conftest.py` でテーブルを作った後に呼び出す。
- JSON は初期データとしてだけ使う。距離の計算には DB の `lat` と `lon` を使う。
- アプリを何度起動しても47件のままにする。

## 4. データの操作

| 操作 | User | Prefecture | JapanDestinator |
|---|---|---|---|
| 起動 | — | 足りない都道府県を追加 | — |
| ユーザーの登録・編集 | 追加・`name` を更新 | — | — |
| 登録結果の登録 | 同じ名前がなければ追加 | 参照 | 追加 |
| 登録結果の編集 | 同じ名前がなければ追加 | 参照 | `user`、`prefecture`、`distance_km` を更新 |
| 登録結果の一覧 | 参照 | 参照 | 参照 |

登録結果の登録と編集では、User の追加と JapanDestinator の保存を1つのトランザクションで行い、片方だけが保存されないようにする。トランザクションは `JapanDestinator._meta.database.atomic()` で始める。`models/db.py` の `db` を直接使うと、テスト中でも本番の `my_database.db` に接続してしまう。

## 5. 実装時の注意

- **外部キーの検査を有効にする:** SQLite は初期設定では外部キーを検査しない。`models/db.py` の接続に `pragmas={'foreign_keys': 1}` を指定する。
- **古いDBファイルを作り直す:** `create_tables()` は既存テーブルの列を変更しない。モデルを変えたら、各自の `my_database.db` を削除してから起動する。中のデータは消える。
