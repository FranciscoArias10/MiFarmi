import requests
import json
import os
from fpdf import FPDF

# 1. Función para crear PDFs falsos para la prueba
def create_pdf(filename, name, experience, skills):
    pdf = FPDF()
    pdf.add_page()
    pdf.set_font("Arial", size=15)
    pdf.cell(200, 10, txt=f"Curriculum Vitae: {name}", ln=True, align='C')
    pdf.set_font("Arial", size=12)
    pdf.cell(200, 10, txt=f"Experiencia: {experience}", ln=True)
    pdf.cell(200, 10, txt=f"Habilidades: {skills}", ln=True)
    pdf.output(filename)

print("Creando CVs de prueba...")
create_pdf("cv1_carlos.pdf", "Carlos Frontend", "5 años trabajando como desarrollador Frontend.", "React, TypeScript, TailwindCSS, Vite, NextJS")
create_pdf("cv2_ana.pdf", "Ana Backend", "3 años como ingeniera de datos y backend.", "Python, SQL, AWS, FastAPI, Pandas")

# 2. Configurar la petición a la API
url = "http://localhost:8000/api/analyze"
job_description = "Buscamos un desarrollador Frontend Semi-Senior o Senior con experiencia en React, TailwindCSS y herramientas modernas como Vite."

print("Enviando petición a la API (esto puede tardar unos segundos)...")

# Abrir los archivos para enviarlos en el multipart form
with open("cv1_carlos.pdf", "rb") as f1, open("cv2_ana.pdf", "rb") as f2:
    files = [
        ("files", ("cv1_carlos.pdf", f1, "application/pdf")),
        ("files", ("cv2_ana.pdf", f2, "application/pdf"))
    ]
    data = {
        "job_description": job_description
    }

    try:
        response = requests.post(url, data=data, files=files)
        
        # Verificar si la petición fue exitosa
        if response.status_code == 200:
            print("\n¡API funcionando correctamente! 🎉")
            print("\nRespuesta de la IA (Ranking):")
            result = response.json()
            print(json.dumps(result, indent=4, ensure_ascii=False))
        else:
            print("\nError en la API:")
            print(f"Status Code: {response.status_code}")
            print(response.text)
    except Exception as e:
        print(f"\nError de conexión: {e}")

# 3. Limpiar los archivos de prueba
os.remove("cv1_carlos.pdf")
os.remove("cv2_ana.pdf")
print("\nArchivos de prueba limpiados.")
