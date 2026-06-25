from datetime import datetime
from pathlib import Path

import pandas as pd


# ============================================================
# レポート自動生成ツール
#
# main.py が作成した output フォルダ内の CSV と PNG を読み取り、
# Markdown 形式の report.md を作成します。
#
# このファイルは OpenAI API を使いません。
# Word 化や PDF 化も行いません。
# ============================================================


# この Python ファイルが置かれているフォルダを、プロジェクト直下として扱います。
# どの場所から実行してもパスがずれにくいように、__file__ を基準にします。
BASE_DIR = Path(__file__).resolve().parent

# main.py が結果を出力している output フォルダです。
OUTPUT_DIR = BASE_DIR / "output"

# 読み取る CSV ファイルです。
BASIC_STATS_CSV = OUTPUT_DIR / "basic_stats.csv"
CORRELATION_CSV = OUTPUT_DIR / "correlation_matrix.csv"
CSV_FILES = [BASIC_STATS_CSV, CORRELATION_CSV]

# 最後に作成する Markdown レポートです。
REPORT_MD = OUTPUT_DIR / "report.md"

# 基本統計量の項目名を、レポートで読みやすい日本語にします。
STAT_LABELS = {
    "count": "件数",
    "mean": "平均",
    "std": "標準偏差",
    "min": "最小値",
    "25%": "第1四分位",
    "50%": "中央値",
    "75%": "第3四分位",
    "max": "最大値",
}

STAT_ORDER = ["count", "mean", "std", "min", "25%", "50%", "75%", "max"]


def read_csv_safely(csv_path):
    """
    CSV ファイルを読み込む関数です。

    ファイルが存在しない場合でもプログラムを止めず、
    report.md に「見つからなかった」と書けるように None を返します。
    """

    # CSV ファイルがない場合は、画面に注意を出して None を返します。
    if not csv_path.exists():
        print(f"注意: {csv_path} が見つかりません。")
        return None

    # utf-8-sig は、Excel などで作った CSV に含まれる BOM にも対応しやすい指定です。
    df = pd.read_csv(csv_path, encoding="utf-8-sig")

    # pandas が保存した CSV では、元の行名が Unnamed: 0 という列名になることがあります。
    # Markdown にしたとき分かりやすいように「項目」という列名へ変えます。
    if len(df.columns) > 0 and str(df.columns[0]).startswith("Unnamed"):
        df = df.rename(columns={df.columns[0]: "項目"})

    return df


def format_cell(value, decimal_places=None):
    """
    表の 1 マス分の値を、Markdown に書きやすい文字列へ変換します。
    """

    # 欠損値は空欄にします。
    if pd.isna(value):
        return ""

    # 小数の桁数指定がある場合は、その桁数にそろえます。
    if decimal_places is not None and isinstance(value, (float, int)):
        return f"{value:.{decimal_places}f}"

    # 小数は長くなりすぎないように、有効数字 6 桁程度にします。
    if isinstance(value, float):
        return f"{value:.6g}"

    # それ以外は文字列としてそのまま使います。
    return str(value)


def dataframe_to_markdown(df, decimal_places=None):
    """
    pandas の DataFrame を Markdown の表に変換します。

    pandas の to_markdown() は追加ライブラリが必要になる場合があるため、
    ここでは初心者でも追いやすいように自前でシンプルに作っています。
    """

    # CSV が見つからなかった場合のメッセージです。
    if df is None:
        return "該当する CSV ファイルが見つかりませんでした。\n"

    # CSV はあるけれど中身が空だった場合のメッセージです。
    if df.empty:
        return "CSV ファイルは存在しますが、データが空です。\n"

    # Markdown 表のヘッダー行を作ります。
    columns = [str(column) for column in df.columns]
    header = "| " + " | ".join(columns) + " |"

    # Markdown 表の区切り行を作ります。
    separator = "| " + " | ".join(["---"] * len(columns)) + " |"

    # データ部分の行を 1 行ずつ作ります。
    rows = []
    for _, row in df.iterrows():
        values = [format_cell(value, decimal_places=decimal_places) for value in row]
        rows.append("| " + " | ".join(values) + " |")

    return "\n".join([header, separator] + rows) + "\n"


def get_png_files():
    """
    output フォルダ直下にある PNG 画像を一覧で取得します。

    old_png などのサブフォルダ内の画像は、今回は対象外にしています。
    """

    return sorted(OUTPUT_DIR.glob("*.png"))


def create_summary_section(csv_files, png_files):
    """
    レポート冒頭に表示する要約を作ります。
    """

    created_at = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    csv_names = ", ".join(csv_file.name for csv_file in csv_files)

    lines = [
        "## 要約",
        "",
        f"- 作成日時: {created_at}",
        f"- 読み込んだ CSV: {csv_names}",
        f"- 検出した PNG 画像数: {len(png_files)} 件",
        "- 基本統計量と相関係数、出力済みグラフを Markdown 形式で整理しています。",
        "",
        "---",
        "",
    ]

    return "\n".join(lines)


def create_loaded_csv_section(csv_files):
    """
    読み込んだ CSV ファイル名の一覧を作ります。
    """

    lines = ["## 読み込みデータ", ""]

    for csv_file in csv_files:
        status = "読み込み対象"
        if not csv_file.exists():
            status = "見つかりません"
        lines.append(f"- `{csv_file.name}`: {status}")

    lines.append("")
    lines.append("---")
    lines.append("")
    return "\n".join(lines)


def create_basic_stats_section(df):
    """
    基本統計量を、横に長すぎない Markdown へ変換します。

    元の CSV は「統計量」が行、「変数」が列になっているため、
    変数ごとに小さな表へ分けると読みやすくなります。
    """

    lines = [
        "## 1. 基本統計量",
        "",
        "`basic_stats.csv` の内容を、項目ごとに整理しています。",
        "",
    ]

    if df is None:
        lines.append("該当する CSV ファイルが見つかりませんでした。")
        lines.append("")
        return "\n".join(lines)

    if df.empty:
        lines.append("CSV ファイルは存在しますが、データが空です。")
        lines.append("")
        return "\n".join(lines)

    index_column = df.columns[0]
    data_columns = [column for column in df.columns if column != index_column]

    for column in data_columns:
        lines.append(f"### {column}")
        lines.append("")
        lines.append("| 統計量 | 値 |")
        lines.append("| --- | ---: |")

        for stat_name in STAT_ORDER:
            matched_rows = df[df[index_column] == stat_name]
            if matched_rows.empty:
                continue

            value = matched_rows.iloc[0][column]
            label = STAT_LABELS.get(stat_name, stat_name)
            lines.append(f"| {label} | {format_cell(value)} |")

        lines.append("")

    lines.append("---")
    lines.append("")
    return "\n".join(lines)


def create_correlation_section(df):
    """
    相関係数の表を、小数第 3 位でそろえて表示します。
    """

    lines = [
        "## 2. 相関係数",
        "",
        "`correlation_matrix.csv` の内容です。数値は小数第 3 位まで表示しています。",
        "",
        dataframe_to_markdown(df, decimal_places=3),
        "",
        "---",
        "",
    ]

    return "\n".join(lines)


def create_graph_section(png_files):
    """
    PNG 画像一覧の Markdown 文章を作ります。
    """

    lines = ["## 3. グラフ一覧", ""]

    if not png_files:
        lines.append("output フォルダ内に PNG 画像は見つかりませんでした。")
        lines.append("")
        return "\n".join(lines)

    lines.append(f"output フォルダ内にある PNG 画像は {len(png_files)} 件です。")
    lines.append("")

    # Markdown では、report.md から見た相対パスで画像を指定します。
    # report.md も PNG も同じ output フォルダ内なので、ファイル名だけで表示できます。
    for index, png_file in enumerate(png_files, start=1):
        image_file_name = png_file.name
        lines.append(f"### {index}. {image_file_name}")
        lines.append("")
        lines.append(f"![{image_file_name}]({image_file_name})")
        lines.append("")

    return "\n".join(lines)


def create_report_text(basic_stats_df, correlation_df, png_files):
    """
    report.md に書き込む Markdown 全体を作ります。
    """

    lines = [
        "# 専門分野データ可視化レポート",
        "",
        "このレポートは、output フォルダ内の CSV ファイルと PNG 画像から自動生成されています。",
        "",
        create_summary_section(CSV_FILES, png_files),
        create_loaded_csv_section(CSV_FILES),
        create_basic_stats_section(basic_stats_df),
        create_correlation_section(correlation_df),
        create_graph_section(png_files),
    ]

    return "\n".join(lines)


def main():
    """
    レポート生成処理の入り口です。
    """

    # output フォルダがない場合は作成します。
    # ただし、CSV や PNG がない場合は report.md 内にその旨を書きます。
    OUTPUT_DIR.mkdir(exist_ok=True)

    # 基本統計量と相関係数の CSV を読み込みます。
    basic_stats_df = read_csv_safely(BASIC_STATS_CSV)
    correlation_df = read_csv_safely(CORRELATION_CSV)

    # output フォルダ直下の PNG 画像を集めます。
    png_files = get_png_files()

    # Markdown の本文を作成します。
    report_text = create_report_text(
        basic_stats_df=basic_stats_df,
        correlation_df=correlation_df,
        png_files=png_files,
    )

    # report.md として保存します。
    REPORT_MD.write_text(report_text, encoding="utf-8-sig")

    # 実行後に、作成したファイルパスを画面に表示します。
    print(f"作成したファイル: {REPORT_MD}")


if __name__ == "__main__":
    main()

