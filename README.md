# アプリ名: Japan_Destinator(ジャパンディスティネーター JD)


----

## 概要:  
```
ユーザーと都道府県を登録した際に日本国内のランダムな座標も登録され、登録した都道府県からその座標までの直線距離が登録されるアプリ
```


----

## 仕様: 

### データベース要素
- ユーザー
- 都道府県
- 国内座標（ランダム）
- 都道府県から座標までの距離
#### **テーブルは1つで管理するため、内部処理のファイルが大きくなります**


### 配列
- 都道府県の都道府県庁所在（緯度、経度のマトリックス）
    * 緯度
    * 経度


### import（暫定）
```python
from peewee import SqliteDatabase
```


### 実行してデバッグするんならインストールしてください
```
pip install geopandas shapely
```


----

## ディレクトリ
```
webapp-G17
 ┣ models
 ┃ ┣ __inti__.py
 ┃ ┣ db.py
 ┃ ┗ JD.py（情報を管理するテーブルです。仕様の方に詳しく載ってます）
 ┣ routes
 ┃ ┣ __init__.py
 ┃ ┣ JD.py（テーブルのCRUD関係のファイル）
 ┃ ┣ form.py（登録する名前をテキストボックスを入力＋都道府県のドロップダウンリストから選択しデータベースへ登録する）
 ┃ ┣ RandomLand.py（日本の陸地からランダムな緯度経度を取得してデータベースへ登録する）
 ┃ ┗ length.py（緯度経度から直線距離を求めてデータベースへ登録する）

> TODO: cssとか次回追加するときに追記するとこ
 ┣ static

> TODO: htmlを次回編集するときにいじるとこ
 ┣ templates
 
 ┣ tests（単体テスト用のファイルをまとめたディレクトリ。routesディレクトリ内同名のファイルに対して実行します）
 ┃ ┣ JD.py
 ┃ ┣ form.py
 ┃ ┣ RandomLand.py
 ┃ ┗ length.py
 ┣ .gitignore
 ┣ .python-version
 ┣ app.py
 ┗ README.md
```


----

## 引用
> TODO: 外部のファイルを使うか使わんか謎なので使ったら追記
- 日本の県庁所在地の緯度経度がまとまっているcsv等のファイル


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
peewee==4.5.3
```


----

## 使い方: usage

> TODO: このリポジトリのアプリを動作させるために行う手順を詳細に書いてください。

```bash
$ python app.py
# Try accessing "http://localhost:8080" in your browser.
```

