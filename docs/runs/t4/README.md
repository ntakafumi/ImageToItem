# Tesla T4 run records

These four runs used the `quick` profile (192³ surface extraction grid, 512 px texture atlas).
Input SHA-256 values in the run reports match the sample PNGs in `examples/`.
Each output GLB was checked against its reported SHA-256 and its paired game JSON.
The files below retain the reports and game metadata.

| Input | Shape + texture and GLB export | Rig | Transfer + validation | GLB size | Record |
| --- | ---: | ---: | ---: | ---: | --- |
| item-fish-biscuit | 154.26 s | — | — | 1,314,500 bytes | [JSON](item-fish-biscuit.json) |
| item-feast-tin | 203.85 s | — | — | 2,849,644 bytes | [JSON](item-feast-tin.json) |
| enemy-crow | 135.28 s | — | — | 2,112,404 bytes | [JSON](enemy-crow.json) |
| enemy-cucumber | 147.49 s | 82.94 s | 229.23 s | 15,864,016 bytes | [JSON](enemy-cucumber.json) |

Times omit installation. The notebook records the shape-to-static-GLB phase for all four
runs and separately times learned rigging and motion transfer for the walking enemy.
The crow uses a rule-based wing rig and the report has no separate timing for that finishing step.

The cucumber soldier has 22 joints and six animation clips. Its motion direction check passed.
Its deformation check reported `complete_with_warnings` (walking edge-stretch p99 was 1.924 against a limit of 1.7).
The minimum height sampled for the walking clip was 0.000. Inspect foot contact and joint deformation in the preview before using the asset.
The crow has four animation clips. The rule-based wing rig does not use the two-legged direction or deformation gates.

## 日本語

4件ともTesla T4の `quick` 設定で生成しました。表の時間に環境構築は含みません。
きゅうり兵には22関節と歩行を含む6種類の動きが入っています。
方向検査には合格しましたが、歩行時の辺の伸長率p99は1.924で、上限の1.7を超えました。
ゲームに組み込む前にプレビューで接地と関節の変形を確認してください。
カラスは規則に基づいて翼の骨を配置し、4種類の動きを書き出します。
