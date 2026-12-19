# Anima と ComfyUI での画像生成・部分修正

RunPod で使用するワークフローとカスタムノードです。モデルだけを `/workspace/models` に置きます。ComfyUI 本体、画像、認証情報は含みません。

## 導入

Python 3.11 以上、GPU 対応 PyTorch と ComfyUI の依存パッケージを導入した環境を想定しています。動作確認時の [ComfyUI](https://github.com/Comfy-Org/ComfyUI/tree/3345662d7ab15b79fad722a618152b8d3d4dc7a7) は 0.49.0 です。カスタムノードは NumPy、SciPy、PyTorch を使用します。

1. [Anima](https://huggingface.co/circlestone-labs/Anima) と [BuFlat](https://civitai.com/models/2645819?modelVersionId=3484713) の利用条件を確認します。BuFlat はログインが必要です。ダウンロードしたファイルを `/workspace/models/loras/BuFlat.safetensors` に配置するか、Civitai API キーをホームの `.civitai-token` に所有者だけが読める権限で保存します。
2. このリポジトリのルートから以下を実行します。既存の同名ファイルは保持されます。既に extra_model_paths.yaml がある場合は shared の設定を手動で統合してください。

```bash
python -m pip install requests
python fetch_models.py
APP=/root/ComfyUI
mkdir -p "$APP/user/default/workflows"
cp -n custom_nodes/anima_local_blend.py "$APP/custom_nodes/"
cp -n workflows/*.json "$APP/user/default/workflows/"
cp -n extra_model_paths.yaml "$APP/"
```

3. ComfyUI を再起動してブラウザを再読み込みします。外部からの利用には認証付きの接続経路を使ってください。

## 使い方

- 通常生成には Anima.json、LoRA を使う場合は Anima-BuFlat.json を開きます。通常生成は BuFlat なしでも利用できます。
- 部分修正には **Anima-Inpaint-Auto.json** を開き、画像をアップロードして右クリックから MaskEditor で修正範囲を塗ります。プロンプトを変更して実行し、プレビューから保存します。
- Auto は周囲を含む領域を切り出し、約 1024×1024 相当を目安に最大 2 倍まで拡大します。生成後は元の寸法に戻し、境界を内側でぼかして合成します。細いマスクで変化が弱いときは GrowMask を -12 から -4 に近づけてください。
- 比較用に Inpaint（基本）、Blend（切り出しと合成）、Edge（輪郭保護）も収録しています。

生成用の基本構成は Anima 配布元の example.png に埋め込まれたワークフローをもとにしています。

## LLLite Inpainting v2

Anima-Inpaint-LLLite.json は Auto と同じ切り出し・自動拡大・境界合成に [Anima LLLite Inpainting v2](https://huggingface.co/Comfy-Org/Anima-LLLite) を追加した版です。[作者の解説と利用条件](https://huggingface.co/kohya-ss/Anima-LLLite)を確認してください。

- fetch_models.py がパッチを /workspace/models/model_patches/ に配置します。既存環境では extra_model_paths.yaml の shared に `model_patches: model_patches` を追記し、ComfyUI を再起動してください。
- 初期値は LLLite strength 1.0、Denoise 0.52、BuFlat 0.25 です。マスクの外周を 12px 保護するため、細い範囲の修正では GrowMask の値を -4 などに変更します。
- Auto と比較するときは両方の KSampler のシードを同じ値に固定し、画像・マスク・プロンプトをそろえます。

## SnapRef v3 でキャラクターを参照する

[ArcAnima/SnapRef](https://github.com/ArcAnima/SnapRef) の Anima 用ノードを使います。ComfyUI を用意したら、リポジトリ直下で `bash install_snapref.sh` を実行してください。Anima Base v1.0、SnapRef v3、テキストエンコーダー、VAE のみを取得・検証します。既存のノードや設定は保持されます。既存の extra_model_paths.yaml で /workspace/models の diffusion_models、loras、text_encoders、vae が指定されていることを確認して ComfyUI を再起動します。

1. ブラウザを再読み込みして Anima-SnapRef-v3.json を開きます。SnapRef の REFERENCE 欄に、顔と服が見える1人の絵をドロップします。サンプルがない環境では自分の画像を選んでください。
2. Character & Style は人物と画風、Character は人物を参照します。1人の参照画像を複数使う場合は Two characters をオフにします。
3. 場面や動作をプロンプトに書き、実行します。初期値は Strength 1、Fidelity 1、Euler / simple、28 steps、CFG 4.5、1024×1024 です。服装を変えたい場合は Fidelity を少し下げて比較します。

## SnapRef v3 と BuFlat の併用

ComfyUI を用意したら、上記の BuFlat の取得条件を確認し、`bash install_snapref_buflat.sh` を実行します。SnapRef 単体版と併用版を導入します。Anima-SnapRef-BuFlat.json では参照モードを Character、BuFlat の strength_model を 0.65 に設定しています。初期シードは比較用に固定しています。構図を変えたい場合は KSampler の生成後の動作を randomize に切り替えてください。

## 画像からポーズと奥行きを指定する

ComfyUI の環境で `bash install_composition.sh` を実行します。上記の BuFlat の用意が必要です。SnapRef、BuFlat、[ComfyUI ControlNet Aux](https://github.com/Fannovel16/comfyui_controlnet_aux) の DWPose と Depth Anything V2 用ノード、[Anima LLLite](https://huggingface.co/Comfy-Org/Anima-LLLite) の Pose と Depth を使います。既存の ControlNet Aux は上書きしません。既存設定がある場合は config.yaml の annotator_ckpts_path を /workspace/models/annotators に、ComfyUI 側の shared に model_patches: model_patches を設定してください。再起動後にブラウザを再読み込みします。

1. Anima-SnapRef-Composition.json を開き、① にキャラクター画像、② にポーズや構図の参考画像を読み込みます。参考画像は人物の手足まで写ったものが向いています。
2. 生成サイズは 832×1216 です。縦横比が異なる画像は中央で切り抜かれます。「生成サイズ・中央トリミング」で幅と高さを変えると出力寸法も変わります。どちらも 16 の倍数を使ってください。
3. ポーズや背景をプロンプトにも記述します。実行後、骨格と奥行きのプレビューを確認します。手足が欠ける場合は参照画像の構図や比率を見直してください。元の服や背景が強く出る場合は奥行きの強さを下げます。

## 位置とポーズを優先する場合

Anima-SnapRef-Layout.json を使います。構図画像を中央で切り抜かずに約100万画素・16px単位に調整します。緑チャンネルをぼかした単色画像を VAE でエンコードし、生成の初期画像と Any Test Like v2 のガイドに使用します。Pose と Depth も併用します。KSampler の denoise は 0.74 が初期値です。位置をさらに優先する場合は 0.61 に下げます。元の髪型や衣装、背景が残ることがあります。復元には install_composition.sh を実行してください。

GitHub 版に参照画像は含まれません。初回は SnapRef-demo.png の欄にキャラクター画像を、Composition-demo.png の欄に構図画像を読み込んでください。
