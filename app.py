from flask import Flask, render_template, request, redirect, url_for, session, send_file
import json
from datetime import datetime
import os
import csv

app = Flask(__name__)
app.secret_key = "family_expense_secret"

USERS_FILE = "users.json"
EXPENSES_FILE = "expenses.json"

# Load or create user and expense files
if os.path.exists(USERS_FILE):
    with open(USERS_FILE) as f:
        users = json.load(f)
else:
    users = {"Sanoop": "1234"}
    with open(USERS_FILE, "w") as f:
        json.dump(users, f)

if os.path.exists(EXPENSES_FILE):
    with open(EXPENSES_FILE) as f:
        expenses = json.load(f)
else:
    expenses = []

def save_expenses():
    with open(EXPENSES_FILE, "w") as f:
        json.dump(expenses, f, indent=2)

# ------------------------
# Routes
# ------------------------
@app.route("/", methods=["GET","POST"])
def login():
    if request.method == "POST":
        user = request.form["user"]
        password = request.form["password"]
        if user in users and users[user] == password:
            session["user"] = user
            return redirect(url_for("dashboard"))
        else:
            return render_template("login.html", error="Invalid ID or password")
    return render_template("login.html")

@app.route("/dashboard", methods=["GET","POST"])
def dashboard():
    if "user" not in session:
        return redirect(url_for("login"))
    
    user_expenses = [e for e in expenses if e["user"] == session["user"]]

    # Add new expense
    if request.method == "POST":
        try:
            amount = float(request.form["amount"])
            category = request.form["category"]
            if category == "Other":
                category = request.form.get("other","Other")
            date = datetime.now().strftime("%Y-%m-%d")
            new_expense = {"user": session["user"], "amount": amount, "category": category, "date": date}
            user_expenses.append(new_expense)
            expenses.append(new_expense)
            save_expenses()
        except:
            pass
        return redirect(url_for("dashboard"))

    # Monthly filter
    month = request.args.get("month","All")
    if month != "All":
        user_expenses = [e for e in user_expenses if e["date"][:7] == month]

    # Totals
    total = sum(e["amount"] for e in user_expenses)
    cat_totals = {}
    for e in user_expenses:
        cat_totals[e["category"]] = cat_totals.get(e["category"], 0) + e["amount"]
    day_totals = {}
    for e in user_expenses:
        day_totals[e["date"]] = day_totals.get(e["date"], 0) + e["amount"]

    # Month list for filter
    months = ["All"] + sorted(list(set([e["date"][:7] for e in expenses])))

    return render_template("dashboard.html",
                           user=session["user"],
                           expenses=user_expenses,
                           total=total,
                           cat_totals=cat_totals,
                           day_totals=day_totals,
                           months=months,
                           selected_month=month)

@app.route("/delete/<int:index>")
def delete(index):
    if "user" not in session:
        return redirect(url_for("login"))
    if 0 <= index < len(expenses):
        del expenses[index]
        save_expenses()
    return redirect(url_for("dashboard"))

@app.route("/download")
def download():
    filename = f"expenses_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
    with open(filename, "w", newline="") as csvfile:
        writer = csv.DictWriter(csvfile, fieldnames=["user", "amount", "category", "date"])
        writer.writeheader()
        for e in expenses:
            writer.writerow(e)
    return send_file(filename, as_attachment=True)

if __name__ == "__main__":
    app.run(debug=True)