import os
from datetime import datetime

import requests
from dotenv import load_dotenv
from flask import Flask, render_template, request, redirect

from database import create_table, insert_movimiento, get_movimientos

load_dotenv()

app = Flask(__name__)

create_table()

API_KEY = os.getenv("API_KEY")


@app.route("/")
def inicio():
    movimientos = get_movimientos()
    return render_template("index.html", movimientos=movimientos)


def obtener_precio_actual(moneda):
    url = "https://pro-api.coinmarketcap.com/v2/tools/price-conversion"

    headers = {
        "X-CMC_PRO_API_KEY": API_KEY,
        "Accept": "application/json"
    }

    params = {
        "amount": 1,
        "symbol": moneda,
        "convert": "EUR"
    }

    try:
        response = requests.get(url, headers=headers, params=params, timeout=10)

        if response.status_code != 200:
            return 0

        data = response.json()
        return data["data"][0]["quote"]["EUR"]["price"]

    except Exception:
        return 0


def obtener_saldo(moneda):
    movimientos = get_movimientos()

    entrada = sum(m["cantidad_to"] for m in movimientos if m["moneda_to"] == moneda)
    salida = sum(m["cantidad_from"] for m in movimientos if m["moneda_from"] == moneda)

    return entrada - salida


@app.route("/purchase", methods=["GET", "POST"])
def purchase():
    monedas = ["EUR", "BTC", "ETH", "USDT", "BNB", "XRP", "ADA", "SOL", "DOT", "MATIC"]

    moneda_from = "EUR"
    moneda_to = "BTC"
    cantidad_from = ""
    cantidad_to = ""
    error = ""

    if request.method == "POST":
        moneda_from = request.form["moneda_from"]
        moneda_to = request.form["moneda_to"]
        cantidad_from = request.form["cantidad_from"]
        action = request.form["action"]

        try:
            cantidad_from_float = float(cantidad_from)
        except ValueError:
            error = "La cantidad from no es válida"
            return render_template(
                "purchase.html",
                monedas=monedas,
                moneda_from=moneda_from,
                moneda_to=moneda_to,
                cantidad_from=cantidad_from,
                cantidad_to=cantidad_to,
                error=error
            )

        if moneda_from == moneda_to:
            error = "No puedes convertir una moneda a sí misma"
            return render_template(
                "purchase.html",
                monedas=monedas,
                moneda_from=moneda_from,
                moneda_to=moneda_to,
                cantidad_from=cantidad_from,
                cantidad_to=cantidad_to,
                error=error
            )

        if cantidad_from_float <= 0:
            error = "La cantidad from debe ser mayor que 0"
            return render_template(
                "purchase.html",
                monedas=monedas,
                moneda_from=moneda_from,
                moneda_to=moneda_to,
                cantidad_from=cantidad_from,
                cantidad_to=cantidad_to,
                error=error
            )

        if action == "calcular":
            if moneda_from == "EUR":
                precio = obtener_precio_actual(moneda_to)

                if precio == 0:
                    error = "Error obteniendo el precio actual"
                else:
                    cantidad_to = round(cantidad_from_float / precio, 6)

            elif moneda_to == "EUR":
                precio = obtener_precio_actual(moneda_from)

                if precio == 0:
                    error = "Error obteniendo el precio actual"
                else:
                    cantidad_to = round(cantidad_from_float * precio, 2)

            else:
                saldo = obtener_saldo(moneda_from)

                if cantidad_from_float > saldo:
                    error = "No tienes suficiente saldo para esta operación"
                else:
                    precio_from = obtener_precio_actual(moneda_from)
                    precio_to = obtener_precio_actual(moneda_to)

                    if precio_from == 0 or precio_to == 0:
                        error = "Error obteniendo el precio actual"
                    else:
                        valor_en_euros = cantidad_from_float * precio_from
                        cantidad_to = round(valor_en_euros / precio_to, 6)

            return render_template(
                "purchase.html",
                monedas=monedas,
                moneda_from=moneda_from,
                moneda_to=moneda_to,
                cantidad_from=cantidad_from,
                cantidad_to=cantidad_to,
                error=error
            )

        if action == "guardar":
            cantidad_to = request.form["cantidad_to"]

            try:
                cantidad_to_float = float(cantidad_to)
            except ValueError:
                error = "La cantidad to no es válida"
                return render_template(
                    "purchase.html",
                    monedas=monedas,
                    moneda_from=moneda_from,
                    moneda_to=moneda_to,
                    cantidad_from=cantidad_from,
                    cantidad_to=cantidad_to,
                    error=error
                )

            if cantidad_to_float <= 0:
                error = "La cantidad to debe ser mayor que 0"
                return render_template(
                    "purchase.html",
                    monedas=monedas,
                    moneda_from=moneda_from,
                    moneda_to=moneda_to,
                    cantidad_from=cantidad_from,
                    cantidad_to=cantidad_to,
                    error=error
                )

            if moneda_from != "EUR":
                saldo = obtener_saldo(moneda_from)

                if cantidad_from_float > saldo:
                    error = "No tienes suficiente saldo para esta operación"
                    return render_template(
                        "purchase.html",
                        monedas=monedas,
                        moneda_from=moneda_from,
                        moneda_to=moneda_to,
                        cantidad_from=cantidad_from,
                        cantidad_to=cantidad_to,
                        error=error
                    )

            ahora = datetime.now()
            date = ahora.strftime("%Y-%m-%d")
            time = ahora.strftime("%H:%M:%S")

            insert_movimiento(
                date,
                time,
                moneda_from,
                cantidad_from_float,
                moneda_to,
                cantidad_to_float
            )

            return redirect("/")

    return render_template(
        "purchase.html",
        monedas=monedas,
        moneda_from=moneda_from,
        moneda_to=moneda_to,
        cantidad_from=cantidad_from,
        cantidad_to=cantidad_to,
        error=error
    )


@app.route("/status")
def status():
    movimientos = get_movimientos()

    invertido = 0
    recuperado = 0
    cartera = {}

    for m in movimientos:
        if m["moneda_from"] == "EUR":
            invertido += m["cantidad_from"]

        if m["moneda_to"] == "EUR":
            recuperado += m["cantidad_to"]

        moneda_from = m["moneda_from"]
        moneda_to = m["moneda_to"]
        cantidad_from = m["cantidad_from"]
        cantidad_to = m["cantidad_to"]

        if moneda_from != "EUR":
            cartera[moneda_from] = cartera.get(moneda_from, 0) - cantidad_from

        if moneda_to != "EUR":
            cartera[moneda_to] = cartera.get(moneda_to, 0) + cantidad_to

    valor_compra = invertido - recuperado
    valor_actual = 0

    for moneda, cantidad in cartera.items():
        if cantidad > 0:
            precio = obtener_precio_actual(moneda)
            valor_actual += cantidad * precio

    ganancia = valor_actual - valor_compra

    return render_template(
        "status.html",
        invertido=invertido,
        recuperado=recuperado,
        valor_compra=valor_compra,
        valor_actual=valor_actual,
        ganancia=ganancia,
        cartera=cartera
    )


if __name__ == "__main__":
    app.run(debug=True)