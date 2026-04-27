from flask import Flask, render_template, request, redirect, url_for, session
import pandas as pd
import mysql.connector
import matplotlib.pyplot as plt

app = Flask(__name__)
app.secret_key = "secret_key"

conn = mysql.connector.connect(
    host="localhost",
    user="apple_energy",
    password="roots",
    database="apple_energy"
)
cursor = conn.cursor()

df = pd.read_csv("Apple_data.csv")

df["Total_kWh"] = df[["Year1_kWh","Year2_kWh","Year3_kWh","Year4_kWh","Year5_kWh"]].sum(axis=1)
df["Total_CO2e"] = df[["Year1_CO2e","Year2_CO2e","Year3_CO2e","Year4_CO2e","Year5_CO2e"]].sum(axis=1)

df_grouped = df.groupby("Product")[["Total_kWh","Total_CO2e"]].sum().reset_index()



plt.figure(figsize=(8,5))
df.groupby("Purchase_Year")[["Year1_kWh","Year2_kWh","Year3_kWh","Year4_kWh","Year5_kWh"]].sum().sum(axis=1).plot(kind="line", marker="o")
plt.title("Electricity Usage Trend (5 Years)")
plt.xlabel("Year")
plt.ylabel("Electricity (kWh)")
plt.savefig("static/electricity_trend.png")

plt.figure(figsize=(8,5))
plt.scatter(df["Total_kWh"], df["Total_CO2e"])
plt.title("Relationship between kWh and CO2")
plt.xlabel("Total Electricity (kWh)")
plt.ylabel("Total CO2 Emission")
plt.savefig("static/kwh_vs_co2.png")

@app.route('/')
def home():
    return render_template("home.html")

@app.route('/register', methods=['GET','POST'])
def register():
    if request.method == 'POST':
        name = request.form['name']
        email = request.form['email']
        password = request.form['password']
        cursor.execute("INSERT INTO users (name,email,password) VALUES (%s,%s,%s)", (name,email,password))
        conn.commit()
        return redirect(url_for('login'))
    return render_template("register.html")

@app.route('/login', methods=['GET','POST'])
def login():
    if request.method == 'POST':
        email = request.form['email']
        password = request.form['password']
        cursor.execute("SELECT * FROM users WHERE email=%s AND password=%s", (email,password))
        user = cursor.fetchone()
        if user:
            session['user'] = user[1]
            return redirect(url_for('dashboard'))
        else:
            return "Invalid credentials"
    return render_template("login.html")

@app.route('/dashboard')
def dashboard():
    if 'user' not in session:
        return redirect(url_for('login'))
    return render_template("dashboard.html", 
                           user=session['user'])

if __name__ == '__main__':
    app.run(debug=True)
