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

## サンプルコード

### 緯度経度から直線距離を求める
```python
import math

def haversine(lat1, lon1, lat2, lon2):
    R = 6371.0  # 地球の平均半径 (km)
    
    # 緯度・経度をラジアンに変換
    phi1, phi2 = math.radians(lat1), math.radians(lat2)
    dphi = math.radians(lat2 - lat1)
    dlambda = math.radians(lon2 - lon1)
    
    a = math.sin(dphi / 2)**2 + math.cos(phi1) * math.cos(phi2) * math.sin(dlambda / 2)**2
    c = 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))
    
    return R * c

# 例：東京駅と大阪駅の距離
print(f"{haversine(35.6812, 139.7671, 34.7024, 135.4959):.2f} km")
```

### 日本の陸地からランダムな緯度経度を取得する関数
```python
import random
import geopandas as gpd
from shapely.geometry import Point

# 世界の国境データ（50m中解像度）から日本のポリゴンだけをあらかじめ取得
URL = "https://naciscdn.org/naturalearth/50m/cultural/ne_50m_admin_0_countries.zip"
_world = gpd.read_file(URL)
JAPAN_POLYGON = _world[_world['NAME'] == 'Japan'].geometry.union_all()

def get_random_japan_land_coords(n=1, main_islands_only=False):
    """
    日本の陸地（地上）からランダムな緯度・経度を生成する
    
    Parameters:
        n (int): 生成する座標の数
        main_islands_only (bool): 
            True の場合、北海道〜九州周辺に限定（生成速度が速い）
            False の場合、沖縄・小笠原諸島など日本全域を含める
            
    Returns:
        list of tuple: [(緯度, 経度), ...] のリスト
    """
    if main_islands_only:
        # 北海道〜九州周辺を囲む範囲（海が少なくヒット率が高い）
        min_lat, max_lat = 30.0, 45.6
        min_lon, max_lon = 129.0, 145.9
    else:
        # 日本全域（沖ノ鳥島〜択捉島、与那国島〜南鳥島）
        min_lat, max_lat = 20.4, 45.6
        min_lon, max_lon = 122.9, 154.0

    results = []
    while len(results) < n:
        lat = random.uniform(min_lat, max_lat)
        lon = random.uniform(min_lon, max_lon)
        
        # Shapelyは (経度, 緯度) の順で指定
        if JAPAN_POLYGON.contains(Point(lon, lat)):
            results.append((lat, lon))
            
    return results

# --- 使用例 ---
# 日本の地上からランダムに5地点を取得
coords = get_random_japan_land_coords(n=5, main_islands_only=True)
for i, (lat, lon) in enumerate(coords, 1):
    print(f"地点{i}: 緯度 {lat:.6f}, 経度 {lon:.6f}")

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

