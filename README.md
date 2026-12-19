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
