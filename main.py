from datetime import datetime # 日付用
from flask import Flask, request, render_template
import random # ランダムデータ作成のためのライブラリ

app = Flask(__name__)

# 占いの評価
RESULTS_TABLE = [5, 1, 3, 2, 4]

# 5段階評価
URANAI_MESSAGES = {
    1: "今日は全然ダメな1日。でも気にしないで!全部世界が悪い!",
    2: "今日はあまり良くない1日。さっさと寝て明日を待とう!",
    3: "今日はいつも通りの1日。ルーティーンをこなそう。",
    4: "今日はまあまあいい1日!今のうちにやるべきことをぜんぶやろう!",
    5: "今日は絶好調の1日!やりたかったことぜんぶやっちゃおう!",
}

# 不備の場合
INVALID_RANK = 1
INVALID_MESSAGE = "入力不備で占えませんでした"


def calculate_uranai(birthday_str: str, name: str) -> tuple[int, str]:
    cleaned_name = name.strip()
    if not birthday_str or not cleaned_name:
        return INVALID_RANK, INVALID_MESSAGE

    try:
        birth_date = datetime.strptime(birthday_str, "%Y-%m-%d")
    except ValueError:
        return INVALID_RANK, INVALID_MESSAGE

    today_int = int(datetime.now().strftime("%Y%m%d"))
    birth_int = int(birth_date.strftime("%Y%m%d"))

    diff = abs(today_int - birth_int)
    index = (diff * len(cleaned_name)) % 5
    rank = RESULTS_TABLE[index]
    message = URANAI_MESSAGES[rank]
    return rank, message

# 1. プロジェクトのトップ（じゃんけんアプリや、課題のアプリへのリンクを配置するだけ）
@app.route('/')
def index():
    return render_template('index.html')


# 2. じゃんけんアプリの入力フォーム
@app.route('/janken')
def janken():
    # じゃんけんの入力画面のテンプレートを呼び出し
    return render_template('janken_form.html')


# 3. じゃんけんデータ送信先とじゃんけん結果表示画面
@app.route('/janken/play', methods=["POST"])
def janken_play():

    # <input type="text" id="your_name" name="name">
    name = request.form.get("name")
    if not name:
        name = "名無しさん"
    
    # <input type="radio" id="hand_rock" value="rock" name="hand">
    # <input type="radio" id="hand_scissor" value="scissor" name="hand">
    # <input type="radio" id="hand_paper" value="paper" name="hand">
    hand = request.form.get("hand", None)

    # 接待モード（チェックありならTrue、なしならFalseで進める）
    is_settai = bool(request.form.get("is_settai"))

    if is_settai:
        # 未選択でもグーが出ていることにする
        if hand is None:
            hand = "rock"
        
        # プレイヤーの手に対して必ず負ける手をCPUに設定
        if hand == "rock":
            cpu = "scissor"
        elif hand == "scissor":
            cpu = "paper"
        elif hand == "paper":
            cpu = "rock"
    else:
        # 通常モード：リストの中からランダムに選ぶ
        cpu = random.choice(["rock", "scissor", "paper"])

    # 勝利判定フラグの初期化
    # False:負け, True:勝ち
    is_win = False

    # じゃんけん処理
    if hand == cpu:
        result_message = "あいこ"
    else:
        if hand == "rock":
            if cpu == "scissor":
                result_message = "{}の勝ち".format(name)
                is_win = True
                # 字を赤くするときに使う
            else:
                result_message = "{}の負け".format(name)
        elif hand == "scissor":
            if cpu == "paper":
                result_message = "{}の勝ち".format(name)
                is_win = True
            else:
                result_message = "{}の負け".format(name)
        elif hand == "paper":
            if cpu == "rock":
                result_message = "{}の勝ち".format(name)
                is_win = True
            else:
                result_message = "{}の負け".format(name)
        else:
            result_message = "後出しはダメです。"

    # is_win もテンプレートに渡す
    return render_template('janken_play.html',
                           result_message=result_message,
                           name=name,
                           hand=hand,
                           cpu=cpu,
                           is_win=is_win)

# 4. 占いアプリの入力フォーム
@app.route("/uranai")
def uranai():
    # 占いの入力画面のテンプレートを呼び出し
    return render_template("uranai_form.html")

# 5. 占いアプリの処理
# 入力不備の時は入力不備のメッセージのみ表示する
@app.route("/uranai/play", methods=["POST"])
def uranai_play():
    birthday_str = request.form.get("birthday", "")
    name = request.form.get("name", "")
    rank, message = calculate_uranai(birthday_str, name)
    is_error = (message == INVALID_MESSAGE)
    return render_template(
        "uranai_play.html",
        name=name.strip(),
        rank=rank,
        message=message,
        is_error=is_error,
    )

if __name__ == '__main__':
    # portは適宜書き換えてください
    app.run(host="0.0.0.0", port=25112, debug=True)