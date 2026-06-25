# pandasを pd という短い名前で使えるように読み込みます。
import pandas as pd

# matplotlib の pyplot を plt という短い名前で使えるように読み込みます。
import matplotlib.pyplot as plt

# フォルダ作成など、OSまわりの機能を使うために os を読み込みます。
import os

# グラフ内で日本語を表示できるように、フォントを Meiryo に設定します。
plt.rcParams["font.family"] = "Meiryo"

# 負の値を表すマイナス記号が文字化けしにくいように設定します。
plt.rcParams["axes.unicode_minus"] = False

# 出力先の output フォルダを作成します。
# すでに存在していてもエラーにしないために exist_ok=True を指定しています。
os.makedirs("output", exist_ok=True)

# このリストには、今後まとめて扱いたい分析対象の情報を入れています。
# 1つ1つの要素は辞書で、
# "col" はCSV内の列名、
# "title" はグラフのタイトル、
# "y_label" は縦軸ラベル、
# "file_label" は保存ファイル名の一部として使う想定です。
analysis_targets = [
    {
        "col": "原子炉格納容器水位_mm",
        "title": "原子炉格納容器水位",
        "y_label": "水位 (mm)",
        "file_label": "water_level",
    },
    {
        "col": "原子炉格納容器圧力_kPa",
        "title": "原子炉格納容器圧力",
        "y_label": "圧力 (kPa)",
        "file_label": "perssure",
    },
    {
        "col": "気体状放射性物質濃度A_Bq_cm3",
        "title": "気体状放射性物質濃度A_Bq_cm3",
        "y_label": "濃度A (Bq/cm3)",
        "file_label": "gas_concentration_A",
    },
    {
        "col": "フィルタユニット表面放射線量_mSv_h",
        "title": "フィルタユニット表面放射線量",
        "y_label": "線量率 (mSv/h)",
        "file_label": "surface_dose_rate",
    },
]

# analysis_targets の各辞書から "col" の値だけを取り出して、
# 列名だけのリストを作っています。
analysis_col = [item["col"] for item in analysis_targets]

# input フォルダにあるCSVファイルを読み込み、DataFrameとして df に入れます。
# encoding="utf-8-sig" は、日本語CSVで文字化けを防ぐための指定です。
df = pd.read_csv("input/plant_compact_1号機_水位圧力_BA_BB.csv", encoding="utf-8-sig")

# 列名の前後に余計な空白が入っていた場合に備えて、strip() で取り除きます。
df.columns = df.columns.str.strip()

# "日時" 列を文字列のままではなく、日付時刻として扱える型に変換します。
df["日時"] = pd.to_datetime(df["日時"])

# 日時の古い順に並べ替えます。
# reset_index(drop=True) によって、並べ替え後の行番号を 0 から振り直します。
df = df.sort_values("日時").reset_index(drop=True)

# 読み込んだ直後の先頭5行を表示し、想定どおりに読めているか確認します。
print("=== 読み込み直後 head ===")
print(df.head())
print()

# DataFrame にどんな列があるかを確認します。
print("=== 列名確認 ===")
print(df.columns)
print()

# 各列のデータ型を確認します。
# ここで数値列が object になっていないかなどを見ます。
print("=== dtypes確認 ===")
print(df.dtypes)
print()

# 各列に欠損値が何件あるかを確認します。
print("=== 欠損値確認 ===")
print(df.isna().sum())
print()

# 数値列の件数、平均、標準偏差、最小値、四分位数、最大値などを確認します。
print("===基本統計量===")
print(df.describe())
print()

# 外れ値を調べる対象の列名を変数に入れておきます。
measurement_col = "気体状放射性物質濃度A_Bq_cm3"

# 外れ値確認を始めることが分かるようにメッセージを表示します。
print("=== 外れ値確認開始 ===")

# 第1四分位数(Q1)を求めます。
# データを小さい順に並べたとき、下から25%の位置にある値です。
q1 = df[measurement_col].quantile(0.25)

# 第3四分位数(Q3)を求めます。
# データを小さい順に並べたとき、下から75%の位置にある値です。
q3 = df[measurement_col].quantile(0.75)

# 四分位範囲(IQR)を求めます。
# IQR は Q3 - Q1 で計算し、データのばらつきを見るためによく使われます。
iqr = q3 - q1

# 外れ値判定の下限値を求めます。
# 一般的な IQR 法では Q1 - 1.5 * IQR を使います。
lower_bound = q1 - 1.5 * iqr

# 外れ値判定の上限値を求めます。
# 一般的な IQR 法では Q3 + 1.5 * IQR を使います。
upper_bound = q3 + 1.5 * iqr

# 下限値より小さい、または上限値より大きい行を True にする条件式を作ります。
outlier_mask = (df[measurement_col] < lower_bound) | (df[measurement_col] > upper_bound)

# True になった行だけを取り出して、外れ値候補のDataFrameを作ります。
# copy() を付けることで、元の df と切り離した独立データとして扱えます。
outlier_candidates = df[outlier_mask].copy()

# 計算した値を1つずつ表示して確認します。
print("Q1:", q1)
print("Q3:", q3)
print("IQR:", iqr)
print("下限値:", lower_bound)
print("上限値:", upper_bound)
print("外れ値候補件数:", len(outlier_candidates))

# 外れ値候補の先頭行を表示して、どんなデータが引っかかったかを確認します。
print("=== 外れ値候補 head ===")
print(outlier_candidates.head())
print()

# 外れ値候補をCSVファイルとして保存します。
outlier_candidates.to_csv("output/outlier_candidates.csv", index=False, encoding="utf-8-sig")

# 相関係数を求める対象列をリストにまとめます。
analysis_cols = [
    "原子炉格納容器水位_mm",
    "原子炉格納容器圧力_kPa",
    "気体状放射性物質濃度A_Bq_cm3",
    "フィルタユニット表面放射線量_mSv_h",
]

# 相関係数の計算前に、対象列を数値型へ変換します。
# 数値に変換できない文字が混ざっていた場合は NaN にします。
for col in analysis_cols:
    df[col] = pd.to_numeric(df[col], errors="coerce")

# 数値型に変換できたかを確認します。
print("=== 相関用列の dtypes確認 ===")
print(df[analysis_cols].dtypes)

# 相関係数行列を計算します。
# どの列同士がどれくらい似た動きをするかを確認できます。
corr_matrix = df[analysis_cols].corr()

# 小数第3位までで見やすく表示します。
print("=== 相関係数 ===")
print(corr_matrix.round(3))

# 相関係数をCSVに保存します。
corr_matrix.to_csv("output/05_correlation_matrix.csv", encoding="utf-8-sig")

# 1枚目のグラフ作成を始めます。
# figsize=(12, 5) はグラフの横幅12インチ、高さ5インチという意味です。
plt.figure(figsize=(12, 5))

# 日時を横軸、水位を縦軸にした折れ線グラフを描きます。
# marker="o" によって各点に丸印が付きます。
plt.plot(df["日時"], df["原子炉格納容器水位_mm"], marker="o")

# グラフタイトルを設定します。
plt.title("1号機　原子炉格納容器水位")

# 横軸ラベルを設定します。
plt.xlabel("日時")

# 縦軸ラベルを設定します。
plt.ylabel("水位[mm]")

# 横軸ラベルが重ならないように、45度回転させます。
plt.xticks(rotation=45)

# ラベルやタイトルがはみ出しにくいように余白を自動調整します。
plt.tight_layout()

# 作成したグラフをPNG画像として保存します。
# dpi=300 は高解像度で保存する指定です。
plt.savefig("output/01_water_level.png", dpi=300)

# 現在のグラフを閉じて、次のグラフと干渉しないようにします。
plt.close()

# 2枚目のグラフ用のキャンバスを作成します。
plt.figure(figsize=(12, 5))

# 日時と圧力の折れ線グラフを描きます。
plt.plot(df["日時"], df["原子炉格納容器圧力_kPa"], marker="o")

# タイトルを設定します。
plt.title("1号機 原子炉格納容器圧力")

# 横軸ラベルを設定します。
plt.xlabel("日時")

# 縦軸ラベルを設定します。
plt.ylabel("圧力 [kPa]")

# 横軸ラベルを見やすくするため回転させます。
plt.xticks(rotation=45)

# レイアウトを整えます。
plt.tight_layout()

# 画像として保存します。
plt.savefig("output/02_pressure.png", dpi=300)

# グラフを閉じます。
plt.close()

# 3枚目のグラフ用のキャンバスを作成します。
plt.figure(figsize=(12, 5))

# 気体状放射性物質濃度Aの時系列グラフを描きます。
plt.plot(df["日時"], df["気体状放射性物質濃度A_Bq_cm3"], marker="o")

# タイトルを設定します。
plt.title("1号機 気体状放射性物質濃度A")

# 横軸ラベルを設定します。
plt.xlabel("日時")

# 縦軸ラベルを設定します。
plt.ylabel("放射能濃度[Bq_cm3]")

# 横軸の表示を回転させます。
plt.xticks(rotation=45)

# レイアウトを整えます。
plt.tight_layout()

# 画像を保存します。
plt.savefig("output/03_gas_concentration_A.png", dpi=300)

# グラフを閉じます。
plt.close()

# 4枚目のグラフ用のキャンバスを作成します。
plt.figure(figsize=(12, 5))

# フィルタユニット表面放射線量の時系列グラフを描きます。
plt.plot(df["日時"], df["フィルタユニット表面放射線量_mSv_h"], marker="o")

# タイトルを設定します。
plt.title("1号機 フィルタユニット表面放射線量")

# 横軸ラベルを設定します。
plt.xlabel("日時")

# 縦軸ラベルを設定します。
plt.ylabel("線量率 [mSv/h]")

# 日時ラベルを回転させて見やすくします。
plt.xticks(rotation=45)

# レイアウトを整えます。
plt.tight_layout()

# 画像を保存します。
plt.savefig("output/04_filter_surface_dose.png", dpi=300)

# グラフを閉じます。
plt.close()

# 5枚目として、圧力と気体状放射性物質濃度Aの散布図を描く準備をします。
plt.figure(figsize=(7, 5))

# 横軸に圧力、縦軸に気体状放射性物質濃度Aを置いた散布図を描きます。
plt.scatter(df["原子炉格納容器圧力_kPa"], df["気体状放射性物質濃度A_Bq_cm3"])

# タイトルを設定します。
plt.title("1号機　圧力と気体性放射性物質濃度Aの関係")

# 横軸ラベルを設定します。
plt.xlabel("圧力[kpa]")

# 縦軸ラベルを設定します。
plt.ylabel("放射能濃度[Bq/cm3]")

# レイアウトを整えます。
plt.tight_layout()

# 画像を保存します。
plt.savefig("output/06_scatter_pressure_gasA.png", dpi=300)

# グラフを閉じます。
plt.close()

# 6枚目として、濃度Aと表面線量の散布図を描く準備をします。
plt.figure(figsize=(7, 5))

# 横軸に気体状放射性物質濃度A、縦軸に表面放射線量を置いた散布図を描きます。
plt.scatter(df["気体状放射性物質濃度A_Bq_cm3"], df["フィルタユニット表面放射線量_mSv_h"])

# タイトルを設定します。
plt.title("放射能濃度と線量系の関係")

# 横軸ラベルを設定します。
plt.xlabel("放射能濃度[Bq/cm3]")

# 縦軸ラベルを設定します。
plt.ylabel("線量率[msv/h]")

# レイアウトを整えます。
plt.tight_layout()

# 画像を保存します。
plt.savefig("output/07_scatter_gasA_dose.png", dpi=300)

# グラフを閉じます。
plt.close()

# DataFrame 全体の基本統計量を表として作成します。
# include="all" を付けると数値列以外も含めて集計します。
state_df = df.describe(include="all")

# 基本統計量をCSVとして保存します。
state_df.to_csv("output/basic_stats.csv", encoding="utf-8-sig")

# 外れ値候補ももう一度CSVとして保存しています。
outlier_candidates.to_csv("output/outlier_candidates.csv", index=False, encoding="utf-8-sig")

# 相関係数も別名でCSV保存しています。
corr_matrix.to_csv("output/correlation_matrix.csv", encoding="utf-8-sig")

# CSV保存の完了メッセージを表示します。
print("基本統計量・外れ値候補・相関係数のCSV保存が完了しました。")

# グラフ保存の完了メッセージを表示します。
print("グラフ7枚の保存が完了しました。")

# 移動平均を計算する対象列を指定します。
target_col = "原子炉格納容器水位_mm"

# 3点移動平均を計算して、新しい列 "移動平均_3点" を作ります。
# rolling(window=3) は「3行ずつの窓」を作り、mean() でその平均を取ります。
df["移動平均_3点"] = df[target_col].rolling(window=3).mean()

# 移動平均の結果を確認するための見出しを表示します。
print("===移動平均確認===")

# 日時、元の値、移動平均の3列を先頭10行だけ表示します。
print(df[["日時", target_col, "移動平均_3点"]].head(10).to_string(index=False))
print()

# 移動平均比較グラフ用のキャンバスを作成します。
plt.figure(figsize=(12, 6))

# 元データの折れ線を描きます。
plt.plot(df["日時"], df[target_col], label="生データ")

# 移動平均の折れ線を重ねて描きます。
plt.plot(df["日時"], df["移動平均_3点"], label="移動平均(3点)")

# グラフタイトルを設定します。
plt.title(f"{target_col}の時系列と移動平均")

# 横軸ラベルを設定します。
plt.xlabel("日時")

# 縦軸ラベルを設定します。
plt.ylabel(target_col)

# 日時ラベルを回転させます。
plt.xticks(rotation=45)

# 凡例を表示して、どちらの線が何を表すか分かるようにします。
plt.legend()

# レイアウトを整えます。
plt.tight_layout()

# 移動平均グラフを保存します。
plt.savefig("output/moving_average_water_level.png")

# グラフを閉じます。
plt.close()

# 元データ列と移動平均列について、平均・最大・最小・標準偏差をまとめて比較表にします。
comparison_table = df[[target_col, "移動平均_3点"]].agg(["mean", "max", "min", "std"])

# 比較表を画面に表示します。
print("=== 比較表 ===")
print(comparison_table)
print()

# 比較表をCSVとして保存します。
comparison_table.to_csv("output/comparison_table.csv", encoding="utf-8-sig")

# 最後に保存完了メッセージを表示します。
print("比較表CSVの保存が完了しました。")
print()
