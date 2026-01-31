# htmx-dojo

HTMX の習得を最優先にした練習プロジェクトです。  
バックエンドに **FastAPI**、画面は **サーバーレンダリングと HTML フラグメント**で組み立て、**HTMX のみ**で SPA に近い体験を実現します。

## 概要

### このプロジェクトでできること

1 画面で次の操作ができます。

* **ToDo 一覧**：検索・絞り込み（未完了 / 完了）
* **追加**：フォーム送信で一覧の先頭または末尾に差し込み
* **完了/未完了の切り替え**：ボタン 1 つで該当行だけ更新
* **インライン編集**：行を「表示」と「編集フォーム」で切り替え
* **削除**：確認 UI のあと、該当行を削除
* **バリデーション**：空文字などを **リロードなし**で表示
* **URL 同期**：検索条件やフィルタを URL に反映し、戻る・進むで復元
* **ローディング表示**：通信中のみスピナーを表示
* **（任意）** 無限スクロールまたは「もっと読み込む」

### 習得できる HTMX のポイント

この題材で一通り扱えます。

* `hx-get` / `hx-post` / `hx-put` / `hx-delete`
* `hx-target` / `hx-swap`（行の差し替え、append など）
* `hx-trigger`（入力に応じた検索、遅延、キーイベント）
* `hx-include`（検索条件などをリクエストに含める）
* `hx-indicator`（通信中の UI）
* `hx-confirm`（削除確認）
* `hx-push-url`（URL の更新）
* `hx-boost`（リンク・フォームの段階的な HTMX 化）
* **発展**：ポーリング（`every 5s`）や SSE/WebSocket（リアルタイム更新）

### 学習のゴール

* HTMX の主要機能（`hx-get/post/put/delete`, `hx-target`, `hx-swap`, `hx-trigger`, `hx-push-url`, `hx-indicator` など）を一通り使えるようになる
* JSON API ベースの SPA ではなく、**HTML を返すサーバー駆動の UI** の考え方に慣れる
* ページ遷移なしでサーバー側で UI を組み立てる体験を得る

---

## ディレクトリ構成

以下の構成を想定しています（必要に応じて変更可能です）。

```text
htmx-dojo/
├─ app/
│  ├─ main.py
│  ├─ templates/
│  │  └─ todos/
│  │     ├─ page.html      # 全体レイアウト
│  │     ├─ _form.html     # 追加フォーム・エラー表示
│  │     ├─ _list.html     # 一覧部分
│  │     ├─ _row.html      # 1 行（表示用）
│  │     └─ _edit_row.html # 1 行（編集用）
│  └─ static/
│     └─ app.css
├─ tests/
├─ requirements.txt
└─ README.md
```

## 技術スタック

* **バックエンド**: FastAPI
* **テンプレート**: Jinja2
* **フロントエンド**: HTMX
* **CSS**: 任意（まずは最小限で問題ありません）

---

## 実装の流れ

### 最小スコープ（まずここまで）

#### Step 0: 土台

* FastAPI + Jinja2 で、HTMX を使わない「通常のサーバーレンダリング」の ToDo を作成する
* 一覧表示と追加（POST でフルリロード）まででよい

**このステップの目的**：HTMX 導入前後の違いを比較できる状態にしておくこと。

#### Step 1: 追加の HTMX 化（最初の成功体験）

* 追加フォームに `hx-post="/todos"` を付ける
* 成功時は **新しい 1 行（部分 HTML）だけ**返し、一覧の先頭または末尾に差し込む
  * 例：`hx-target="#todo-list"` + `hx-swap="afterbegin"`

#### Step 2: 完了の切り替え（行だけ更新）

* 各行のボタンに `hx-patch="/todos/{id}/toggle"`（POST でも可）を付ける
* サーバーは **更新後の 1 行分の HTML** を返す
* `hx-target="closest li"` で行単位で差し替える

#### Step 3: インライン編集（表示 ↔ 編集フォームの切り替え）

* 「編集」クリックで `hx-get="/todos/{id}/edit"` を呼び、行を編集フォームに差し替える
* 「保存」で `hx-put="/todos/{id}"` を送り、行を表示モードに戻す（更新済み HTML を返す）

#### Step 4: バリデーションをリロードなしで表示

* タイトルが空のときは 422 相当で **フォーム部分だけ**のエラー表示 HTML を返す
* `hx-target="closest form"` でフォーム内にエラーを表示する

### 中スコープ（HTMX の利点を実感する）

#### Step 5: 検索（入力のたびに一覧だけ更新）

* 検索用 input に `hx-get="/todos"` と `hx-trigger="keyup changed delay:300ms"` を付ける
* `hx-target="#todo-list"` で一覧だけ差し替える
* `hx-push-url="true"` で `?q=...` を URL に反映する

#### Step 6: フィルタ（未完了/完了）の URL 同期

* ラジオまたはタブで `hx-get="/todos?status=..."` を呼ぶ
* 一覧部分だけ更新する
* ブラウザの戻る・進むで検索条件が復元される

#### Step 7: ローディング表示

* スピナー用の要素を用意し、`hx-indicator="#spinner"` を指定する
* 通信中のみ表示されることを確認する

#### Step 8: 削除（確認のうえ行を削除）

* 削除ボタンに `hx-delete="/todos/{id}"` と `hx-confirm="削除しますか？"` を付ける
* 成功時は空レスポンスと `hx-swap="delete"`、または削除後の行用 HTML を返す

### 発展スコープ（習得すると応用力が伸びる）

* 「もっと読み込む」でページング（ボタンで次のページを append）
* `hx-boost="true"` でリンク遷移も部分更新に寄せる（段階的な移行）
* ポーリングで他端末の更新を反映：`hx-get="/todos/fragment"` + `hx-trigger="every 5s"`
* SSE でリアルタイム更新（FastAPI の StreamingResponse を利用）

---

## 実装の指針（HTMX 習得が目的のため重要）

* **JSON API は作らない**：返すのは原則として HTML（フルページまたは部分）
* **テンプレートを役割ごとに分割する**
  * `todos/page.html` … 全体
  * `todos/_list.html` … 一覧部分
  * `todos/_row.html` … 1 行（表示）
  * `todos/_edit_row.html` … 1 行（編集）
  * `todos/_form.html` … 追加フォームとエラー表示
* **1 アクション ＝ 1 エンドポイント ＝ 1 部分テンプレートの返却**に揃えると習得が早い

---

## マイルストーン

### Phase 0: ベースライン（HTMX なし）

* [ ] 一覧表示（GET）
* [ ] 追加（POST、フルリロード）

**目的**：HTMX 導入前の比較対象を作る。

### Phase 1: HTMX の基本

* [ ] 追加の HTMX 化（`hx-post` + `hx-swap`）
* [ ] 完了の切り替え（行だけ差し替え）
* [ ] インライン編集（表示 ↔ 編集フォームの差し替え）
* [ ] バリデーションを部分更新で表示

### Phase 2: UX とハイパーメディア

* [ ] 検索（`hx-trigger="keyup delay:300ms"`）
* [ ] フィルタ（未完了/完了）
* [ ] URL 同期（`hx-push-url="true"`）
* [ ] ローディング表示（`hx-indicator`）
* [ ] 削除確認（`hx-confirm`）

### Phase 3: 発展（任意）

* [ ] 「もっと読み込む」でページング（append）
* [ ] ポーリング（`every 5s`）または SSE でリアルタイム更新
* [ ] `hx-boost` でリンク遷移も段階的に HTMX 化

---

## 開発手順

> プロジェクトはこれから構築するため、実行コマンドは順次追記します。  
> まずは「動く最小構成」を優先します。

想定している手順は次のとおりです。

1. venv の作成
2. FastAPI の起動
3. テンプレート（Jinja2）の導入
4. `page.html` への HTMX の追加
5. 「追加がリロードなしで動く」ところまで実装

---

## 参考リンク

* [HTMX Docs](https://htmx.org/docs/)
* [HTMX Reference](https://htmx.org/reference/)
* [FastAPI 公式ドキュメント](https://fastapi.tiangolo.com/)
* [FastAPI 入門 - アプリケーションの概要とディレクトリ](https://zenn.dev/sh0nk/books/537bb028709ab9/viewer/96a124)（構成の参考）

---

## 補足

* このプロジェクトで最も重要なのは **「HTML を返す」** という設計です。
* エンドポイントは、**画面全体** か **部分テンプレート（フラグメント）** のどちらかを返す形に寄せると理解しやすくなります。
* 「1 アクション ＝ 1 エンドポイント ＝ 1 フラグメント返却」を意識すると習得が早くなります。

---

Happy hacking. 🥋
