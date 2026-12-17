# コーディングルール

## 1. 情報を書く場所のきまり
- **コードには How**: どう実現するかは変数名・関数名・構造そのもので表現する。処理内容をなぞるだけのコメントは書かない。
- **テストコードには What**: 何ができるべきか（仕様・振る舞い）をテスト名とアサーションで示す。
- **コミットログには Why**: 何を変えたかの羅列ではなく、なぜその変更が必要だったかを書く。
- **コードコメントには Why not**: なぜより単純な実装や別案を採らなかったか、避けた落とし穴や制約の理由だけを書く。

## 2. ファイル構成・命名規則
- **モデル (`models/<entity>.py`)**:
  - 1モデル = 1ファイル（単数形・`snake_case`、クラス名は `PascalCase`）。
  - 全モデルで `models/db.py` の `db` を共有し、追加・変更時は `models/__init__.py` の re-export と `MODELS` リストを更新する。
- **ルート (`routes/<entity>.py`)**:
  - 1リソース = 1 Blueprint（`<entity>_bp = Blueprint('<entity>', __name__, url_prefix='/<entities>')`）。
  - 追加時は `routes/__init__.py` の `blueprints` リストに登録する。
- **テンプレート (`templates/`)**:
  - `<entity>_list.html` / `<entity>_add.html` / `<entity>_edit.html` に揃え、`{{ url_for('static', filename='base-style.css') }}` を読み込む。
- **ロジック分離**:
  - 座標生成・距離計算・集計などの処理はルート関数に直接長く書かず、単体テストしやすい関数やモジュールに切り出す。
- **マスタデータ参照**:
  - `data/prefectures.json` などのファイルパスはカレントディレクトリに依存させず、`pathlib.Path(__file__).resolve()` を基準に解決する。

## 3. Python の書き方
- 未使用の import や未定義の変数などのミスは `ruff check` で見つける。引用符や import の順番など、見た目だけの違いは CI で確認しない。
- PEP 8 に準拠する（インデントはスペース4つ、クラス `PascalCase`、関数・変数 `snake_case`、定数 `UPPER_SNAKE_CASE`）。
- 新規・変更する関数には引数と戻り値の型ヒントを付ける。
- 1つの関数は1つの責務に保つ。
- デバッグ用の `print()`、未使用の import、コメントアウトした古いコードを残さない。

## 4. Flask・テンプレートの書き方
- URL は文字列でハードコードせず、Python 側も Jinja2 側も `url_for('<bp>.<endpoint>', ...)` を使う。
- 存在しない ID の取得には `Model.get_or_none(Model.id == item_id)` を使い、見つからなければ一覧ページへリダイレクトする（500 エラーにしない）。
- POST のフォーム値は未入力や型変換失敗（`int` / `float`）を安全に扱い、登録・更新の成功後は `redirect(url_for(...))` で返す（二重送信防止）。
- Jinja2 の自動エスケープを前提とし、ユーザー入力値に `| safe` を使わない。

## 5. Peewee・DB の書き方
- DB 操作は Peewee ORM（`select` / `create` / `get_or_none` / `save`）で行い、生 SQL で迂回しない。
- モデル間の関連は `ForeignKeyField(..., backref='...')` で定義し、単一テーブルにまとめない。
- 緯度・経度・距離は `FloatField`、日時は `DateTimeField` など、集計・グラフ化しやすい適切な型を選ぶ（何でも `CharField` にしない）。
- `models/__init__.py` の `initialize_database()` 以外から本番 DB（`my_database.db`）へ直接接続しない（テスト時の `:memory:` 差し替えを壊さないため）。

## 6. 計算・外部データの扱い
- ランダム座標生成などの反復処理には必ず上限回数を設け、無限ループを防ぐ。
- 距離計算（Haversine 等）では浮動小数点誤差による `asin` / `acos` のドメインエラーを防ぐクランプ処理を入れる。
- 地図ポリゴンなどの外部データは起動時・リクエストごとにネットワーク取得せず、ローカル配置またはキャッシュを使う。

## 7. テスト・CI のきまり
- **Python コード（`.py`）を追加・書き換えたら、必ず対応するテストを `tests/` に追加・更新する。**
  - 新機能の追加: 正常系と主な異常系（未入力・存在しない ID など）のテストを書く。
  - バグ修正: 同じバグが再発しないことを確認するテストを書く。
  - 仕様変更: 既存のテストを新しい仕様に合わせて更新する。
- push 前に次の2つを実行し、エラーがない状態にする。CI でも同じ内容を確認する。
  - `python -m ruff check .`（コードの検査）
  - `python -m pytest tests`（テスト）
- 既存テストに合わせ、各テスト関数の直前に日本語1行コメントで仕様（What）を書く。
- 乱数・現在時刻・外部データに依存する処理はモックや固定値を使い、オフライン環境（GitHub Actions）でも毎回同じ結果で通るようにする。
- 外部ライブラリを追加する場合は、`requirements.txt`・`.github/workflows/ci.yml`・`README.md` を合わせて更新する。

## 8. Git / GitHub のきまり
- **fork 元（`AIT-OOP2-2026/webapp-G00`）には PR・push しない。** PR は `AIT-OOP2-2026/webapp-G17` の `main` 宛てに出す。
- 担当外のファイルへの無関係な変更や一括フォーマット変更を混ぜない。
- `my_database.db` やキャッシュファイルをコミットしない。
