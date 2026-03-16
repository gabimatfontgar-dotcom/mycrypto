# MyCrypto

Aplicación web desarrollada con **Flask** para registrar movimientos de compra, venta e intercambio de criptomonedas.

La aplicación utiliza la **API de CoinMarketCap** para obtener los precios actuales de las criptomonedas.

---

## Funcionalidades

* Registro de movimientos de criptomonedas
* Base de datos **SQLite**
* Conversión entre criptomonedas usando la API de **CoinMarketCap**
* Cálculo del estado de la inversión:

  * Invertido
  * Recuperado
  * Valor de compra
  * Valor actual
  * Ganancia o pérdida

---

## Instalación

### 1. Clonar repositorio

git clone https://github.com/gabimatfontgar-dotcom/mycrypto.git

### 2. Crear entorno virtual

python -m venv venv

### 3. Activar entorno virtual

Windows:

venv\Scripts\activate

### 4. Instalar dependencias

pip install -r requirements.txt

### 5. Crear archivo `.env`

Crear un archivo llamado `.env` en la raíz del proyecto con el siguiente contenido:

API_KEY=TU_API_KEY_DE_COINMARKETCAP

Puedes obtener la API en:

https://coinmarketcap.com/api/

### 6. Ejecutar la aplicación

python app.py

---

La aplicación estará disponible en:

http://127.0.0.1:5000
