import sqlite3
from flask import Flask, render_template, request, abort

app = Flask(__name__)
DB = "careers.db"

# name, interest, levels, streams, course, exam, salary (rough, per year), roadmap
CAREERS = [
 ("Software Developer","technology","10,inter","mpc","B.Tech CSE / BCA","JEE Main, TG EAPCET","4-10 lakh","Inter MPC > B.Tech > projects and internship > job"),
 ("Diploma Engineer","technology","10","any","Polytechnic diploma","POLYCET","2-4 lakh","10th > 3-year diploma > job or B.Tech lateral entry"),
 ("Doctor","medical","10,inter","bipc","MBBS","NEET UG","7-12 lakh","Inter BiPC > NEET > MBBS > internship"),
 ("Chartered Accountant","business","10,inter,degree","any","CA course","CA Foundation","7-12 lakh","Foundation > Intermediate > articleship > Final"),
 ("Bank Officer","business","10,inter,degree","any","Any degree","IBPS PO, SBI PO","6-10 lakh","Degree > prelims > mains > interview"),
 ("Civil Services","public service","10,inter,degree","any","Any degree","UPSC CSE, TGPSC Group 1","8-12 lakh","Degree > prelims > mains > interview"),
 ("SSC Officer","public service","10,inter,degree","any","Any degree","SSC CGL","4-9 lakh","Degree > Tier 1 > Tier 2 > document check"),
 ("Teacher","teaching","10,inter,degree","any","Degree + B.Ed","TG TET, DSC","4-7 lakh","Degree > B.Ed > TET > DSC"),
 ("Designer","creative","10,inter","any","B.Des","UCEED, NID DAT","4-8 lakh","Inter > entrance > B.Des > portfolio"),
 ("Lawyer","public service","10,inter","any","5-year LLB","CLAT, TG LAWCET","4-10 lakh","Inter > entrance > LLB > Bar enrolment"),
]
INTERESTS = ["technology","medical","business","public service","teaching","creative"]
QUESTIONS = {
 "technology":"I enjoy computers, machines or solving logic problems.",
 "medical":"I like biology and want to care for sick people.",
 "business":"I like money, numbers and how businesses work.",
 "public service":"I want to serve society through government or law.",
 "teaching":"I enjoy explaining things to others.",
 "creative":"I like drawing, designing or making new things.",
}

def query(sql, args=()):
    con = sqlite3.connect(DB)
    con.row_factory = sqlite3.Row
    rows = con.execute(sql, args).fetchall()
    con.close()
    return rows

def init_db():
    con = sqlite3.connect(DB)
    with con:
        con.execute("DROP TABLE IF EXISTS careers")
        con.execute("CREATE TABLE careers(id INTEGER PRIMARY KEY, name, interest, levels, streams, course, exam, salary, roadmap)")
        con.executemany("INSERT INTO careers VALUES(NULL,?,?,?,?,?,?,?,?)", CAREERS)
    con.close()

def recommend(level, stream, ratings):
    results = []
    for c in query("SELECT * FROM careers"):
        if level not in c["levels"].split(","):
            continue
        # stream matters only after Intermediate
        if level == "inter" and c["streams"] not in ("any", stream):
            continue
        results.append((ratings[c["interest"]] * 20, c))
    results.sort(key=lambda r: r[0], reverse=True)
    return results[:3]

@app.route("/")
def home():
    return render_template("home.html", questions=QUESTIONS)

@app.route("/results", methods=["POST"])
def results():
    ratings = {i: min(5, max(1, request.form.get(i, 3, type=int))) for i in INTERESTS}
    found = recommend(request.form.get("level"), request.form.get("stream"), ratings)
    return render_template("results.html", results=found)

@app.route("/careers")
def careers():
    return render_template("careers.html", careers=query("SELECT * FROM careers"))

@app.route("/career/<int:cid>")
def career(cid):
    rows = query("SELECT * FROM careers WHERE id=?", (cid,))
    if not rows:
        abort(404)
    return render_template("career.html", c=rows[0])

init_db()
if __name__ == "__main__":
    app.run(debug=True)
