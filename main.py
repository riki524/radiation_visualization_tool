#データ処理のpandasを読み込む
import pandas as pd

#グラフ描画用のmatplotlibを読み込む
import matplotlib.pyplot as plt

#フォルダ作成用のOSを読みこむ
import os

plt.rcParams["font.family"] = "Meiryo"
plt.rcParams["axes.unicode_minus"] = False

#フォルダを自動で作る
os.makedirs("output",exist_ok=True)

#これからの分析列の設定をひとまとめ
#analysis_targetsは変数
#中身はリスト
#リストの中身一つ一つは辞書
analysis_targets=[{"col":"原子炉格納容器水位_mm","title":"原子炉格納容器水位","y_label":"水位 (mm)","file_label":"water_level"},
                  {"col":"原子炉格納容器圧力_kPa","title":"原子炉格納容器圧力","y_label":"圧力 (kPa)","file_label":"perssure"},
                  {"col":"気体状放射性物質濃度A_Bq_cm3","title":"気体状放射性物質濃度A_Bq_cm3","y_label":"濃度A (Bq/cm3)","file_label":"gas_concentration_A"},
                  {"col":"フィルタユニット表面放射線量_mSv_h","title":"フィルタユニット表面放射線量","y_label":"線量率 (mSv/h)","file_label":"surface_dose_rate"}]
analysis_col=[item["col"]for item in analysis_targets ]



#csvファイルを読み込む
df=pd.read_csv("input/plant_compact_1号機_水位圧力_BA_BB.csv",encoding="utf-8-sig") 
df.columns=df.columns.str.strip()
df["日時"]=pd.to_datetime(df["日時"])
df=df.sort_values("日時").reset_index(drop=True)

#読み込み直後の先頭５行を確認する
print("=== 読み込み直後 head ===")

print(df.head())

print()


print("=== 列名確認 ===")

print(df.columns)

print()



print("=== dtypes確認 ===")

print(df.dtypes)

print()

print("=== 欠損値確認 ===")

print(df.isna().sum())

print()

print("===基本統計量===")

print(df.describe())

print()

# 外れ値確認に使う列名を決める
measurement_col="気体状放射性物質濃度A_Bq_cm3"

# 外れ値確認の開始を表示する
print("=== 外れ値確認開始 ===")

# 第1四分位数を求める
q1=df[measurement_col].quantile(0.25)

# 第3四分位数を求める
q3=df[measurement_col].quantile(0.75)

# 四分位範囲を求める
iqr=q3-q1

# 下限値を求める
lower_bound=q1-1.5*iqr

# 上限値を求める
upper_bound=q3+1.5*iqr

# 外れ値候補の条件を作る
outlier_mask=(df[measurement_col]<lower_bound) | (df[measurement_col]>upper_bound)

# 外れ値候補の行を取り出す
outlier_candidates=df[outlier_mask].copy()

# Q1を表示する
print("Q1:",q1)

# Q3を表示する
print("Q3:",q3)

# IQRを表示する
print("IQR:",iqr)

# 下限値を表示する
print("下限値:",lower_bound)

# 上限値を表示する
print("上限値:",upper_bound)

# 外れ値候補件数を表示する
print("外れ値候補件数:",len(outlier_candidates))

# 外れ値候補の見出しを表示する
print("=== 外れ値候補 head ===")

# 外れ値候補の先頭を表示する
print(outlier_candidates.head())

# 空行を入れて見やすくする
print()

# 外れ値候補をCSVに保存する
outlier_candidates.to_csv("output/outlier_candidates.csv",index=False,encoding="utf-8-sig")

analysis_cols=[   "原子炉格納容器水位_mm",
    "原子炉格納容器圧力_kPa",
    "気体状放射性物質濃度A_Bq_cm3",
    "フィルタユニット表面放射線量_mSv_h"
]
# 相関係数に使う列を数値に変換する
# 文字が入っていたら NaN（欠損値）にする
for col in analysis_cols:
    df[col] = pd.to_numeric(df[col], errors="coerce")

# 数値化できたか確認する
print("=== 相関用列の dtypes確認 ===")
print(df[analysis_cols].dtypes)

# 相関係数を計算する
corr_matrix = df[analysis_cols].corr()

# 相関係数を表示する
print("=== 相関係数 ===")
print(corr_matrix.round(3))


corr_matrix.to_csv("output/05_correlation_matrix.csv",encoding="utf-8-sig")
# -----------------------------
# 1枚目：原子炉格納容器水位
# -----------------------------

plt.figure(figsize=(12,5))

plt.plot(df["日時"],df["原子炉格納容器水位_mm"],marker="o")

plt.title("1号機　原子炉格納容器水位")

plt.xlabel("日時")

plt.ylabel("水位[mm]")

plt.xticks(rotation=45)

plt.tight_layout()

plt.savefig("output/01_water_level.png",dpi=300)

plt.close()


# -----------------------------
# 2枚目：原子炉格納容器圧力
# -----------------------------
plt.figure(figsize=(12,5))
plt.plot(df["日時"], df["原子炉格納容器圧力_kPa"], marker="o")
plt.title("1号機 原子炉格納容器圧力")
plt.xlabel("日時")
plt.ylabel("圧力 [kPa]")
plt.xticks(rotation=45)
plt.tight_layout()
plt.savefig("output/02_pressure.png", dpi=300)
plt.close()


# -----------------------------
# 3枚目：気体状放射性物質濃度A
# -----------------------------

plt.figure(figsize=(12,5))
plt.plot(df["日時"],df["気体状放射性物質濃度A_Bq_cm3"],marker="o")
plt.title("1号機 気体状放射性物質濃度A")
plt.xlabel("日時")
plt.ylabel("放射能濃度[Bq_cm3]")
plt.xticks(rotation=45)
plt.tight_layout()
plt.savefig("output/03_gas_concentration_A.png",dpi=300)
plt.close()

# -----------------------------
# 4枚目：フィルタユニット表面放射線量
# -----------------------------
plt.figure(figsize=(12, 5))
plt.plot(df["日時"], df["フィルタユニット表面放射線量_mSv_h"], marker="o")
plt.title("1号機 フィルタユニット表面放射線量")
plt.xlabel("日時")
plt.ylabel("線量率 [mSv/h]")
plt.xticks(rotation=45)
plt.tight_layout()
plt.savefig("output/04_filter_surface_dose.png", dpi=300)
plt.close()


#5枚目：圧力と気体状放射性物質濃度Aの散布図
plt.figure(figsize=(7,5))
plt.scatter(df["原子炉格納容器圧力_kPa"],df["気体状放射性物質濃度A_Bq_cm3"])
plt.title("1号機　圧力と気体性放射性物質濃度Aの関係")
plt.xlabel("圧力[kpa]")
plt.ylabel("放射能濃度[Bq/cm3]")
plt.tight_layout()
plt.savefig("output/06_scatter_pressure_gasA.png",dpi=300)
plt.close()

#6枚目：気体性濃度Aと表面線量の散布図
plt.figure(figsize=(7,5))
plt.scatter(df["気体状放射性物質濃度A_Bq_cm3"],df["フィルタユニット表面放射線量_mSv_h"])
plt.title("放射能濃度と線量系の関係")
plt.xlabel("放射能濃度[Bq/cm3]")
plt.ylabel("線量率[msv/h]")
plt.tight_layout()
plt.savefig("output/07_scatter_gasA_dose.png", dpi=300)
plt.close()


#dfの基本統計量を表として作る
state_df=df.describe(include="all")
state_df.to_csv("output/basic_stats.csv",encoding="utf-8-sig")

#外れ値候補をCSVに保存する
outlier_candidates.to_csv("output/outlier_candidates.csv",index=False,encoding="utf-8-sig")

#相関係数をCSVに保存する
corr_matrix.to_csv("output/correlation_matrix.csv",encoding="utf-8-sig")

# 保存完了メッセージを表示する
print("基本統計量・外れ値候補・相関係数のCSV保存が完了しました。")

# 最後に完了メッセージを出す
print("グラフ7枚の保存が完了しました。")

target_col="原子炉格納容器水位_mm"
df["移動平均_3点"]=df[target_col].rolling(window=3).mean()

print("===移動平均確認===")
print(df[["日時",target_col,"移動平均_3点"]].head(10).to_string(index=False))
print()

plt.figure(figsize=(12,6))
plt.plot(df["日時"],df[target_col],label="生データ")
plt.plot(df["日時"],df["移動平均_3点"],label="移動平均(3点)")
plt.title(f"{target_col}の時系列と移動平均")
plt.xlabel("日時")
plt.ylabel(target_col)
plt.xticks(rotation=45)
plt.legend()
plt.tight_layout()

plt.savefig("output/moving_average_water_level.png")
plt.close()

comparison_table=df[[target_col,"移動平均_3点"]].agg(["mean","max","min","std"])

# 比較表を表示する
print("=== 比較表 ===")
print(comparison_table)
print()

# 比較表をCSVとして保存する
comparison_table.to_csv("output/comparison_table.csv", encoding="utf-8-sig")

print("比較表CSVの保存が完了しました。")
print()