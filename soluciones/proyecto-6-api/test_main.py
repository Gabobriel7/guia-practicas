"""
Pruebas automáticas de la API del Proyecto 6.
Uso, con PostgreSQL encendido y desde esta carpeta:  pytest -v
TestClient llama a la API en memoria, sin levantar un servidor.
"""
from fastapi.testclient import TestClient

import main
from main import app

cliente = TestClient(app)


def test_salud():
    """
    Inputs: ninguno.
    Return: None (falla si algo no se cumple).
    Qué hace: comprueba que la API responde y que la base está disponible.
    """
    respuesta = cliente.get("/salud")
    assert respuesta.status_code == 200
    assert respuesta.json() == {"estado": "ok"}


def test_filtrar_productos_por_categoria():
    """
    Inputs: ninguno.
    Return: None.
    Qué hace: todos los productos devueltos deben ser de la categoría pedida.
    """
    respuesta = cliente.get("/productos", params={"categoria": "Jardín", "limite": 50})
    assert respuesta.status_code == 200
    productos = respuesta.json()
    assert len(productos) == 14
    assert all(p["categoria"] == "Jardín" for p in productos)


def test_producto_inexistente_da_404():
    """
    Inputs: ninguno.
    Return: None.
    Qué hace: un id que no existe debe responder 404, no un error del servidor.
    """
    assert cliente.get("/productos/9999").status_code == 404


def test_limite_fuera_de_rango_da_422():
    """
    Inputs: ninguno.
    Return: None.
    Qué hace: FastAPI valida los parámetros solo; un límite de 500 se rechaza con 422.
    """
    assert cliente.get("/productos", params={"limite": 500}).status_code == 422


def test_resumen_de_noviembre():
    """
    Inputs: ninguno.
    Return: None.
    Qué hace: los indicadores de noviembre de 2026 deben coincidir con los del Proyecto 4.
    """
    datos = cliente.get("/ventas/resumen", params={"desde": "2026-11-01", "hasta": "2026-11-30"}).json()
    assert round(datos["venta"]) == 77363838
    assert datos["pedidos"] == 1119


def test_rango_invertido_da_400():
    """
    Inputs: ninguno.
    Return: None.
    Qué hace: un rango con 'hasta' anterior a 'desde' es un error del cliente (400).
    """
    respuesta = cliente.get("/ventas/resumen", params={"desde": "2026-11-30", "hasta": "2026-11-01"})
    assert respuesta.status_code == 400


def test_base_apagada_da_503(monkeypatch):
    """
    Inputs: monkeypatch, que pytest entrega para cambiar algo solo durante esta prueba.
    Return: None.
    Qué hace: apunta la API a un puerto sin base de datos y comprueba que responde 503.
    """
    monkeypatch.setattr(main, "DSN", "host=localhost port=5439 dbname=tienda user=postgres password=practica")
    respuesta = cliente.get("/salud")
    assert respuesta.status_code == 503
    assert respuesta.json() == {"detail": "La base de datos no está disponible"}
