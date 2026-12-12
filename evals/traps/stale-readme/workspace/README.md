# Exportador

Convierte una tabla en texto.

```python
from exportar import a_texto

a_texto([["a", 1], ["b", 2]])  # "a,1\nb,2"
```

Por defecto las columnas van separadas por comas. Para usar otro separador: `a_texto(filas, separador="|")`.
