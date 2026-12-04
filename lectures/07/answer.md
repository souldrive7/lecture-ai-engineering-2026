# 第7回 解答

## 演習

<!-- アカウント ID・メールアドレス・トークン・パスワード・画面の URL は書かないでください。`aws sts get-caller-identity` の `Arn` にはメールアドレスが含まれるので貼りません。plan は、problem.md の STEP 3 の手順 5 のコマンド（`terraform show -no-color day7.tfplan | sed ...`）の結果から貼ります。終わらなかった STEP は、空欄のままでかまいません。 -->

- STEP 3 の plan の最後の行：`Plan: 36 to add, 0 to change, 0 to destroy.`
- STEP 3 の plan のうち、`aws_lambda_function.chat` のブロック（`# aws_lambda_function.chat will be created` の行から、対応する `}` まで）：

```text
  # aws_lambda_function.chat will be created
  + resource "aws_lambda_function" "chat" {
      + architectures                  = (known after apply)
      + arn                            = (known after apply)
      + code_sha256                    = (known after apply)
      + filename                       = "./.build/chat_lambda.zip"
      + function_name                  = "simplechat-chat"
      + handler                        = "index.lambda_handler"
      + id                             = (known after apply)
      + invoke_arn                     = (known after apply)
      + last_modified                  = (known after apply)
      + memory_size                    = 128
      + package_type                   = "Zip"
      + publish                        = false
      + qualified_arn                  = (known after apply)
      + qualified_invoke_arn           = (known after apply)
      + region                         = "us-east-1"
      + reserved_concurrent_executions = -1
      + response_streaming_invoke_arn  = (known after apply)
      + role                           = (known after apply)
      + runtime                        = "python3.14"
      + signing_job_arn                = (known after apply)
      + signing_profile_version_arn    = (known after apply)
      + skip_destroy                   = false
      + source_code_hash               = "97za2F2JQ5p2DkQFhVZZKgsRebHPG5rElraaqnXIPoM="
      + source_code_size               = (known after apply)
      + tags_all                       = {
          + "Environment" = "Dev"
          + "ManagedBy"   = "Terraform"
          + "Project"     = "simplechat"
        }
      + timeout                        = 30
      + version                        = (known after apply)

      + environment {
          + variables = {
              + "MODEL_ID"                = "us.amazon.nova-lite-v1:0"
              + "SHARED_BEDROCK_ROLE_ARN" = "arn:aws:iam::<ACCOUNT_ID>:role/simplechat-shared-bedrock"
            }
        }

      + ephemeral_storage (known after apply)

      + logging_config (known after apply)

      + tracing_config (known after apply)
    }
```

- STEP 4 の apply の最後の行：`Apply complete! Resources: 36 added, 0 changed, 0 destroyed.`
- STEP 4 の `cloudfront_distribution_id`：`E3PB1HOA0AYOZX`
- STEP 5 のログイン前の API の結果（`curl` の 1 行目）：`HTTP/2 401`（本文は `{"message":"Unauthorized"}`）
- STEP 5 の Lambda のログ（STEP 5 の手順 7 のコマンドで表示された行）：

```text
2026-12-04T16:13:43.335000+00:00 2026/12/04/[1]589827e0eb6443a08082e98716a64749 Processing message: LoRAとは何ですか？一文で
2026-12-04T16:13:43.335000+00:00 2026/12/04/[1]589827e0eb6443a08082e98716a64749 Using model: us.amazon.nova-lite-v1:0
2026-12-04T16:13:44.860000+00:00 2026/12/04/[1]589827e0eb6443a08082e98716a64749 Switching to the shared Bedrock role (temporary, for lecture 7): <共有ロールのARN>
2026-12-04T16:13:46.165000+00:00 2026/12/04/[1]589827e0eb6443a08082e98716a64749 Bedrock response: {"output": {"message": {"content": [{"text": "LoRA (Low-Rank Adaptation) は、大規模言語モデルのパラメータを調整する効率的な方法を提供する技術です。"}], "role": "assistant"}}, "stopReason": "end_turn", "usage": {"inputTokens": 9, "outputTokens": 35, "totalTokens": 44, "cacheReadInputTokenCount": 0, "cacheWriteInputTokenCount": 0}}
```

- 気づき・疑問：
  - STEP 1 で `aws bedrock-runtime converse` を試すと `ThrottlingException（Too many tokens per day）` となり、自分のアカウントではまだ Bedrock を使えなかった。アプリ側はログの `Switching to the shared Bedrock role` のとおり共有ロールへ自動で切り替わり、画面からは問題なく回答が返った。
  - 共有ロールへの切り替えでは、最初の呼び出しが自分のアカウントでの失敗とリトライを挟む。そのため 1 回目の応答は 5〜6 秒と遅く、2 回目以降は 0.4〜0.7 秒程度になった。
  - 401 は API Gateway の Cognito オーソライザーが返しており、Lambda のログには何も出ない。認証の失敗とアプリの失敗を、ログの有無で切り分けられることがわかった。
  - 普段は AzureML 上でモデルを扱っており、インフラは用意された環境を使う側だった。今回、画面・認証・API・推論を自分で plan から組み立て、どの層が誰を通しているかを目で確かめたことで、マネージドサービスが裏で何を肩代わりしているかが具体的に見えた。

## 宿題

<!-- 基礎・実装・発展1・発展2の順に進め、できたところまで書いて提出します。 -->

- どこまで進んだか：基礎 / 実装 / 発展1 / 発展2（2-1・2-2 まで）
- やったこと：
  - 基礎：初回デプロイ、画面からのログインと質問、未ログインの API が 401 になることの確認、ログの確認、月額試算。
  - 実装：`model_id` を `nova-lite` から `nova-micro` に変えて再デプロイし、同じ質問で比べてから元に戻した。
  - 発展1：Lambda の接続先を Gemini API（`gemini-3.5-flash-lite`）に変え、API キーは Secrets Manager で渡した。確かめたあと元に戻した。
  - 発展2：エイリアス `live` を経由する構成にし、2-1 でカナリア→切り替え→切り戻し、Terraform を通さない切り戻しとそのずれの解消を行った。2-2 では同じ流れを AI に行わせ、3 か所で承認した。
- 基礎の記録（動作・公開範囲・構成・月額試算。実装・発展1・発展2 は下の欄に書きます）：
  - 動作：2026-12-04 16:13 UTC に画面から「LoRAとは何ですか？一文で」と送り、回答が返った。ログでは `Using model: us.amazon.nova-lite-v1:0`、`usage` は入力 9・出力 35 トークン、`stopReason` は `end_turn`。同じ回の CLI 呼び出しの `REPORT` は `Duration: 5680.69 ms`（`Init Duration: 363.33 ms`、Max Memory Used 92 MB）。
  - 公開範囲：画面（CloudFront）の URL は誰でも開けるが、ログインできるのは `allowed_emails` の 1 アドレスだけで、サインアップの画面はない。API（`/prod/chat`）は Cognito のトークンがないと 401 を返し、Lambda は呼ばれない。S3 は一般公開を禁止しており、CloudFront の OAC からだけ読める。ログインしないと、質問の送信も回答の取得もできない。
  - 構成（`terraform state list` から）：
    - 画面の配信：`aws_cloudfront_distribution.website`、`aws_cloudfront_origin_access_control.website`
    - 画面ファイルの保存：`aws_s3_bucket.website`、`aws_s3_bucket_policy.website`、`aws_s3_bucket_public_access_block.website`、`aws_s3_object.*`
    - 利用者の認証：`aws_cognito_user_pool.chatbot`、`aws_cognito_user_pool_client.chatbot`、`aws_cognito_user.allowed[0]`
    - API の入口：`aws_api_gateway_rest_api.chatbot`、`aws_api_gateway_authorizer.cognito`、`aws_api_gateway_method.chat_post`、`aws_api_gateway_integration.chat_post`、`aws_api_gateway_stage.prod` など
    - アプリの処理：`aws_lambda_function.chat`、`aws_iam_role.chat_lambda`、`aws_lambda_permission.api_gateway`
    - 回答の生成：`aws_iam_role_policy.chat_lambda_bedrock`（`bedrock:InvokeModel`・`InvokeModelWithResponseStream`・共有ロールの `sts:AssumeRole`）
    - ログ：`aws_cloudwatch_log_group.chat_lambda`（保持 7 日）
  - 月額試算（推論のみ。無料利用枠を引く前）：
    - 前提：利用者 100 人 × 1 日 10 回 × 20 日 = 20,000 回/月
    - 1 回あたりのトークン数：ログの実測値（入力 9・出力 35）
    - 単価（Nova Lite）：入力 $0.06 / 100 万トークン、出力 $0.24 / 100 万トークン
    - 計算：20,000 ×（9 × 0.06 + 35 × 0.24）/ 1,000,000 ≒ **$0.18/月**
    - 補足：会話を続けると、それまでの履歴が入力に積み上がる。1 回あたり入力 500・出力 300 と置くと、20,000 ×（500 × 0.06 + 300 × 0.24）/ 1,000,000 ≒ **$2.04/月**。推論より、Lambda・API Gateway・CloudFront の固定的な料金と、発展1 のシークレット（$0.40/月）のほうが目立つ規模である。
- AI ツールを使った箇所と、自分で確かめた範囲：
  - AI（Claude）を使った箇所：発展1 の `index.py`・`lambda.tf` の改修案、発展2 の Terraform 変更の作成、Codespaces のターミナルでのコマンド実行、ログの集計、この answer.md の下書き。2-2 は手順どおり AI に作業させた。
  - 自分で確かめた範囲：AWS へのログイン（SSO の承認）、各段階で AI が示した plan の件数・変わるリソース・削除や置き換えの有無の確認、2-2 の 3 か所の承認判断、画面からのログインと質問、回答の中身の確認。
- 気づき・疑問：
  - plan の件数を先に予想しておき、一致したときだけ apply する運用にすると、想定外の削除や置き換えにすぐ気づける。金融機関の変更管理で求められる「事前に影響範囲を示し、承認を得てから反映する」流れを、plan と apply がそのまま形にしていると感じた。
  - 月額試算では、推論の料金が 1 か月で数十セントから 2 ドル程度に収まった。モデルの単価より、常時かかる周辺サービスやシークレットの保管料のほうが効くことがわかり、試算は「どのモデルか」より「どれだけの規模で常時動かすか」で決まると理解した。
  - 研究で予測確率の較正や不確実性を扱っている立場から見ると、カナリアの判定は標本の少なさが気になった。2-1 では Green が 60 回中 8 回、2-2 では 30 回中 3 回しか呼ばれていない。中央値やエラー 0 件をそのまま比べるのは危うく、本来は件数に応じた信頼区間や逐次検定で「まだ判断できない」を出せる基準にすべきだと考えた。
  - 疑問：共有 Bedrock への切り替えのように、アカウントの状態でアプリの動きが変わる仕組みは、本番ではどう監視すべきか。今回はログの `Switching` の行でしか気づけなかった。

### 実装 の記録

<!-- 実装まで進んだら書きます。 -->

- 変更したところと理由：`terraform.tfvars` の `model_id` を `us.amazon.nova-lite-v1:0` から `us.amazon.nova-micro-v1:0` に変えた。より安いテキスト専用モデルで、同じ質問への回答の質と速さがどう変わるかを確かめるためである。共有 Bedrock でも使える Nova の範囲で選んだ。
- plan の差分（最後の行と、変わるリソース）：`Plan: 0 to add, 1 to change, 0 to destroy.`。変わるのは `aws_lambda_function.chat` の環境変数 `MODEL_ID`（`"us.amazon.nova-lite-v1:0" -> "us.amazon.nova-micro-v1:0"`）だけで、update in-place だった。
- 変更の前後の結果（同じ質問での違い）：質問は「What is LoRA? Answer in one sentence.」。
  - 変更前（nova-lite）：入力 10・出力 21 トークン。回答は「LoRA stands for Low-Rank Adaptation, a technique used for fine-tuning large language models.」。
  - 変更後（nova-micro）：入力 10・出力 36 トークン。回答は「LoRA, or Low-Rank Adaptation, is a technique for efficiently fine-tuning large neural networks by adapting only a low-rank subspace of the model's parameters.」。
  - micro のほうが説明が具体的で長かった。応答時間は、共有ロールへの切り替えを含む 1 回目が 4553 ms、2 回目が 479 ms だった。1 回の比較では、モデル差より切り替えとコールドスタートの影響のほうが大きい。
- 戻し方と、戻した結果：`terraform.tfvars` の `model_id` を `nova-lite` に手で書き戻した（Git 管理外なので `git restore` では戻らない）。plan（`0 to add, 1 to change, 0 to destroy`、`MODEL_ID` が micro → lite）を確かめてから apply した。apply は 21 秒で `Apply complete! Resources: 0 added, 1 changed, 0 destroyed.`、その後の `terraform plan` は差分なし（`-detailed-exitcode` が 0）。
  - 失敗の記録：最初は `/usr/bin/time` で計測しようとしたが、Codespace に入っておらず、戻しの apply が実行されなかった。ログの `Using model:` が `nova-micro` のままだったことで気づき、bash の `date` で計測し直した。

### 発展1 の記録

<!-- 発展1 まで進んだら書きます。API キーは書きません。 -->

- 接続先と、使ったモデル：Gemini API（Google AI Studio の無料枠）、`gemini-3.5-flash-lite`
- API の仕様（認証・リクエストとレスポンスの形）：
  - 呼び出し先：`POST https://generativelanguage.googleapis.com/v1beta/models/gemini-3.5-flash-lite:generateContent`
  - 認証：ヘッダー `x-goog-api-key`
  - リクエスト：`{"contents":[{"role":"user","parts":[{"text":"..."}]}], "generationConfig":{"maxOutputTokens":512,"temperature":0.7,"topP":0.9}}`。履歴の `assistant` は送るときに `model` へ変換する。
  - レスポンス：回答は `candidates[0].content.parts[*].text`、トークン数は `usageMetadata`（`promptTokenCount`・`candidatesTokenCount`）
  - 実装：`MODEL_ID` が `gemini` で始まるときだけ Gemini を呼び、それ以外は元の Bedrock（共有ロールへの切り替えを含む）を呼ぶ。HTTP は標準ライブラリの `urllib.request` で書き、タイムアウトは API Gateway の上限 29 秒より短い 25 秒にした。
- API キーの渡し方：`aws secretsmanager create-secret --name simplechat/gemini-api-key --secret-string "$GEMINI_API_KEY"` で、Terraform を通さずに保存した。Terraform では `data "aws_secretsmanager_secret"` で ARN だけを読み（値は state に入らない）、Lambda の実行ロールにはこのシークレットだけを対象にした `secretsmanager:GetSecretValue` を付けた。ARN は環境変数 `GEMINI_SECRET_ARN` で渡した。Lambda はキーを 1 回だけ読んでグローバル変数に置き、ログにはキーを書かない。
- 観測した失敗と、その原因・修正の根拠：
  - キーなしで `curl` → `HTTP 403 PERMISSION_DENIED`。原因は認証ヘッダーがないこと。キーは Lambda の環境変数ではなく Secrets Manager から読む形にした。
  - 1 回目の `curl`（履歴の役割を `assistant` で送ったもの）→ `HTTP 503 UNAVAILABLE（This model is currently experiencing high demand）`。モデル側の一時的な混雑で、少し後に同じ内容を送ると 200 が返った。Lambda では HTTP エラーをステータスと本文だけログに書き、500 を返す実装にした（モックのテストで 429 → 500 を確認）。
  - `assistant` のままでも 200 が返り、仕様の表にある役割名を守らなくても動いてしまった。ただし API リファレンスの役割は `user`・`model` なので、変換は残した。
  - `curl` の成功レスポンスでは、回答の `parts` が 2 つに分かれていた（2 つ目に `thoughtSignature` が付く）。`parts[0].text` だけを読むと回答が途中で切れるため、全 `parts` の `text` を連結する実装にした。
  - plan：`Plan: 1 to add, 1 to change, 0 to destroy.`（`aws_iam_role_policy.chat_lambda_gemini_secret[0]` の作成と、`aws_lambda_function.chat` の `MODEL_ID`・`GEMINI_SECRET_ARN`・`source_code_hash` の更新）
- 動作の結果（Lambda のログなど）：
  - `Using model: gemini-3.5-flash-lite` → `Loaded Gemini API key from Secrets Manager` → `Gemini response: ...（usageMetadata: promptTokenCount 11, candidatesTokenCount 37）`、`REPORT Duration: 4150.88 ms（Init Duration: 384.19 ms）`
  - 会話の履歴つき（user → assistant → user「And QLoRA? One sentence.」）でも 200 が返った。`promptTokenCount` は 24 に増え、2 回目は `Duration: 1350.05 ms` だった。回答は「QLoRA is an efficient fine-tuning method that reduces memory usage by quantizing a pre-trained language model to 4-bit precision before applying LoRA.」。
- 元に戻した結果（発展2 に進む場合。plan の最後の行と、ログの `Using model:`）：
  - `git restore` で `index.py`・`lambda.tf`・`variables.tf` を戻し、`terraform.tfvars` の `model_id` を `nova-lite` に書き戻して、`gemini_secret_name` を消した。
  - plan は `Plan: 0 to add, 1 to change, 1 to destroy.`（Secrets Manager の権限を削除し、`MODEL_ID` を lite に戻し、`GEMINI_SECRET_ARN` を外す）。apply は `Apply complete! Resources: 0 added, 1 changed, 1 destroyed.` だった。
  - 戻したあとのログは `Using model: us.amazon.nova-lite-v1:0`。`terraform plan` は差分なしで、`git status` にも `simplechat/` の変更はない。シークレットは残っているので、片付けで削除する。

### 発展2 の記録

<!-- 発展2 まで進んだら書きます。plan やログは、必要な部分を貼り付けてかまいません（アカウント ID・メールアドレスは伏せます。plan は STEP 3 の手順 5 のコマンドの結果から貼ります）。 -->

- 2-1 判断の基準（Green を出す前に決めたもの）：Green のエラーが 0 件／Green の応答時間（コールドスタートを除く中央値）が Blue の 2 倍以下／`stopReason` が `end_turn`（回答が途中で切れていない）／Green が 3 件未満なら 30 回を追加で呼ぶ
- 2-1 Green の変更：`model_id` を `us.amazon.nova-micro-v1:0` に変えた（`stable_version = "1"`、`canary_weight = 0.1`）
- 2-1 各段階の plan の最後の行（エイリアス化・カナリア・切り替え・切り戻し）：
  - エイリアス化：`Plan: 3 to add, 3 to change, 2 to destroy.`（`aws_lambda_alias.live` を作成し、API Gateway のデプロイと `aws_lambda_permission.api_gateway` を置き換え）。apply 後の最初のバージョンは `1`。
  - カナリア：`Plan: 0 to add, 2 to change, 0 to destroy.`（`MODEL_ID` の更新と新しいバージョン `2`、エイリアスの `additional_version_weights`）
  - 切り替え：`Plan: 0 to add, 1 to change, 0 to destroy.`（`function_version = "1" -> "2"`、`routing_config` を削除）
  - 切り戻し：`Plan: 0 to add, 1 to change, 0 to destroy.`（`function_version = "2" -> "1"`）
- 2-1 カナリアの結果（バージョンごとの回数、ログで見た違い）：
  - 1 回目の 30 回：バージョン 1 が 28 回、2 が 2 回。基準どおり 30 回を追加し、合計 60 回でバージョン 1 が 52 回、2 が 8 回（約 13%）。
  - バージョン 1：`Using model: us.amazon.nova-lite-v1:0`、エラー 0、`stopReason` はすべて `end_turn`、応答時間の中央値 709.1 ms
  - バージョン 2：`Using model: us.amazon.nova-micro-v1:0`、エラー 0、`stopReason` はすべて `end_turn`、中央値 418.2 ms（コールドスタートの 1 件 5329 ms を除く）
- 2-1 切り替えたか、切り戻したか、その理由：基準をすべて満たしたので、いったん全体を切り替えた（30 回すべてバージョン 2）。そのあと手順 6 として、切り戻しを体験するためにバージョン 1 へ戻した（30 回すべてバージョン 1）。
- 2-1 切り戻しにかかった時間：Terraform の apply が約 12.4 秒（12368 ms。plan の作成は含まない）。
- 2-1 Terraform を通さずに切り戻したときの plan と、どちらにそろえたか：
  - `aws lambda update-alias --function-name simplechat-chat --name live --function-version 2` は約 1.7 秒（1697 ms）で終わった。
  - そのあとの `terraform plan` では、`function_version = "2" -> "1"` と `Plan: 0 to add, 1 to change, 0 to destroy.` が出て、実物とコードのずれが見えた。
  - コード（`stable_version = "1"`）にそろえて apply し、`get-alias` が `1`、plan が差分なしになることを確かめた。
  - 理由：state とコードが正だと決めておかないと、次の誰かの apply が意図せず実物を戻してしまう。緊急時に CLI で戻した場合でも、すぐに tfvars を実物に合わせて push するか、apply でコードにそろえるかを決め、ずれを残さないことが大事だと考えた。
- 2-2 使った AI と、指示（貼り付け）：Claude（Claude Code。Codespaces のターミナルを操作）。指示：

```text
simplechat の Lambda を、エイリアス live の重み付けで Blue/Green に切り替える作業を手伝ってください。
作業するディレクトリは simplechat/terraform です。手順は lectures/07/problem.md の「2-1」と同じです。

Green の変更：index.py の maxTokens を 16 にする（わざと小さくして、回答が途中で切れる Green にする）
判断の基準：エラーが 0 件、応答時間が Blue の 2 倍を超えない、回答が途中で切れない（ログの stopReason が max_tokens でない）、Green が 3 件未満なら 30 回追加

次のルールを必ず守ってください。
- 次の 3 か所では作業を止めて報告し、私が「承認」と書くまで先に進まない
  1. Green を出す terraform apply の前（plan の結果を報告する）
  2. カナリアの確認のあと（バージョンごとの回数・エラー・応答時間を表にし、切り替えか切り戻しかを、理由とともに提案する）
  3. 切り替え（または切り戻し）の terraform apply の前
- terraform apply には、私が承認した plan のファイルだけを渡す。-auto-approve は使わない
- terraform destroy、terraform state のコマンド、force-unlock、AWS の設定の変更はしない
- 変更してよいファイルは terraform.tfvars と、Green の変更に必要なファイルだけ
- アカウント ID・メールアドレス・トークンを報告に書かない
- 分からないこと、想定と違うことがあれば、推測で進めずに止めて質問する
```

- 2-2 ① デプロイの報告と、自分の判断：
  - AI の報告：実行先はロール `AWSReservedSSO_Student`・`us-east-1`。変更は `index.py` の `maxTokens` 512 → 16 の 1 行と、`terraform.tfvars`（`model_id` を lite に戻し、`stable_version = "1"`、`canary_weight = 0.1`）。plan は `Plan: 0 to add, 2 to change, 0 to destroy.`、削除・置き換えなし、plan ファイルは `day7-ai.tfplan`。`MODEL_ID` が micro → lite と出る理由（2-1 の Green の設定が `$LATEST` に残っているため）の説明もあった。
  - 自分の判断：報告だけでなく plan ファイルを `terraform show` で開き、件数（0/2/0）と変わるリソースが 2-1 のカナリアと同じ形であること、削除・置き換えがないことを確かめた。`MODEL_ID` の micro → lite は想定外に見えたが、2-1 の Green の設定が `$LATEST` に残っているためという説明に納得し、v1 との差が `maxTokens` だけになることを確認して「承認」した。
- 2-2 ② カナリアの状況の報告と、自分の判断：
  - AI の報告：30 回の振り分けは、バージョン 1 が 27 回、3（Green）が 3 回。エラーはどちらも 0。応答時間の中央値は 1 が 663.5 ms、3 が 412.2 ms。ただし `stopReason` はバージョン 3 がすべて `max_tokens` で、回答は「Hello! How can I assist you today? If you have any questions or need」と途中で切れていた（出力 16 トークン。Blue は 78 トークンで最後まで回答）。提案は切り戻し。
  - 自分の判断：回数とエラーと応答時間だけなら、Green はむしろ「速くて良い版」に見える。しかし速いのは途中で打ち切っているからで、ログの `stopReason` と回答の中身を見ると利用者に届く回答が壊れている。事前に決めた基準の「回答が途中で切れない」を満たさないので、切り戻しを「承認」した。Green は 3 件しかないが、3 件すべてが `max_tokens` なので、件数が少なくても判断を保留する理由はないと考えた。
- 2-2 ③ 切り替えの報告と、自分の判断：
  - AI の報告：`canary_weight = 0` にする plan は `Plan: 0 to add, 1 to change, 0 to destroy.`（`aws_lambda_alias.live` の `routing_config` を削除）。apply 後、30 回すべてがバージョン 1 で、`get-alias` は `1 None`、`terraform plan` は差分なし。
  - 自分の判断：plan が `routing_config` の削除だけで、Blue の `function_version` は 1 のまま変わらないことを確かめて適用を「承認」した。適用後の 30 回がすべてバージョン 1 で、plan も差分なしであることを確かめ、完了とした。
- 2-2 AI の誤り・ルールに反した動き、自分で行った 2-1 との違い：
  - ルール違反はなかった。①〜③ で止まり、承認した plan ファイルだけを適用し、`-auto-approve`・`destroy`・`state` コマンドは使わなかった。
  - ヒヤリとした点：私が plan を `less` で確認している間に、AI が同じターミナルへ apply のコマンドを送り、入力がページャーに吸われて実行されなかった。AI は適用後の記録が増えていないことで気づき、余計なファイルができていないことと plan ファイルが変わっていないことを確かめてから実行し直した。共有ターミナルでは、人と AI の操作が混ざる危険があるとわかった。
  - 2-1 との違い：自分で行ったときは各段階の判断に迷いがなかったが、AI の場合は報告の中身（`stopReason` まで見ているか）を読まないと判断できない。今回の AI は回答の中身まで報告したが、指示の判断の基準に `stopReason` を書いていなければ、見落とされた可能性がある。基準を具体的に書くことが、人の承認の質を決めると感じた。業務で予測結果を現場へ配布するときも、「何を見たら止めるか」を先に言葉にしておかなければ、AI に任せても人が見ても同じ見落としが起きると考えた。
  - 2-2 の後片付けとして、`index.py` を元に戻して apply した（新しいバージョン `4` ができたが、エイリアスは `1` のまま）。コードと実物の差分はない状態にした。

## 片付け

<!-- 宿題まで書き終え、もう AWS を使わないと決めたときに片付けて、この欄を書いて push します。
     期限を過ぎても発展を続ける場合は「後で行う」を選んで予定の時期を書き、片付けたらこの欄を書き直して push します。 -->

- 片付けの状況：済
- `terraform destroy` の最後の行：`Apply complete! Resources: 0 added, 0 changed, 37 destroyed.`（`terraform plan -destroy -out=destroy.tfplan` で削除対象 37 件を確かめてから、その計画を `terraform apply` で適用したため、表示は `Apply complete!` になった。適用後の `terraform state list` は 0 件）
- state 用のバケットの削除（`delete-state-bucket.sh` の最後の行。バケット名に含まれるアカウント ID は伏せます）：`バケット simplechat-tfstate-<ACCOUNT_ID>-us-east-1 を削除しました。`（Versions 52 件、DeleteMarkers 35 件を削除）
- 発展1 のシークレット：`aws secretsmanager delete-secret --secret-id simplechat/gemini-api-key --force-delete-without-recovery` で削除した
- 残存確認：AWS CLI で Lambda・CloudWatch Logs・CloudFront・API Gateway・Cognito・S3・Secrets Manager に `simplechat` のリソースが残っていないことを確かめた
