from fastapi import FastAPI, HTTPException

app = FastAPI()
stock = {"laptop": 5, "mouse": 10, "teclado": 0}


@app.get("/stock/{producto}")
def consultar_stock(producto: str):
    if producto not in stock:
        raise HTTPException(status_code=404, detail="Producto no encontrado")
    return {"producto": producto, "stock": stock[producto]}
