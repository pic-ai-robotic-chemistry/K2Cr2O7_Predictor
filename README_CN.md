# 根据溶液颜色和 pH 预测 Cr(VI) 物种浓度

[English](README.md)

一份溶液中有多少铬酸根、铬酸氢根和重铬酸根？本仓库提供论文 *From Color to Concentration: Teaching Chromate–Dichromate Equilibria in the AI Era* 的配套数据和训练好的梯度提升回归（GBR）模型，供师生比较模型预测值与化学平衡计算值。

**预测脚本读取 CSV 特征表，不直接读取照片。** 输入为实测 pH 和两个颜色描述符。使用配套数据即可在本地运行，无需配制溶液、处理图像或重新训练模型。

## 运行示例

建议使用 Python 3.12 虚拟环境。在仓库根目录运行：

~~~sh
python -m pip install -r requirements.txt
python predict.py
~~~

脚本默认在终端显示[测试集](datasets/test_data.csv)中 14 个样品的预测结果。如需同时保存为 CSV 文件，请运行 `python predict.py --output predictions.csv`。

以第一个样品为例，pH 为 4，模型预测的 HCrO₄⁻、Cr₂O₇²⁻ 和 CrO₄²⁻ 浓度分别约为 0.937、0.030 和 0.003 mM。每个重铬酸根离子含两个铬原子，因此总 Cr(VI) 浓度约为 1.000 mM。

## 使用自己的特征表

运行 `python predict.py --input samples.csv --output predictions.csv`。输入表中每行对应一个样品，至少包含以下三列。示例数据取自第一个测试样品：

~~~csv
pH,a,R_over_G
4.0,125.06062925170068,1.1490833555226447
~~~

- `pH`：实测 pH，范围为 3–8。脚本选择最接近的整数 pH 对应的子模型，距离相等时取较小值。输出列 `routed_pH` 标明实际使用的子模型。
- `a`：**OpenCV 8 位 Lab 编码**中绿–红通道的均值，不能直接使用常规 CIELAB 中带正负号的 a* 坐标。
- `R_over_G`：红色与绿色通道均值之比，计算式为 `mean(R) / (mean(G) + 1e-6)`。

如提供 `filename` 列，输出将保留文件名。输入特征无需额外标准化。运行 `python predict.py --help` 可查看全部选项。请仅加载来源可信的 joblib 文件。

## 数据与模型

| 资源 | 内容 |
| --- | --- |
| [训练集](datasets/training_data.csv) · [图像](images/training/) | 114 个样品，pH 3–8 的每个整数 pH 各 19 个 |
| [测试集](datasets/test_data.csv) · [图像](images/external_test/) | 14 个另行配制的样品，pH 为 4、6 和 8 |
| [已训练模型](models/species_model.joblib) | 6 个按 pH 划分的子模型，各自预测三种离子的浓度 |
| [评价指标](metrics/external_test_metrics.csv) | 三种离子及总 Cr(VI) 的预测误差和 R² |

两张数据表均保留了 15 个颜色描述符。根据 `filename` 可在对应的图像目录中找到裁剪后的感兴趣区域（ROI）图像，格式为 TIFF，并非相机拍摄的完整原图。研究中先对 OpenCV Lab 亮度通道进行限制对比度自适应直方图均衡化（CLAHE，`clipLimit=2`，`tileGridSize=(8, 8)`），再转回 BGR 并提取通道均值。预测脚本直接使用已提取的特征，不执行图像预处理。

`concentration_mM` 和 `total_cr_mM` 均表示总 Cr(VI) 浓度，而非重铬酸钾的物质的量浓度。三种离子的参考浓度根据 K₁ = 2.94 × 10⁻²、K₂ = 3.0 × 10⁻⁷ 和铬的质量守恒关系计算。计算时使用 mol/L，表中以 mM 表示，分别对应 `HCrO4_mM`、`Cr2O7_mM` 和 `CrO4_mM`。

脚本将负的预测值置零，再按下式计算总 Cr(VI) 浓度（mM）：

**总 Cr(VI) 浓度 = [HCrO₄⁻] + [CrO₄²⁻] + 2[Cr₂O₇²⁻]**

GBR 参数（scikit-learn 1.8.0）：`n_estimators=500`, `learning_rate=0.10`, `max_depth=4`, `subsample=0.85`, `min_samples_leaf=1`, `random_state=42`.

## 如何解读预测结果

| 预测对象 | MAE (mM) | RMSE (mM) | R² |
| --- | ---: | ---: | ---: |
| CrO₄²⁻ | 0.113 | 0.226 | 0.981 |
| HCrO₄⁻ | 0.170 | 0.256 | 0.982 |
| Cr₂O₇²⁻ | 0.042 | 0.074 | 0.956 |
| 总 Cr(VI) | 0.367 | 0.486 | 0.960 |

指标表还列出了均方误差（mM²）、最大绝对误差（mM）和偏差（预测值减去参考值后的平均值，单位为 mM）。

模型比较和性能评价使用了同一批 14 个样品。三种离子的评价指标反映预测值与平衡计算值的一致程度，并非与独立实测浓度的比较。模型基于受控成像条件建立，尚未验证跨设备、不同光照或非整数 pH 条件下的预测性能。
