import joblib
import pandas as pd
import xgboost as xgb
from sklearn.preprocessing import MinMaxScaler
from sklearn.metrics import mean_squared_error
from sklearn.model_selection import train_test_split
import numpy as np
import os

# # # 导入数据
# data = pd.read_csv(r"D:\tgs\feature\2020\\merge.dbf.csv")
data = pd.read_csv(r"D:\tgs\feature\2020\sample.csv")
# X = data.iloc[:, 3:26].values
# data.iloc[:, 0:5] 选择了数据集的第 1 到第 5 列（索引从 0 开始，左闭右开区间）。
# .values 将选定的 DataFrame 转换为 NumPy 数组。
X = data.iloc[:, 0:5].values
# data.iloc[:, 6] 选择了数据集的第 7 列（索引从 0 开始）。
# .values 将选定的 DataFrame 转换为 NumPy 数组
y = data.iloc[:, 6].values

# data = pd.read_csv(r"D:\tgs\feature\2020\\108.csv")
# X = data.iloc[:, 1:5].values
# y = data.iloc[:, 5].values

# 数据归一化，这两行代码是归一化处理的固定搭配
# MinMaxScaler 是 sklearn.preprocessing 模块中的一个缩放器，用于缩放数据到指定的范围。
# 其基本工作原理是将每个特征值线性转换到指定的最小值和最大值之间，通常是 [0, 1]。
scaler = MinMaxScaler()
# 将特征矩阵 X 进行归一化处理。
X = scaler.fit_transform(X)

# 检测和移除异常值
if 0:
    from scipy import stats
    z_scores = stats.zscore(X)
    abs_z_scores = np.abs(z_scores)
    filtered_entries = (abs_z_scores < 100).all(axis=1)  # 选择Z-Score小于3的数据点
    X = X[filtered_entries]
    y = y[filtered_entries]

# 划分训练集和测试集
# random_state=42 是在数据处理和机器学习中常见的参数设置，用于确保结果的可重复性。
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

# 训练模型
# n_estimators：描述：弱学习器（基模型）的数量，也就是要训练的树的数量。默认值：100
# learning_rate：描述：学习率，用于控制每棵树的贡献强度。较小的学习率需要更多的树。默认值：0.3。示例：learning_rate=0.1 表示每棵树的贡献强度为 0.1。
# max_depth： 描述：树的最大深度。控制每棵树的复杂度，防止过拟合。 默认值：6。示例：max_depth=3 表示每棵树的最大深度为 3。
# min_child_weight：描述：子节点中最小的样本权重和。如果这个值较大，会导致更少的分裂，使模型更简单。默认值：1。示例：min_child_weight=1 表示每个叶子节点的最小权重和为 1。
# subsample：描述：用于训练每棵树的子样本比例。减少过拟合。默认值：1。示例：subsample=0.7 表示使用 70% 的样本来训练每棵树。
# colsample_bytree：描述：用于每棵树的特征子样本比例。减少过拟合。默认值：1
# gamma：描述：节点分裂的最小损失减少。值越大，算法越保守。默认值：0。gamma=0.15 表示节点分裂需要最小损失减少为 0.15。
# reg_alpha（alpha）：描述：L1 正则化项的权重（用于防止过拟合）。默认值：0；示例：reg_alpha=0 表示没有 L1 正则化。
# reg_lambda（lambda）：描述：L2 正则化项的权重（用于防止过拟合）。默认值：1。示例：reg_lambda=1 表示 L2 正则化项的权重为 1。
# random_state：描述：随机数生成器的种子。用于确保每次运行的结果一致。默认值：无。示例：random_state=42 确保结果的可重复性。
xgb_reg = xgb.XGBRegressor(
    n_estimators=80,
    learning_rate=0.1,
    max_depth=3,
    min_child_weight=1,
    subsample=0.7,
    colsample_bytree=1,
    gamma=0.15,
    reg_alpha=0, # 0
    reg_lambda=1, # 1
    random_state=42
)
xgb_reg.fit(X_train, y_train)

# 预测测试集
y_pred = xgb_reg.predict(X_test)

# 输出R2评分
r2 = xgb_reg.score(X_test, y_test)
print(f'R2 score: {r2:.3f}')

# 计算RMSE
rmse = mean_squared_error(y_test, y_pred, squared=False)
print(f'RMSE: {rmse:.3f}')

# 计算MSE
mse = mean_squared_error(y_test, y_pred)
print(f'MSE: {mse:.3f}')

# 保存模型
joblib.dump(xgb_reg, 'xgboost_regression_landsat2020.joblib')

if 1:
    # 加载训练好的模型
    model = joblib.load('xgboost_regression_landsat2020.joblib')
    # 加载要预测的数据
    new_data_pth = r'D:\tgs\feature\2015\\2015_feature.csv'
    new_data = pd.read_csv(new_data_pth)
    # 进行预测
    predictions = model.predict(new_data)

    # 将预测结果写入新的CSV文件
    new_data['predictions'] = predictions
    infer_pth = os.path.join(os.path.dirname(new_data_pth),'2015.csv')
    new_data.to_csv(infer_pth, index=False)
    print('oK!')
