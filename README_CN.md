# 训练数据、测试数据与最终模型

这是精简发布包，包含训练／测试特征表、对应ROI图像、最终双特征模型、外部测试性能指标表和最小预测示例。不包括网站部署、绘图代码、绘制的图片或完整模型比较流程。

- datasets/training_data.csv：114个训练样本（pH 3–8，每层19个）。
- datasets/test_data.csv：14个独立测试样本（pH 4、6、8）。
- models/species_model.joblib：最终a＋R_over_G模型，包含六个pH子模型。
- predict.py：独立加载模型并预测的示例，不依赖网站。
- requirements.txt：运行依赖。
- images/training：与训练表filename列对应的114张ROI图像。
- images/external_test：与测试表filename列对应的14张独立测试图像。
- metrics/external_test_metrics.csv：最终模型在14个外部测试样本上的三物种及总Cr(VI)性能，包括MAE、MSE、RMSE、R²、最大绝对误差和Bias。浓度误差单位为mM，MSE单位为mM²，R²无量纲；Bias为预测值减参考值的平均值。

图像以原TIFF文件逐字节复制，未重新压缩或改变像素。这些是裁剪后的ROI图像，不是相机直接采集的DNG。样本pH和总浓度以对应CSV为准，不包含pH 9–12的76张非训练图像。指标表评价的是预测值与平衡计算参考值的一致性，不代表独立的分析验证。

两张数据表均保留15个颜色描述符、pH、总Cr(VI)浓度以及三物种计算参考浓度。最终模型只读取a和R_over_G。L/a/b列为OpenCV的8位Lab编码，不可直接替换为常规CIELAB坐标。详细预处理约定见英文README。

在本目录打开终端：

```sh
python -m pip install -r requirements.txt
python predict.py
python predict.py --input datasets/test_data.csv --output predictions.csv
```

第一条预测命令只打印结果；指定--output才保存文件。自定义数据至少需要pH、a、R_over_G三列。脚本拒绝pH 3–8以外的输入；非整数pH沿用模型的最近整数pH路由，但不能据此认为所有非整数pH均已验证。

K2=3.0e-7、K1=2.94e-2。直接预测三物种，再按HCrO4＋2Cr2O7＋CrO4计算总铬。物种参考标签是平衡计算结果，不是独立测量值。未修改模型权重，也未重新划分样本。

本目录没有训练流程脚本，仅提供拟合模型、数据和使用示例。完整项目仍在原目录及Open_Files中。正式公开前需确认模型和数据的许可、补充作者及论文引用信息。
