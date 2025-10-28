from flask import Flask, request, Response
import xml.etree.ElementTree as ET

app = Flask(__name__)

# Simulación (como base en memoria)
tareas = [
    {"id": 1, "titulo": "Prepararse para la exposicion", "completada": False},
    {"id": 2, "titulo": "Hacer la practica", "completada": True}
]


def dict_to_xml(data, root_tag="response"):
    root = ET.Element(root_tag)

    
    if isinstance(data, list):
        for item in data:
            tarea_elem = ET.SubElement(root, "tarea")
            for key, val in item.items():
                sub = ET.SubElement(tarea_elem, key)
                sub.text = str(val).lower() if isinstance(val, bool) else str(val)
    
    
    elif isinstance(data, dict):
        for key, val in data.items():
            sub = ET.SubElement(root, key)
            sub.text = str(val).lower() if isinstance(val, bool) else str(val)
    else:
        root.text = str(data)

    return ET.tostring(root, encoding="utf-8")


# Se utiliza GET para Obtener todas las tareas
@app.route('/tareas', methods=['GET'])
def obtener_tareas():
    xml_data = dict_to_xml(tareas, "tareas")
    return Response(xml_data, mimetype='application/xml')


# Se utiliza GET para Obtener una tarea por ID

@app.route('/tareas/<int:id>', methods=['GET'])
def obtener_tarea(id):
    for tarea in tareas:
        if tarea["id"] == id:
            xml_data = dict_to_xml(tarea, "tarea")
            return Response(xml_data, mimetype='application/xml')
    return Response(dict_to_xml({"mensaje": "Tarea no encontrada"}), mimetype='application/xml', status=404)


# Se utiliza POST para Crear una nueva tarea (recibe XML)

@app.route('/tareas', methods=['POST'])
def crear_tarea():
    xml_body = ET.fromstring(request.data)
    titulo = xml_body.findtext("titulo")
    completada = xml_body.findtext("completada") == "true"

    nueva = {"id": len(tareas) + 1, "titulo": titulo, "completada": completada}
    tareas.append(nueva)

    xml_data = dict_to_xml(nueva, "tarea")
    return Response(xml_data, mimetype='application/xml', status=201)


# Se utliza PUT para Actualizar una tarea (recibe XML)

@app.route('/tareas/<int:id>', methods=['PUT'])
def actualizar_tarea(id):
    for tarea in tareas:
        if tarea["id"] == id:
            xml_body = ET.fromstring(request.data)
            titulo = xml_body.findtext("titulo")
            completada = xml_body.findtext("completada")

            if titulo:
                tarea["titulo"] = titulo
            if completada:
                tarea["completada"] = completada.lower() == "true"

            xml_data = dict_to_xml(tarea, "tarea")
            return Response(xml_data, mimetype='application/xml')
    return Response(dict_to_xml({"mensaje": "Tarea no encontrada"}), mimetype='application/xml', status=404)


# Se utliza DELETE para Eliminar tarea

@app.route('/tareas/<int:id>', methods=['DELETE'])
def eliminar_tarea(id):
    for tarea in tareas:
        if tarea["id"] == id:
            tareas.remove(tarea)
            return Response(dict_to_xml({"mensaje": "Tarea eliminada"}), mimetype='application/xml')
    return Response(dict_to_xml({"mensaje": "Tarea no encontrada"}), mimetype='application/xml', status=404)

if __name__ == '__main__':
    app.run(debug=True)
