# ============================================================
# report_generator（勉強用）.py
# ============================================================
#
# このファイルは、元の report_generator.py を Python 初心者の学習用に
# 説明コメントを増やしたものです。
#
# 大事なこと:
# - 処理内容は report_generator.py と同じです。
# - OpenAI API は使いません。
# - Word 化や PDF 化はしません。
# - main.py も変更しません。
# - 目的は「このコードが何をしているか」を理解することです。
#
# このプログラム全体の流れ:
# 1. output フォルダの場所を決める
# 2. basic_stats.csv と correlation_matrix.csv を読み込む
# 3. output フォルダ内の PNG 画像を探す
# 4. Markdown 形式の文章を組み立てる
# 5. output/report.md として保存する
#
# Markdown とは:
# - # は見出し
# - - は箇条書き
# - | は表
# - ![画像名](画像ファイル名) は画像表示
# というように、文章の構造を書けるテキスト形式です。
# ============================================================

# datetime は、現在日時を取得するために使います。
# このコードでは「レポート作成日時」を report.md に書くために使っています。
from datetime import datetime

# pathlib の Path は、ファイルパスを扱いやすくするための道具です。
# 文字列で "output/report.md" のように書くより、OS に合った形で安全に扱えます。
from pathlib import Path

# pandas は、CSV や表形式データを扱うための有名なライブラリです。
# pd という短い名前で使うのが慣習です。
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


# ------------------------------------------------------------
# パス設定
# ------------------------------------------------------------
#
# パスとは「ファイルやフォルダの場所」のことです。
# 例: C:\Users\...\output\report.md
#
# __file__ は「この Python ファイル自身の場所」を表します。
# Path(__file__).resolve() で、このファイルの絶対パスを取得します。
# .parent で、そのファイルが入っているフォルダを取得します。
#
# つまり BASE_DIR は、このファイルが置かれているプロジェクト直下フォルダです。
# どの場所からこの Python を実行しても、ファイルの場所がずれにくくなります。
BASE_DIR = Path(__file__).resolve().parent

# main.py が結果を出力している output フォルダです。
# / 演算子は pathlib の機能で、パスを連結するために使えます。
# BASE_DIR / "output" は「プロジェクトフォルダの中の output フォルダ」という意味です。
OUTPUT_DIR = BASE_DIR / "output"

# 読み取る CSV ファイルです。
# basic_stats.csv には基本統計量が入っています。
# correlation_matrix.csv には相関係数の表が入っています。
BASIC_STATS_CSV = OUTPUT_DIR / "basic_stats.csv"
CORRELATION_CSV = OUTPUT_DIR / "correlation_matrix.csv"

# CSV_FILES は、読み込み対象の CSV ファイルをリストにまとめたものです。
# リストにしておくと、for 文で順番に処理しやすくなります。
CSV_FILES = [BASIC_STATS_CSV, CORRELATION_CSV]

# 最後に作成する Markdown レポートです。
REPORT_MD = OUTPUT_DIR / "report.md"


# ------------------------------------------------------------
# 基本統計量の表示名設定
# ------------------------------------------------------------
#
# STAT_LABELS は辞書です。
# 辞書は「キー」と「値」のペアを保存するデータ型です。
#
# 例:
#   "mean" というキーに対して "平均" という値を対応させています。
#
# CSV の中では mean, std, min などの英語名になっていますが、
# レポートでは日本語の方が読みやすいため、この辞書で変換します。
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

# STAT_ORDER は、基本統計量を表示する順番です。
# CSV の並びに頼らず、自分が見やすい順番で出すために用意しています。
STAT_ORDER = ["count", "mean", "std", "min", "25%", "50%", "75%", "max"]


# ============================================================
# 関数: read_csv_safely
# ============================================================
#
# 関数とは:
#   何度も使いたい処理に名前をつけてまとめたものです。
#
# この関数の目的:
#   CSV ファイルを安全に読み込みます。
#
# 引数:
#   csv_path
#     読み込みたい CSV ファイルのパスです。
#
# 戻り値:
#   CSV が読めた場合: pandas の DataFrame
#   CSV がない場合: None
#
# DataFrame とは:
#   pandas が使う表形式データです。
#   Excel の表のように「行」と「列」を持っています。
#
# メソッド説明:
#   csv_path.exists()
#     ファイルが存在するかどうかを True / False で返します。
#
#   pd.read_csv(...)
#     CSV ファイルを読み込んで DataFrame にします。
#
#   df.rename(...)
#     DataFrame の列名などを変更します。
#
#   str(...).startswith("Unnamed")
#     文字列が "Unnamed" で始まっているかを調べます。
# ============================================================
def read_csv_safely(csv_path):
    """
    CSV ファイルを読み込む関数です。

    ファイルが存在しない場合でもプログラムを止めず、
    report.md に「見つからなかった」と書けるように None を返します。
    """

    # CSV ファイルがない場合は、画面に注意を出して None を返します。
    # return は「ここで関数を終了して、この値を呼び出し元へ返す」という意味です。
    if not csv_path.exists():
        print(f"注意: {csv_path} が見つかりません。")
        return None

    # utf-8-sig は、Excel などで作った CSV に含まれる BOM にも対応しやすい指定です。
    # encoding は「文字コード」の指定です。
    df = pd.read_csv(csv_path, encoding="utf-8-sig")

    # pandas が保存した CSV では、元の行名が Unnamed: 0 という列名になることがあります。
    # Markdown にしたとき分かりやすいように「項目」という列名へ変えます。
    # len(df.columns) は列数を調べています。
    # df.columns[0] は一番左の列名を取り出しています。
    if len(df.columns) > 0 and str(df.columns[0]).startswith("Unnamed"):
        df = df.rename(columns={df.columns[0]: "項目"})

    return df


# ============================================================
# 関数: format_cell
# ============================================================
#
# この関数の目的:
#   Markdown の表に入れる値を、見やすい文字列に変換します。
#
# 引数:
#   value
#     表の 1 マスに入る値です。
#
#   decimal_places
#     小数点以下を何桁にそろえるかを指定します。
#     None の場合は、桁数固定はしません。
#
# 戻り値:
#   Markdown に書き込める文字列です。
#
# メソッド・関数説明:
#   pd.isna(value)
#     値が欠損値かどうかを調べます。
#     CSV の空欄などは NaN として扱われることがあります。
#
#   isinstance(value, float)
#     value が float 型、つまり小数かどうかを調べます。
#
#   f"{value:.3f}"
#     f文字列です。
#     小数を小数第3位まで表示するような書き方ができます。
# ============================================================
def format_cell(value, decimal_places=None):
    """
    表の 1 マス分の値を、Markdown に書きやすい文字列へ変換します。
    """

    # 欠損値は空欄にします。
    if pd.isna(value):
        return ""

    # 小数の桁数指定がある場合は、その桁数にそろえます。
    # decimal_places が 3 なら、1 は 1.000、0.7307 は 0.731 のようになります。
    if decimal_places is not None and isinstance(value, (float, int)):
        return f"{value:.{decimal_places}f}"

    # 小数は長くなりすぎないように、有効数字 6 桁程度にします。
    # .6g は「ほどよく短い形」で数値を表示する指定です。
    if isinstance(value, float):
        return f"{value:.6g}"

    # それ以外は文字列としてそのまま使います。
    return str(value)


# ============================================================
# 関数: dataframe_to_markdown
# ============================================================
#
# この関数の目的:
#   pandas の DataFrame を Markdown の表に変換します。
#
# 引数:
#   df
#     Markdown 表にしたい DataFrame です。
#
#   decimal_places
#     数値を小数点以下何桁で表示するかです。
#
# 戻り値:
#   Markdown の表を表す文字列です。
#
# Markdown の表の例:
#   | 列A | 列B |
#   | --- | --- |
#   | 1 | 2 |
#
# メソッド説明:
#   df.empty
#     DataFrame が空かどうかを調べます。
#
#   df.iterrows()
#     DataFrame を 1 行ずつ取り出すためのメソッドです。
#
#   " | ".join(...)
#     リスト内の文字列を " | " でつないで 1 つの文字列にします。
# ============================================================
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
    # df.columns は列名の一覧です。
    # str(column) によって、列名を文字列に変換しています。
    columns = [str(column) for column in df.columns]
    header = "| " + " | ".join(columns) + " |"

    # Markdown 表の区切り行を作ります。
    # ["---"] * len(columns) は、列数と同じ数だけ "---" を作ります。
    separator = "| " + " | ".join(["---"] * len(columns)) + " |"

    # データ部分の行を 1 行ずつ作ります。
    rows = []
    for _, row in df.iterrows():
        # row は DataFrame の 1 行分です。
        # format_cell を使って、各セルの値を見やすい文字列に変換します。
        values = [format_cell(value, decimal_places=decimal_places) for value in row]
        rows.append("| " + " | ".join(values) + " |")

    # ヘッダー、区切り行、データ行を改行でつなぎます。
    return "\n".join([header, separator] + rows) + "\n"


# ============================================================
# 関数: get_png_files
# ============================================================
#
# この関数の目的:
#   output フォルダ直下にある PNG 画像を探します。
#
# 戻り値:
#   PNG ファイルの Path オブジェクトのリストです。
#
# メソッド説明:
#   OUTPUT_DIR.glob("*.png")
#     output フォルダの中から、拡張子が .png のファイルを探します。
#     * はワイルドカードで、「任意の文字列」という意味です。
#
#   sorted(...)
#     ファイル名順に並べます。
# ============================================================
def get_png_files():
    """
    output フォルダ直下にある PNG 画像を一覧で取得します。

    old_png などのサブフォルダ内の画像は、今回は対象外にしています。
    """

    return sorted(OUTPUT_DIR.glob("*.png"))


# ============================================================
# 関数: create_summary_section
# ============================================================
#
# この関数の目的:
#   report.md の冒頭に出す「要約」部分を作ります。
#
# 引数:
#   csv_files
#     読み込み対象 CSV のリストです。
#
#   png_files
#     見つかった PNG ファイルのリストです。
#
# 戻り値:
#   Markdown の要約部分を表す文字列です。
#
# メソッド説明:
#   datetime.now()
#     現在日時を取得します。
#
#   .strftime("%Y-%m-%d %H:%M:%S")
#     日時を「2026-04-30 13:00:00」のような文字列にします。
#
#   csv_file.name
#     パス全体ではなく、ファイル名だけを取り出します。
# ============================================================
def create_summary_section(csv_files, png_files):
    """
    レポート冒頭に表示する要約を作ります。
    """

    created_at = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    csv_names = ", ".join(csv_file.name for csv_file in csv_files)

    # lines は、Markdown の各行を順番に入れていくリストです。
    # 最後に "\n".join(lines) で 1 つの長い文字列にします。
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


# ============================================================
# 関数: create_loaded_csv_section
# ============================================================
#
# この関数の目的:
#   report.md に「どの CSV を読み込む対象にしたか」を書きます。
#
# 引数:
#   csv_files
#     CSV ファイルのパスが入ったリストです。
#
# 戻り値:
#   Markdown の「読み込みデータ」部分です。
#
# 文法説明:
#   for csv_file in csv_files:
#     csv_files の中身を 1 つずつ csv_file に入れて処理します。
#
#   if not csv_file.exists():
#     ファイルが存在しない場合にだけ実行されます。
# ============================================================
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


# ============================================================
# 関数: create_basic_stats_section
# ============================================================
#
# この関数の目的:
#   basic_stats.csv の内容を、読みやすい Markdown に変換します。
#
# 元の CSV は横に長い表になりやすいため、
# この関数では「項目ごと」に小さな表へ分けています。
#
# 引数:
#   df
#     basic_stats.csv を読み込んだ DataFrame です。
#
# 戻り値:
#   Markdown の「基本統計量」部分です。
#
# 重要な考え方:
#   index_column = df.columns[0]
#     一番左の列を「統計量名が入っている列」として扱います。
#
#   data_columns = [...]
#     一番左の列以外を、実際のデータ項目として扱います。
#
#   matched_rows = df[df[index_column] == stat_name]
#     DataFrame の中から、統計量名が stat_name と一致する行だけを取り出します。
# ============================================================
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

    # df が None の場合は、CSV ファイルが見つからなかったという意味です。
    if df is None:
        lines.append("該当する CSV ファイルが見つかりませんでした。")
        lines.append("")
        return "\n".join(lines)

    # df.empty が True の場合は、CSV はあるけれど中身が空です。
    if df.empty:
        lines.append("CSV ファイルは存在しますが、データが空です。")
        lines.append("")
        return "\n".join(lines)

    # 一番左の列には count, mean, min などの統計量名が入っています。
    index_column = df.columns[0]

    # 一番左の列以外を、レポートに出したいデータ項目として取り出します。
    data_columns = [column for column in df.columns if column != index_column]

    # 各データ項目ごとに、Markdown の小さな表を作ります。
    for column in data_columns:
        lines.append(f"### {column}")
        lines.append("")
        lines.append("| 統計量 | 値 |")
        lines.append("| --- | ---: |")

        # STAT_ORDER の順番に、件数・平均・標準偏差などを出します。
        for stat_name in STAT_ORDER:
            # 条件に合う行だけを取り出します。
            matched_rows = df[df[index_column] == stat_name]
            if matched_rows.empty:
                continue

            # iloc[0] は「最初の行」を取り出す指定です。
            # [column] で、その行の中から現在の項目の値を取り出します。
            value = matched_rows.iloc[0][column]

            # 英語の統計量名を日本語ラベルに変換します。
            # get(stat_name, stat_name) は、辞書にない場合は元の名前を使うという意味です。
            label = STAT_LABELS.get(stat_name, stat_name)
            lines.append(f"| {label} | {format_cell(value)} |")

        lines.append("")

    lines.append("---")
    lines.append("")
    return "\n".join(lines)


# ============================================================
# 関数: create_correlation_section
# ============================================================
#
# この関数の目的:
#   correlation_matrix.csv の内容を Markdown の表にします。
#
# 相関係数とは:
#   2 つのデータがどれくらい一緒に増減するかを表す数値です。
#   1 に近いほど正の関係、-1 に近いほど負の関係、0 に近いほど関係が弱いです。
#
# この関数では decimal_places=3 を指定しているため、
# 相関係数は小数第 3 位まで表示されます。
# ============================================================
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


# ============================================================
# 関数: create_graph_section
# ============================================================
#
# この関数の目的:
#   output フォルダ内の PNG 画像を、Markdown で表示できるようにします。
#
# Markdown の画像表示:
#   ![画像名](画像ファイル名)
#
# 今回は report.md も PNG 画像も同じ output フォルダ内にあるため、
# 画像リンクにはフォルダ名を付けず、ファイル名だけを書きます。
#
# 例:
#   ![01_water_level.png](01_water_level.png)
#
# メソッド・関数説明:
#   enumerate(png_files, start=1)
#     リストの中身と一緒に、1 から始まる番号を取り出します。
#
#   png_file.name
#     パス全体ではなく、ファイル名だけを取り出します。
# ============================================================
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


# ============================================================
# 関数: create_report_text
# ============================================================
#
# この関数の目的:
#   report.md に書く文章全体を作ります。
#
# 引数:
#   basic_stats_df
#     基本統計量の DataFrame です。
#
#   correlation_df
#     相関係数の DataFrame です。
#
#   png_files
#     PNG ファイルのリストです。
#
# 戻り値:
#   report.md に保存する Markdown 全文です。
#
# ポイント:
#   この関数は、各パーツを作る関数を順番に呼び出して、
#   それらを 1 つのレポート本文にまとめています。
# ============================================================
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


# ============================================================
# 関数: main
# ============================================================
#
# この関数の目的:
#   レポート生成処理を上から順番に実行します。
#
# main という名前:
#   Python では必須ではありませんが、プログラムの入口として main() を作ると、
#   「ここから処理が始まる」と分かりやすくなります。
#
# メソッド説明:
#   OUTPUT_DIR.mkdir(exist_ok=True)
#     output フォルダがなければ作ります。
#     exist_ok=True は、すでにフォルダがあってもエラーにしない指定です。
#
#   REPORT_MD.write_text(...)
#     文字列をテキストファイルとして保存します。
#
#   print(...)
#     実行結果を画面に表示します。
# ============================================================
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


# ============================================================
# この if 文について
# ============================================================
#
# __name__ は、Python が自動で用意する特別な変数です。
#
# このファイルを直接実行した場合:
#   __name__ は "__main__" になります。
#   そのため main() が実行されます。
#
# 別の Python ファイルから import された場合:
#   __name__ はファイル名のような値になります。
#   そのため main() は自動実行されません。
#
# この書き方は、Python でよく使われる定番パターンです。
# ============================================================
if __name__ == "__main__":
    main()
