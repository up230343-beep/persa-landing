"""Crea una base SQLite privada a partir del catálogo y listas locales de PERSA.

No modifica el sitio ni publica datos. La asociación con imágenes solo se hace
por número de parte exacto y único dentro de la descripción del proveedor.
"""
import argparse
import ast
import csv
import json
import re
import sqlite3
from decimal import Decimal
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

def read_csv(path):
    with path.open(encoding='utf-8-sig', newline='') as f:
        return list(csv.DictReader(f))

def cents(value):
    return int(Decimal(value) * 100) if value else None

def catalog():
    js = (ROOT / 'sitio/productos.js').read_text(encoding='utf-8')
    products = json.loads(js[js.index('=') + 1:].strip().rstrip(';'))
    tree = ast.parse((ROOT / 'herramientas/build_sitio.py').read_text(encoding='utf-8'))
    own = next(ast.literal_eval(n.value) for n in tree.body
               if isinstance(n, ast.Assign) and any(isinstance(t, ast.Name) and t.id == 'PROPIOS' for t in n.targets))
    return products, own

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--fuentes', type=Path, required=True, help='Carpeta proveedor-2026-12-09')
    parser.add_argument('--fisico', type=Path, required=True, help='CSV privado de inventario físico')
    parser.add_argument('--salida', type=Path, required=True, help='Archivo SQLite nuevo fuera del sitio')
    args = parser.parse_args()
    output = args.salida.resolve()
    if output.exists():
        parser.error('La base ya existe. Elige otra ruta para no sobrescribir datos.')
    if output.is_relative_to(ROOT.resolve()):
        parser.error('La base con costos debe quedar fuera del repositorio del sitio.')
    products, own = catalog()
    supplier = read_csv(args.fuentes / 'consumibles_5_o_mas.csv')
    laptops = read_csv(args.fuentes / 'laptops_2_o_mas.csv')
    output.parent.mkdir(parents=True, exist_ok=True)
    con = sqlite3.connect(output)
    con.execute('PRAGMA foreign_keys=ON')
    con.executescript('''
    CREATE TABLE producto (id INTEGER PRIMARY KEY, nombre TEXT NOT NULL, categoria TEXT,
      numero_parte TEXT, codigo_proveedor TEXT UNIQUE, estado TEXT NOT NULL, nota TEXT);
    CREATE TABLE imagen (id INTEGER PRIMARY KEY, producto_id INTEGER NOT NULL REFERENCES producto(id),
      ruta_relativa_sitio TEXT NOT NULL, vinculacion TEXT NOT NULL, UNIQUE(producto_id,ruta_relativa_sitio));
    CREATE TABLE referencia_proveedor (producto_id INTEGER PRIMARY KEY REFERENCES producto(id),
      existencia INTEGER NOT NULL, costo_sin_iva_centavos INTEGER, fecha_lista TEXT NOT NULL,
      nota TEXT NOT NULL);
    CREATE TABLE inventario_fisico (producto_id INTEGER PRIMARY KEY REFERENCES producto(id),
      existencia INTEGER NOT NULL, unidad TEXT, fecha_conteo TEXT, nota TEXT);
    ''')
    index = {}
    for p in products:
        part = (p.get('p') or '').strip().upper()
        if part:
            index.setdefault(part, []).append(p)
    known_parts = sorted(index, key=len, reverse=True)
    used = set()
    for row in supplier + laptops:
        description = row['descripcion'].strip()
        matches = [part for part in known_parts if re.search(r'(?<![A-Z0-9])'+re.escape(part)+r'(?![A-Z0-9])', description.upper())]
        # Never guess when different model numbers or repeated website entries match.
        match = index[matches[0]][0] if len(matches) == 1 and len(index[matches[0]]) == 1 else None
        cur = con.execute('INSERT INTO producto(nombre,categoria,numero_parte,codigo_proveedor,estado,nota) VALUES(?,?,?,?,?,?)',
            (description, row.get('categoria') or 'Computadora', matches[0] if match else None,
             row['codigo'], 'pendiente_revision', 'Lista histórica del proveedor; no implica existencia propia'))
        pid = cur.lastrowid
        con.execute('INSERT INTO referencia_proveedor VALUES(?,?,?,?,?)',
            (pid, int(row['existencia_proveedor']), cents(row.get('costo_sin_iva')),
             row['fecha_lista'], 'Confirmar disponibilidad y precio antes de ofrecer'))
        if match:
            used.add(id(match))
            image = match.get('f', '')
            if image and (ROOT / 'sitio' / image).is_file():
                con.execute('INSERT INTO imagen(producto_id,ruta_relativa_sitio,vinculacion) VALUES(?,?,?)',
                            (pid, image, 'Número de parte exacto; requiere revisión visual'))
    for p in products:
        if id(p) in used:
            continue
        pid = con.execute('INSERT INTO producto(nombre,categoria,numero_parte,estado,nota) VALUES(?,?,?,?,?)',
            (p['n'], p.get('t'), p.get('p'), 'catalogo_historico', 'Sin asociación inequívoca con lista actual')).lastrowid
        image = p.get('f', '')
        if image and (ROOT / 'sitio' / image).is_file():
            con.execute('INSERT INTO imagen(producto_id,ruta_relativa_sitio,vinculacion) VALUES(?,?,?)',
                        (pid, image, 'Relación original del catálogo'))
    own_ids = {}
    for p in own:
        pid = con.execute('INSERT INTO producto(nombre,categoria,numero_parte,estado,nota) VALUES(?,?,?,?,?)',
                          (p['n'], p['t'], p.get('p'), 'catalogo_historico', 'Producto propio del catálogo')).lastrowid
        own_ids[p['n']] = pid
        image = p.get('f', '')
        if image and (ROOT / 'sitio' / image).is_file():
            con.execute('INSERT INTO imagen(producto_id,ruta_relativa_sitio,vinculacion) VALUES(?,?,?)',
                        (pid, image, 'Relación original del catálogo'))
    physical_names = {'rollo 57x40': 'Rollo térmico 57 x 40 mm Nextep', 'rollo 80x80': 'Rollo térmico 80 x 80 mm PCM'}
    for row in read_csv(args.fisico):
        if row['producto'].lower() in physical_names:
            con.execute('INSERT INTO inventario_fisico VALUES(?,?,?,?,?)',
                (own_ids[physical_names[row['producto'].lower()]], int(row['existencia']), row['unidad'], row['actualizado'], row['notas']))
    con.commit()
    for table in ('producto', 'imagen', 'referencia_proveedor', 'inventario_fisico'):
        print(table, con.execute('SELECT COUNT(*) FROM '+table).fetchone()[0])
    print('Ruta privada', output)
    con.close()

if __name__ == '__main__':
    main()
